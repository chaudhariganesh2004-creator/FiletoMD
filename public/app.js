(() => {
  let maxUploadBytes = 4 * 1024 * 1024;
  const MAX_BATCH = 10;

  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const fileInfo = document.getElementById("fileInfo");
  const limitHint = document.getElementById("limitHint");
  const headerLimitMeta = document.getElementById("headerLimitMeta");
  const convertBtn = document.getElementById("convertBtn");
  const copyBtn = document.getElementById("copyBtn");
  const downloadBtn = document.getElementById("downloadBtn");
  const downloadAllBtn = document.getElementById("downloadAllBtn");
  const statusMsg = document.getElementById("statusMsg");
  const statusBanner = document.getElementById("statusBanner");
  const queuePanel = document.getElementById("queuePanel");
  const queueSummary = document.getElementById("queueSummary");
  const queueItems = document.getElementById("queueItems");
  const emptyState = document.getElementById("emptyState");
  const mdOutput = document.getElementById("mdOutput");
  const mdPreview = document.getElementById("mdPreview");
  const ragMetrics = document.getElementById("ragMetrics");
  const contextBadge = document.getElementById("contextBadge");
  const viewRawBtn = document.getElementById("viewRawBtn");
  const viewPreviewBtn = document.getElementById("viewPreviewBtn");
  const copyApiSnippet = document.getElementById("copyApiSnippet");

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
      text =
        text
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
      text = `Analyze the following structured document and summarize key findings, numbers, and action items.\n\n<document name="${safeSrc}">\n${text.trim()}\n</document>\n`;
    }
    return text;
  }

  function setStatus(kind, message) {
    if (!statusBanner || !statusMsg) return;
    statusBanner.className = "canvas-status" + (kind ? " " + kind : "");
    statusMsg.textContent = message;
  }

  function setViewMode(mode) {
    if (!mdOutput || !mdPreview || !viewRawBtn || !viewPreviewBtn) return;
    const isPreview = mode === "preview";
    viewRawBtn.classList.toggle("active", !isPreview);
    viewPreviewBtn.classList.toggle("active", isPreview);

    const hasContent = Boolean(mdOutput.value);
    if (emptyState) emptyState.classList.toggle("hidden", hasContent);
    mdOutput.classList.toggle("hidden", !hasContent || isPreview);
    mdPreview.classList.toggle("hidden", !hasContent || !isPreview);
    if (hasContent && isPreview) {
      mdPreview.innerHTML = renderSafeMarkdown(mdOutput.value);
    }
  }

  function updateMetrics(text, item) {
    const chars = text.length;
    const lines = text ? text.split(/\r?\n/).length : 0;
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    const estTokens = text.trim() ? Math.max(1, Math.round(chars / 4)) : 0;
    const chunks = estTokens ? Math.max(1, Math.ceil(estTokens / 1000)) : 0;

    if (ragMetrics) {
      ragMetrics.textContent = `${lines} lines · ${words.toLocaleString()} words · ~${estTokens.toLocaleString()} tokens · ${chunks} chunk(s)`;
    }

    if (contextBadge) {
      if (!estTokens) {
        contextBadge.textContent = "Ready";
      } else {
        const ms = item && item.elapsedMs != null ? `${item.elapsedMs} ms · ` : "";
        const windowLabel =
          estTokens <= 128000 ? "128k" : estTokens <= 200000 ? "200k" : "1M";
        contextBadge.textContent = `${ms}Fits ${windowLabel} context`;
      }
    }
  }

  function renderQueue() {
    if (!queuePanel || !queueItems || !queueSummary || !downloadAllBtn) return;

    queuePanel.classList.toggle("hidden", queue.length === 0);
    const doneItems = queue.filter((q) => q.state === "done");
    queueSummary.textContent = `Files (${doneItems.length}/${queue.length})`;
    downloadAllBtn.disabled = doneItems.length < 2;

    queueItems.innerHTML = "";
    queue.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "queue-row" + (item.id === activeId ? " active" : "");
      btn.setAttribute("data-state", item.state);
      btn.title = item.error ? `${item.file.name}: ${item.error}` : item.file.name;
      btn.innerHTML = `<span class="q-dot" aria-hidden="true"></span><span class="q-name">${escapeHtml(item.file.name)}</span><span class="q-size">${formatBytes(item.file.size)}</span>`;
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
      if (emptyState) emptyState.classList.remove("hidden");
      mdOutput.classList.add("hidden");
      mdPreview.classList.add("hidden");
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
      setViewMode(viewPreviewBtn && viewPreviewBtn.classList.contains("active") ? "preview" : "raw");
    } else if (item.state === "error") {
      mdOutput.value = "";
      copyBtn.disabled = true;
      downloadBtn.disabled = true;
      if (emptyState) emptyState.classList.remove("hidden");
      mdOutput.classList.add("hidden");
      mdPreview.classList.add("hidden");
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
      if (
        item.id === activeId ||
        (item.state === "done" && !queue.some((q) => q.id === activeId && q.state === "done"))
      ) {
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
          : `Converted ${doneCount} files — temporary uploads deleted.`
      );
    } else if (doneCount && errCount) {
      setStatus("error", `${doneCount} converted, ${errCount} failed.`);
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
        limitHint.textContent = `${meta.maxUploadMb} MB max · ${meta.environment === "local" ? "Local" : "Serverless"}`;
      }
      if (headerLimitMeta && meta.maxUploadMb) {
        headerLimitMeta.textContent = `Up to ${meta.maxUploadMb} MB/file · Max ${MAX_BATCH} files`;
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
      if (e.target.files && e.target.files.length) enqueueFiles(e.target.files);
    });
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files && e.dataTransfer.files.length) enqueueFiles(e.dataTransfer.files);
    });
  }

  if (convertBtn) convertBtn.addEventListener("click", runQueue);
  if (viewRawBtn) viewRawBtn.addEventListener("click", () => setViewMode("raw"));
  if (viewPreviewBtn) viewPreviewBtn.addEventListener("click", () => setViewMode("preview"));

  document.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sample = SAMPLES[btn.getAttribute("data-sample")];
      if (!sample) return;
      enqueueFiles([new File([sample.content], sample.name, { type: sample.type })]);
    });
  });

  document.querySelectorAll("[data-cleaner]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-cleaner");
      if (!key || !(key in cleaners)) return;
      cleaners[key] = !cleaners[key];
      btn.setAttribute("aria-checked", cleaners[key] ? "true" : "false");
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
      const combined =
        doneItems
          .map((it) => `<!-- File: ${it.sourceName} -->\n\n${applyCleaners(it.rawMarkdown, it).trim()}`)
          .join("\n\n---\n\n") + "\n";
      triggerDownload("filetomd-bundle.md", combined);
      setStatus("ok", `Downloaded combined bundle (${doneItems.length} files).`);
    });
  }

  // Tabbed API Code Snippet Switcher (cURL | Python)
  const codeTabs = document.querySelectorAll("[data-code-tab]");
  const codePanels = document.querySelectorAll("[data-code-panel]");
  codeTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const lang = tab.getAttribute("data-code-tab");
      codeTabs.forEach((t) => t.classList.toggle("active", t.getAttribute("data-code-tab") === lang));
      codePanels.forEach((p) => p.classList.toggle("hidden", p.getAttribute("data-code-panel") !== lang));
    });
  });

  if (copyApiSnippet) {
    copyApiSnippet.addEventListener("click", async () => {
      const visible = Array.from(codePanels).find((p) => !p.classList.contains("hidden"));
      if (!visible) return;
      await navigator.clipboard.writeText(visible.textContent || "");
      copyApiSnippet.textContent = "Copied";
      setTimeout(() => {
        copyApiSnippet.textContent = "Copy";
      }, 1500);
    });
  }
})();
