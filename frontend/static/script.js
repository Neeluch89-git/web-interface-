document.addEventListener("DOMContentLoaded", () => {

  /* =====================================================
     LOAD HISTORY FOR ALL FEATURES
  ===================================================== */
  loadHistory("yt_history", "history-list");
  loadHistory("denoise_history", "denoise-history");
  loadHistory("silence_history", "silence-history");


  /* =====================================================
     TIME UTILITY FUNCTION
  ===================================================== */
  function timeToSeconds(timeStr) {
    if (!timeStr) return 0;

    const parts = timeStr.trim().split(":").map(Number);

    if (parts.length === 1) return parts[0];
    if (parts.length === 2) return parts[0] * 60 + parts[1];
    if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];

    throw new Error("Invalid time format");
  }


 /* =====================================================
   YOUTUBE FEATURE (FINAL CORRECT FIX)
===================================================== */
const ytBtn = document.getElementById("ytBtn");

if (ytBtn) {
  ytBtn.onclick = async () => {

    const urlInput = document.getElementById("url");
    const fileInput = document.getElementById("file_upload");
    const startInput = document.getElementById("start");
    const endInput = document.getElementById("end");
    const nameInput = document.getElementById("customNameYT");
    const out = document.getElementById("output");

    if (!startInput || !endInput || !out) return;

    const url = urlInput ? urlInput.value.trim() : "";
    const file = fileInput ? fileInput.files[0] : null;
    const startRaw = startInput.value;
    const endRaw = endInput.value;
    const filename = nameInput ? nameInput.value.trim() : "";

    if (!url && !file) {
      out.innerHTML = "❌ Enter URL or Upload File";
      return;
    }

    let startSeconds = 0;
    let endSeconds = 0;

    try {
      startSeconds = timeToSeconds(startRaw);
      endSeconds = timeToSeconds(endRaw);
    } catch (e) {
      out.innerHTML = "❌ Invalid time format";
      return;
    }

    out.innerHTML = "Extracting...";

    // ✅ Always use FormData
    const fd = new FormData();

    if (url) fd.append("url", url);
    if (file) fd.append("file_upload", file);

    fd.append("start_time", startSeconds);
    fd.append("end_time", endSeconds);
    fd.append("filename", filename);

    const res = await fetch("/api/youtube/extract", {
      method: "POST",
      body: fd
    });

    const data = await res.json();

    if (!data.mp3 || !data.wav) {
      out.innerHTML = "❌ Extraction failed.";
      return;
    }

    out.innerHTML = `
  <div style="display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
    <h4 style="margin:0;">${data.filename}</h4>
    <audio controls src="${data.mp3}"></audio>
  </div>
  <div style="margin-top:6px;">
    <a href="${data.wav}" download>⬇ Download WAV</a> |
    <a href="${data.mp3}" download>⬇ Download MP3</a>
  </div>
`;

    saveToHistory("yt_history", data);
    loadHistory("yt_history", "history-list");
  };
}
  /* =====================================================
   DENOISE FEATURE (FIXED)
===================================================== */
const denoiseBtn = document.getElementById("denoiseBtn");

if (denoiseBtn) {
  denoiseBtn.onclick = async () => {

    const fileInput = document.getElementById("denoiseFile");
    const nameInput = document.getElementById("customNameDenoise");
    const output = document.getElementById("denoiseOutput");

    if (!fileInput || !output) return;

    const file = fileInput.files[0];
    if (!file) {
      output.innerHTML = "❌ Select a file";
      return;
    }

    const filename = nameInput ? nameInput.value.trim() : "";

    const fd = new FormData();
    fd.append("file", file);
    fd.append("filename", filename);

    output.innerHTML = "Denoising...";

    const res = await fetch("/api/audio/denoise", {
      method: "POST",
      body: fd
    });

    const data = await res.json();

    if (!data.mp3 || !data.wav) {
      output.innerHTML = "❌ Denoising failed.";
      return;
    }

    output.innerHTML = `
      <div style="display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
        <h4 style="margin:0;">${data.filename}</h4>
        <audio controls src="${data.mp3}?t=${Date.now()}"></audio>
      </div>
      <div style="margin-top:6px;">
        <a href="${data.wav}" download>⬇ Download WAV</a> |
        <a href="${data.mp3}" download>⬇ Download MP3</a>
      </div>
    `;

    saveToHistory("denoise_history", data);
    loadHistory("denoise_history", "denoise-history");
  };
}


  /* =====================================================
     🔇 ADD SILENCE FEATURE (FIXED CORRECTLY)
  ===================================================== */

  const silenceBtn = document.getElementById("silenceBtn");

  if (silenceBtn) {
    silenceBtn.onclick = async () => {

      const fileInput = document.getElementById("silenceFile");
      const silenceBeforeInput = document.getElementById("silenceBefore");
      const silenceAfterInput = document.getElementById("silenceAfter");
      const filenameInput = document.getElementById("customNameSilence");
      const output = document.getElementById("silenceOutput");

      if (!fileInput || !filenameInput || !output) return;

      if (!fileInput.files.length) {
        output.innerHTML = "❌ Please select a file.";
        return;
      }

      const silenceBefore = parseInt(silenceBeforeInput.value) || 0;
      const silenceAfter = parseInt(silenceAfterInput.value) || 0;
      const filename = filenameInput.value.trim();

      if (!filename) {
        output.innerHTML = "❌ Please enter file name.";
        return;
      }

      const fd = new FormData();
      fd.append("file", fileInput.files[0]);
      fd.append("silence_before", silenceBefore);
      fd.append("silence_after", silenceAfter);
      fd.append("filename", filename);

      output.innerHTML = "Processing...";

      try {
        const res = await fetch("/api/silence/add", {
          method: "POST",
          body: fd
        });

        const data = await res.json();

        if (!data.mp3 || !data.wav) {
          output.innerHTML = "❌ Processing failed.";
          return;
        }

        output.innerHTML = `
          <h4>${data.filename}</h4>
          <audio controls src="${data.mp3}?t=${Date.now()}"></audio><br>
          <a href="${data.wav}" download>⬇ Download WAV</a> |
          <a href="${data.mp3}" download>⬇ Download MP3</a>
        `;

        saveToHistory("silence_history", data);
        loadHistory("silence_history", "silence-history");

      } catch (err) {
        console.error(err);
        output.innerHTML = "❌ Processing error.";
      }
    };
  }

});



