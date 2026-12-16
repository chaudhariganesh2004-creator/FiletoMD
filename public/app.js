(() => {
  const MAX_BYTES = 4 * 1024 * 1024;
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const fileInfo = document.getElementById("fileInfo");
  const convertBtn = document.getElementById("convertBtn");
  const copyBtn = document.getElementById("copyBtn");
  const downloadBtn = document.getElementById("downloadBtn");
  const statusMsg = document.getElementById("statusMsg");
  const statusBanner = document.getElementById("statusBanner");
  const mdOutput = document.getElementById("mdOutput");
  const mdPreview = document.getElementById("mdPreview");
  const stats = document.getElementById("stats");
  const viewRawBtn = document.getElementById("viewRawBtn");
  const viewPreviewBtn = document.getElementById("viewPreviewBtn");

  let selectedFile = null;
  let outputFilename = "converted.md";

  const SAMPLES = {
    csv: {
      name: "q4-revenue-sample.csv",
      type: "text/csv",
      content: "Segment,Q3_USD,Q4_USD,Growth\nEnterprise,142000,198500,+39.8%\nMid-Market,88400,114200,+29.2%\nSelf-Serve,41200,59800,+45.1%\n",
    },
    html: {
      name: "release-notes-sample.html",
      type: "text/html",
      content: "<html><body><h1>API Release v2.4</h1><p>Zero-retention conversion endpoint for RAG pipelines.</p><ul><li>Preserves headings and pipe tables</li><li>Strips inline script boilerplate</li></ul></body></html>",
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

  function setFile(file) {
    if (!file) return;
    selectedFile = file;
    fileInfo.textContent = file.name + " (" + formatBytes(file.size) + ")";
    if (file.size > MAX_BYTES) {
      convertBtn.disabled = true;
      copyBtn.disabled = true;
      downloadBtn.disabled = true;
      setStatus("error", "File exceeds the 4.0 MB upload limit. Split or compress before uploading.");
      return;
    }
    convertBtn.disabled = false;
    setStatus("", "Uploading and converting " + file.name + "...");
    convertSelectedFile();
  }

  async function convertSelectedFile() {
    if (!selectedFile) return;
    convertBtn.disabled = true;
    copyBtn.disabled = true;
    downloadBtn.disabled = true;
    const t0 = performance.now();

    try {
      const res = await fetch("/api/convert", {
        method: "POST",
        headers: {
          "Content-Type": "application/octet-stream",
          "X-Filename": encodeURIComponent(selectedFile.name),
        },
        body: selectedFile,
      });
      const rawText = await res.text();
      let data = {};
      try {
        data = JSON.parse(rawText);
      } catch {
        const cleanSnippet = rawText.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim().slice(0, 180);
        throw new Error(
          cleanSnippet
            ? `Server error (HTTP ${res.status}): ${cleanSnippet}`
            : `Server returned HTTP ${res.status}`
        );
      }
      if (!res.ok || !data.ok) {
        throw new Error(data.error || "Conversion failed");
      }

      const elapsed = Math.round(performance.now() - t0);
      mdOutput.value = data.markdown || "";
      outputFilename = data.filename || "converted.md";

      const lines = mdOutput.value ? mdOutput.value.split(/\r?\n/).length : 0;
      const chars = mdOutput.value.length;
      const estTokens = Math.max(1, Math.round(chars / 4));
      stats.textContent = `${outputFilename} • ${lines} lines • ~${estTokens} tokens • ${elapsed} ms`;
      setStatus("ok", "Converted to " + outputFilename + " — temporary upload deleted.");
      copyBtn.disabled = false;
      downloadBtn.disabled = false;

      if (viewPreviewBtn && viewPreviewBtn.classList.contains("active")) {
        mdPreview.innerHTML = renderSafeMarkdown(mdOutput.value);
      }
    } catch (err) {
      setStatus("error", err.message);
    } finally {
      convertBtn.disabled = selectedFile.size > MAX_BYTES;
    }
  }

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        fileInput.click();
      }
    });
    fileInput.addEventListener("change", (e) => {
      if (e.target.files && e.target.files[0]) setFile(e.target.files[0]);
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
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        setFile(e.dataTransfer.files[0]);
      }
    });
  }

  if (convertBtn) convertBtn.addEventListener("click", convertSelectedFile);
  if (viewRawBtn) viewRawBtn.addEventListener("click", () => setViewMode("raw"));
  if (viewPreviewBtn) viewPreviewBtn.addEventListener("click", () => setViewMode("preview"));

  document.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sample = SAMPLES[btn.getAttribute("data-sample")];
      if (!sample) return;
      const file = new File([sample.content], sample.name, { type: sample.type });
      setFile(file);
    });
  });

  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      if (!mdOutput.value) return;
      await navigator.clipboard.writeText(mdOutput.value);
      setStatus("ok", "Copied " + outputFilename + " to clipboard.");
    });
  }

  if (downloadBtn) {
    downloadBtn.addEventListener("click", () => {
      if (!mdOutput.value) return;
      const blob = new Blob([mdOutput.value], { type: "text/markdown;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = outputFilename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      setStatus("ok", "Downloaded " + outputFilename);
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
