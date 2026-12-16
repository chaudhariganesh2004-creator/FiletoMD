(() => {
  const MAX_BYTES = 4 * 1024 * 1024;
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const fileInfo = document.getElementById("fileInfo");
  const convertBtn = document.getElementById("convertBtn");
  const copyBtn = document.getElementById("copyBtn");
  const downloadBtn = document.getElementById("downloadBtn");
  const statusMsg = document.getElementById("statusMsg");
  const mdOutput = document.getElementById("mdOutput");
  const stats = document.getElementById("stats");

  if (!dropzone || !fileInput) return;

  let selectedFile = null;
  let outputFilename = "converted.md";

  function formatBytes(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
  }

  function setFile(file) {
    if (!file) return;
    selectedFile = file;
    fileInfo.textContent = file.name + " (" + formatBytes(file.size) + ")";
    if (file.size > MAX_BYTES) {
      convertBtn.disabled = true;
      copyBtn.disabled = true;
      downloadBtn.disabled = true;
      statusMsg.className = "status error";
      statusMsg.textContent = "Error: File exceeds the 4.0 MB upload limit.";
      return;
    }
    convertBtn.disabled = false;
    statusMsg.className = "status";
    statusMsg.textContent = "Ready to convert.";
    convertSelectedFile();
  }

  async function convertSelectedFile() {
    if (!selectedFile) return;
    convertBtn.disabled = true;
    copyBtn.disabled = true;
    downloadBtn.disabled = true;
    statusMsg.className = "status";
    statusMsg.textContent = "Converting " + selectedFile.name + "...";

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
        throw new Error("Server returned HTTP " + res.status);
      }
      if (!res.ok || !data.ok) {
        throw new Error(data.error || "Conversion failed");
      }
      mdOutput.value = data.markdown;
      outputFilename = data.filename || "converted.md";
      const lines = data.markdown ? data.markdown.split(/\r?\n/).length : 0;
      const chars = data.markdown ? data.markdown.length : 0;
      stats.textContent = outputFilename + " • " + lines + " lines • " + chars + " chars";
      statusMsg.className = "status ok";
      statusMsg.textContent = "Converted successfully to " + outputFilename;
      copyBtn.disabled = false;
      downloadBtn.disabled = false;
    } catch (err) {
      statusMsg.className = "status error";
      statusMsg.textContent = "Error: " + err.message;
    } finally {
      convertBtn.disabled = selectedFile.size > MAX_BYTES;
    }
  }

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

  convertBtn.addEventListener("click", convertSelectedFile);

  copyBtn.addEventListener("click", async () => {
    if (!mdOutput.value) return;
    await navigator.clipboard.writeText(mdOutput.value);
    statusMsg.className = "status ok";
    statusMsg.textContent = "Markdown copied to clipboard.";
  });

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
    statusMsg.className = "status ok";
    statusMsg.textContent = "Downloaded " + outputFilename;
  });
})();