/* =====================================================
   HISTORY SYSTEM (UNCHANGED)
===================================================== */

function saveToHistory(key, fileData) {
  if (!fileData) return;

  const history = JSON.parse(localStorage.getItem(key)) || [];
  history.unshift(fileData);
  localStorage.setItem(key, JSON.stringify(history));
}

function loadHistory(key, containerId) {
  const box = document.getElementById(containerId);
  if (!box) return;

  box.innerHTML = "";
  const history = JSON.parse(localStorage.getItem(key)) || [];

  history.forEach((item, index) => {

    if (!item || !item.mp3) return;

    const div = document.createElement("div");
    div.className = "audio-card";

    div.innerHTML = `
      <h4 style="margin:4px 0;">${item.filename}</h4>
      <audio controls src="${item.mp3}" style="width:100%; margin-bottom:6px;"></audio>
      <div style="display:flex;gap:12px;font-size:14px;">
        <a href="${item.wav}" download>Download WAV</a>
        <a href="${item.mp3}" download>Download MP3</a>
        <span style="cursor:pointer;color:red;"
          onclick="deleteHistory('${key}', ${index}, '${containerId}')">Delete</span>
      </div>
    `;

    box.appendChild(div);
  });
}

function deleteHistory(key, index, containerId) {
  const history = JSON.parse(localStorage.getItem(key)) || [];
  history.splice(index, 1);
  localStorage.setItem(key, JSON.stringify(history));
  loadHistory(key, containerId);
}


// ======= LOGIN FORM CLIENT VALIDATION =======
document.addEventListener('DOMContentLoaded', () => {
  const loginForm = document.getElementById('loginForm');
  if (!loginForm) return;

  loginForm.addEventListener('submit', (e) => {
    const username = document.getElementById('username');
    const password = document.getElementById('password');

    if (!username.value || !password.value) {
      e.preventDefault();
      alert('Please enter username and password');
      return;
    }

    // Allow form to submit to server route - no AJAX by default
  });
});
