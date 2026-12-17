(() => {
  let maxUploadBytes = 4 * 1024 * 1024;
  const MAX_BATCH = 10;

  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const fileInfo = document.getElementById("fileInfo");
  const limitHint = document.getElementById("limitHint");
  const convertBtn = document.getElementById("convertBtn");
  const copyBtn = document.getElementById("copyBtn");
  const downloadBtn = document.getElementById("downloadBtn");
  const downloadAllBtn = document.getElementById("downloadAllBtn");
  const statusMsg = document.getElementById("statusMsg");
  const statusBanner = document.getElementById("statusBanner");
  const queuePanel = document.getElementById("queuePanel");
  const queueSummary = document.getElementById("queueSummary");
  const queueItems = document.getElementById("queueItems");
  const mdOutput = document.getElementById("mdOutput");
  const mdPreview = document.getElementById("mdPreview");
  const stats = document.getElementById("stats");
  const ragMetrics = document.getElementById("ragMetrics");
  const contextBadge = document.getElementById("contextBadge");
  const viewRawBtn = document.getElementById("viewRawBtn");
  const viewPreviewBtn = document.getElementById("viewPreviewBtn");

  // Batch items: { id, file, state: 'queued'|'working'|'done'|'error', sourceName, filename, rawMarkdown, elapsedMs, error }
  let queue = [];
  let activeId = null;

  const cleaners = {
    cleanSpacing: false,
    frontmatter: false,
    aiPrompt: false,
  };

  const SAMPLES = {
    csv: {
      name: "q4-revenue-sample.csv",
      type: "text/csv",
      content:
        "Segment,Q3_USD,Q4_USD,Growth\nEnterprise,142000,198500,+39.8%\nMid-Market,88400,114200,+29.2%\nSelf-Serve,41200,59800,+45.1%\n",
    },
    html: {
      name: "release-notes-sample.html",
      type: "text/html",
      content:
        "<html><body><h1>API Release v2.4</h1><p>Zero-retention conversion endpoint for RAG pipelines.</p><ul><li>Preserves headings and pipe tables</li><li>Strips inline script boilerplate</li></ul></body></html>",
    },
  };

  function formatBytes(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
  }

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatInline(text) {
    return escapeHtml(text)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  }

  function renderSafeMarkdown(md) {
    if (!md.trim()) return "<p>No content returned.</p>";
    const lines = md.replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let i = 0;

    while (i < lines.length) {
      const line = lines[i];

      if (line.startsWith("```")) {
        const codeLines = [];
        i++;
        while (i < lines.length && !lines[i].startsWith("```")) {
          codeLines.push(escapeHtml(lines[i]));
          i++;
        }
        out.push("<pre><code>" + codeLines.join("\n") + "</code></pre>");
        i++;
        continue;
      }

      if (
        line.trim().startsWith("|") &&
        i + 1 < lines.length &&
        /^\|?\s*[-:]+/.test(lines[i + 1].trim())
      ) {
        const parseRow = (r) =>
          r
            .trim()
            .replace(/^\|/, "")
            .replace(/\|$/, "")
            .split("|")
            .map((c) => c.trim());
        const headers = parseRow(line);
        i += 2;
        const rows = [];
        while (i < lines.length && lines[i].trim().startsWith("|")) {
          rows.push(parseRow(lines[i]));
          i++;
        }
        out.push(
          "<table><thead><tr>" +
            headers.map((h) => "<th>" + formatInline(h) + "</th>").join("") +
            "</tr></thead><tbody>" +
            rows
              .map(
                (r) =>
                  "<tr>" +
                  r.map((c) => "<td>" + formatInline(c) + "</td>").join("") +
                  "</tr>"
              )
              .join("") +
            "</tbody></table>"
        );
        continue;
      }

      const hMatch = line.match(/^(#{1,3})\s+(.+)$/);
      if (hMatch) {
        const lvl = hMatch[1].length;
        out.push(`<h${lvl}>${formatInline(hMatch[2])}</h${lvl}>`);
        i++;
        continue;
      }

      if (/^[-*]\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^[-*]\s+/.test(lines[i])) {
          items.push("<li>" + formatInline(lines[i].replace(/^[-*]\s+/, "")) + "</li>");
          i++;
        }
        out.push("<ul>" + items.join("") + "</ul>");
        continue;
      }

      if (line.trim() === "") {
        i++;
        continue;
      }

      out.push("<p>" + formatInline(line) + "</p>");
      i++;
    }

    return out.join("");
  }

  function applyCleaners(rawMd, item) {
    let text = rawMd || "";
    if (cleaners.cleanSpacing) {
      text = text
        .replace(/\r\n/g, "\n")
        .replace(/[ \t]+$/gm, "")
        .replace(/\n{3,}/g, "\n\n")
        .trim() + "\n";
    }
    if (cleaners.frontmatter && item) {
      const estTok = Math.max(1, Math.round(text.length / 4));
      const safeSrc = (item.sourceName || "document").replace(/"/g, '\\"');
      text =
        `---\nsource: "${safeSrc}"\noutput: "${item.filename || "converted.md"}"\nestimated_tokens: ${estTok}\n---\n\n` +
        text;
    }
    if (cleaners.aiPrompt && item) {
      const safeSrc = (item.sourceName || "document").replace(/"/g, '\\"');
      text =
        `Analyze the following structured document and summarize key findings, numbers, and action items.\n\n<document name="${safeSrc}">\n${text.trim()}\n</document>\n`;
    }
    return text;
  }

  function setStatus(kind, message) {
    if (!statusBanner || !statusMsg) return;
    statusBanner.className = "status-banner" + (kind ? " " + kind : "");
    statusMsg.textContent = message;
  }

  function setViewMode(mode) {
    if (!mdOutput || !mdPreview || !viewRawBtn || !viewPreviewBtn) return;
    const isPreview = mode === "preview";
    viewRawBtn.classList.toggle("active", !isPreview);
    viewPreviewBtn.classList.toggle("active", isPreview);
    mdOutput.classList.toggle("hidden", isPreview);
    mdPreview.classList.toggle("hidden", !isPreview);
    if (isPreview) {
      mdPreview.innerHTML = renderSafeMarkdown(mdOutput.value || "");
    }
  }

  function updateMetrics(text, item) {
    const chars = text.length;
    const lines = text ? text.split(/\r?\n/).length : 0;
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    const estTokens = text.trim() ? Math.max(1, Math.round(chars / 4)) : 0;
    const chunks = Math.max(1, Math.ceil(estTokens / 1000));

    if (stats) {
      const msPart = item && item.elapsedMs != null ? ` • ${item.elapsedMs} ms` : "";
      stats.textContent = item && item.state === "done"
        ? `${item.filename} • ${lines} lines${msPart}`
        : "Ready";
    }

    if (ragMetrics) {
      ragMetrics.textContent = `${words.toLocaleString()} words • ~${estTokens.toLocaleString()} tokens • ${estTokens ? chunks : 0} RAG chunk(s) (1k)`;
    }

    if (contextBadge) {
      if (!estTokens) {
        contextBadge.textContent = "Ready";
      } else if (estTokens <= 128000) {
        contextBadge.textContent = "Fits 128k Context";
      } else if (estTokens <= 200000) {
        contextBadge.textContent = "Fits 200k Context";
      } else {
        contextBadge.textContent = "Fits 1M Context";
      }
    }
  }

  function renderQueue() {
    if (!queuePanel || !queueItems || !queueSummary || !downloadAllBtn) return;

    if (queue.length <= 1) {
      queuePanel.classList.add("hidden");
    } else {
      queuePanel.classList.remove("hidden");
    }

    const doneItems = queue.filter((q) => q.state === "done");
    queueSummary.textContent = `Batch queue (${doneItems.length}/${queue.length} converted)`;
    downloadAllBtn.disabled = doneItems.length < 2;

    queueItems.innerHTML = "";
    queue.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "queue-chip" + (item.id === activeId ? " active" : "");
      btn.setAttribute("data-state", item.state);
      btn.title = item.error ? `${item.file.name}: ${item.error}` : item.file.name;
      btn.innerHTML = `<span class="q-dot" aria-hidden="true"></span><span class="q-name">${escapeHtml(item.file.name)}</span>`;
      btn.addEventListener("click", () => {
        activeId = item.id;
        renderQueue();
        renderActiveOutput();
      });
      queueItems.appendChild(btn);
    });
  }

  function renderActiveOutput() {
    const item = queue.find((q) => q.id === activeId) || queue[0];
    if (!item) {
      mdOutput.value = "";
      copyBtn.disabled = true;
      downloadBtn.disabled = true;
      updateMetrics("", null);
      return;
    }

    if (fileInfo) {
      fileInfo.textContent = `${item.file.name} (${formatBytes(item.file.size)})`;
    }

    if (item.state === "done") {
      const processed = applyCleaners(item.rawMarkdown, item);
      mdOutput.value = processed;
      copyBtn.disabled = false;
      downloadBtn.disabled = false;
      updateMetrics(processed, item);
      if (viewPreviewBtn && viewPreviewBtn.classList.contains("active")) {
        mdPreview.innerHTML = renderSafeMarkdown(processed);
      }
    } else if (item.state === "error") {
      mdOutput.value = "";
      copyBtn.disabled = true;
      downloadBtn.disabled = true;
      updateMetrics("", null);
      setStatus("error", item.error || "Conversion failed");
    } else {
      copyBtn.disabled = true;
      downloadBtn.disabled = true;
    }
  }

  async function convertItem(item) {
    if (item.file.size > maxUploadBytes) {
      const limitMb = Math.round(maxUploadBytes / (1024 * 1024));
      item.state = "error";
      item.error = `Exceeds ${limitMb} MB limit`;
      return;
    }

    item.state = "working";
    renderQueue();
    const t0 = performance.now();

    try {
      const res = await fetch("/api/convert", {
        method: "POST",
        headers: {
          "Content-Type": "application/octet-stream",
          "X-Filename": encodeURIComponent(item.file.name),
        },
        body: item.file,
      });
      const rawText = await res.text();
      let data = {};
      try {
        data = JSON.parse(rawText);
      } catch {
        const cleanSnippet = rawText
          .replace(/<[^>]+>/g, " ")
          .replace(/\s+/g, " ")
          .trim()
          .slice(0, 180);
        throw new Error(
          cleanSnippet
            ? `Server error (HTTP ${res.status}): ${cleanSnippet}`
            : `Server returned HTTP ${res.status}`
        );
      }
      if (!res.ok || !data.ok) {
        throw new Error(data.error || "Conversion failed");
      }

      item.state = "done";
      item.sourceName = data.sourceName || item.file.name;
      item.filename = data.filename || "converted.md";
      item.rawMarkdown = data.markdown || "";
      item.elapsedMs = Math.round(performance.now() - t0);
    } catch (err) {
      item.state = "error";
      item.error = err.message;
    }
  }

  async function enqueueFiles(fileList) {
    const incoming = Array.from(fileList || []).slice(0, MAX_BATCH);
    if (!incoming.length) return;

    queue = incoming.map((file, idx) => ({
      id: `${Date.now()}-${idx}`,
      file,
      state: "queued",
      sourceName: file.name,
      filename: "converted.md",
      rawMarkdown: "",
      elapsedMs: null,
      error: null,
    }));
    activeId = queue[0].id;

    if (convertBtn) convertBtn.disabled = false;
    renderQueue();
    renderActiveOutput();
    await runQueue();
  }

  async function runQueue() {
    if (!queue.length) return;
    if (convertBtn) convertBtn.disabled = true;

    for (const item of queue) {
      setStatus("", `Converting ${item.file.name}...`);
      await convertItem(item);
      if (item.id === activeId || (item.state === "done" && !queue.some((q) => q.id === activeId && q.state === "done"))) {
        activeId = item.id;
      }
      renderQueue();
      renderActiveOutput();
    }

    const doneCount = queue.filter((q) => q.state === "done").length;
    const errCount = queue.filter((q) => q.state === "error").length;
    if (doneCount && !errCount) {
      setStatus(
        "ok",
        queue.length === 1
          ? `Converted to ${queue[0].filename} — temporary upload deleted.`
          : `Converted all ${doneCount} files cleanly — temporary uploads deleted.`
      );
    } else if (doneCount && errCount) {
      setStatus("error", `${doneCount} converted, ${errCount} failed. Click a red chip to inspect error.`);
    } else if (queue[0] && queue[0].error) {
      setStatus("error", queue[0].error);
    }
    if (convertBtn) convertBtn.disabled = false;
  }

  function triggerDownload(filename, content) {
    const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  // Sync live upload limit from /api/convert (50 MB locally, 4 MB on Vercel)
  fetch("/api/convert")
    .then((r) => (r.ok ? r.json() : null))
    .then((meta) => {
      if (!meta || !meta.maxUploadBytes) return;
      maxUploadBytes = meta.maxUploadBytes;
      if (limitHint && meta.maxUploadMb) {
        limitHint.textContent = `Max ${meta.maxUploadMb} MB/file (${meta.environment === "local" ? "local mode" : "serverless"}) • Up to ${MAX_BATCH} files`;
      }
    })
    .catch(() => {});

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        fileInput.click();
      }
    });
    fileInput.addEventListener("change", (e) => {
      if (e.target.files && e.target.files.length) {
        enqueueFiles(e.target.files);
      }
    });
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
    dropzone.addEventListener("dragleave", () => {
      dropzone.classList.remove("dragover");
    });
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files && e.dataTransfer.files.length) {
        enqueueFiles(e.dataTransfer.files);
      }
    });
  }

  if (convertBtn) convertBtn.addEventListener("click", runQueue);
  if (viewRawBtn) viewRawBtn.addEventListener("click", () => setViewMode("raw"));
  if (viewPreviewBtn) viewPreviewBtn.addEventListener("click", () => setViewMode("preview"));

  document.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sample = SAMPLES[btn.getAttribute("data-sample")];
      if (!sample) return;
      const file = new File([sample.content], sample.name, { type: sample.type });
      enqueueFiles([file]);
    });
  });

  document.querySelectorAll("[data-cleaner]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-cleaner");
      if (!key || !(key in cleaners)) return;
      cleaners[key] = !cleaners[key];
      btn.classList.toggle("active", cleaners[key]);
      btn.setAttribute("aria-pressed", cleaners[key] ? "true" : "false");
      renderActiveOutput();
    });
  });

  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      if (!mdOutput.value) return;
      await navigator.clipboard.writeText(mdOutput.value);
      const item = queue.find((q) => q.id === activeId);
      setStatus("ok", "Copied " + (item ? item.filename : "Markdown") + " to clipboard.");
    });
  }

  if (downloadBtn) {
    downloadBtn.addEventListener("click", () => {
      if (!mdOutput.value) return;
      const item = queue.find((q) => q.id === activeId);
      const fname = item ? item.filename : "converted.md";
      triggerDownload(fname, mdOutput.value);
      setStatus("ok", "Downloaded " + fname);
    });
  }

  if (downloadAllBtn) {
    downloadAllBtn.addEventListener("click", () => {
      const doneItems = queue.filter((q) => q.state === "done");
      if (!doneItems.length) return;
      const combined = doneItems
        .map((it) => `<!-- File: ${it.sourceName} -->\n\n${applyCleaners(it.rawMarkdown, it).trim()}`)
        .join("\n\n---\n\n") + "\n";
      triggerDownload("filetomd-bundle.md", combined);
      setStatus("ok", `Downloaded combined bundle (${doneItems.length} files).`);
    });
  }

  // Interactive 4-Step Pipeline Switcher
  const pipeTabs = document.querySelectorAll(".pipe-tab");
  const pipePanels = document.querySelectorAll(".pipeline-stage");
  pipeTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.getAttribute("data-pipe");
      pipeTabs.forEach((t) => {
        const active = t.getAttribute("data-pipe") === target;
        t.classList.toggle("active", active);
        t.setAttribute("aria-selected", active ? "true" : "false");
      });
      pipePanels.forEach((p) => {
        p.classList.toggle("hidden", p.getAttribute("data-pipe-panel") !== target);
      });
    });
  });

  // Format Capability Matrix Switcher
  const matrixBtns = document.querySelectorAll(".matrix-btn");
  const matrixPanels = document.querySelectorAll(".matrix-detail");
  matrixBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-format");
      matrixBtns.forEach((b) => {
        const active = b.getAttribute("data-format") === target;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", active ? "true" : "false");
      });
      matrixPanels.forEach((p) => {
        p.classList.toggle("hidden", p.getAttribute("data-format-panel") !== target);
      });
    });
  });

  // Code Snippet Copy Buttons
  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetEl = document.getElementById(btn.getAttribute("data-copy-target"));
      if (!targetEl) return;
      await navigator.clipboard.writeText(targetEl.textContent || "");
      const old = btn.textContent;
      btn.textContent = "Copied";
      setTimeout(() => {
        btn.textContent = old;
      }, 1600);
    });
  });
})();
