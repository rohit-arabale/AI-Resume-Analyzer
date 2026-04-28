const dropZone    = document.getElementById('dropZone');
const fileInput   = document.getElementById('fileInput');
const filePreview = document.getElementById('filePreview');
const fileName    = document.getElementById('fileName');
const fileSize    = document.getElementById('fileSize');
const removeFile  = document.getElementById('removeFile');
const analyzeBtn  = document.getElementById('analyzeBtn');
const uploadError = document.getElementById('uploadError');
const errorText   = document.getElementById('errorText');
const loadingOverlay = document.getElementById('loadingOverlay');

// ── Click to open file dialog ─────────────────────────────────────────────────
dropZone.addEventListener('click', () => fileInput.click());

// ── Drag-and-drop ─────────────────────────────────────────────────────────────
['dragenter', 'dragover'].forEach(evt =>
  dropZone.addEventListener(evt, e => { e.preventDefault(); dropZone.classList.add('drag-over'); })
);
['dragleave', 'drop'].forEach(evt =>
  dropZone.addEventListener(evt, e => { e.preventDefault(); dropZone.classList.remove('drag-over'); })
);
dropZone.addEventListener('drop', e => {
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});

// ── File input change ─────────────────────────────────────────────────────────
fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) handleFile(fileInput.files[0]);
});

function handleFile(file) {
  hideError();
  const ext = file.name.split('.').pop().toLowerCase();
  if (!['pdf', 'docx'].includes(ext)) {
    showError('Only PDF and DOCX files are supported.');
    return;
  }
  if (file.size > 5 * 1024 * 1024) {
    showError('File is too large. Maximum size is 5 MB.');
    return;
  }
  // Show preview
  fileName.textContent = file.name;
  fileSize.textContent = formatSize(file.size);
  filePreview.style.display = 'block';
  analyzeBtn.disabled = false;

  // Store for upload
  analyzeBtn._file = file;
}

removeFile.addEventListener('click', () => {
  fileInput.value = '';
  filePreview.style.display = 'none';
  analyzeBtn.disabled = true;
  analyzeBtn._file = null;
  hideError();
});

// ── Submit ────────────────────────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
  const file = analyzeBtn._file;
  if (!file) return;

  showLoading();

  const formData = new FormData();
  formData.append('resume', file);

  try {
    const response = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await response.json();

    if (!response.ok) {
      hideLoading();
      showError(data.error || 'Analysis failed. Please try again.');
      return;
    }

    // Store results in sessionStorage and redirect
    sessionStorage.setItem('resumeResults', JSON.stringify(data));
    window.location.href = '/results';

  } catch (err) {
    hideLoading();
    showError('Network error. Please check your connection and try again.');
    console.error(err);
  }
});

// ── Loading animation ─────────────────────────────────────────────────────────
const loadingSteps = [
  { id: 'ls1', title: 'Extracting text from resume…', sub: 'Reading your document', pct: 25 },
  { id: 'ls2', title: 'Detecting skills with NLP…',   sub: 'Identifying technologies and tools', pct: 50 },
  { id: 'ls3', title: 'Predicting career role…',      sub: 'Running ML model', pct: 75 },
  { id: 'ls4', title: 'Generating AI insights…',      sub: 'Almost done!', pct: 95 },
];

function showLoading() {
  loadingOverlay.style.display = 'flex';
  document.body.style.overflow = 'hidden';

  let step = 0;
  const bar = document.getElementById('loadingBar');
  const title = document.getElementById('loadingTitle');
  const subtitle = document.getElementById('loadingSubtitle');

  function nextStep() {
    if (step > 0) {
      const prev = document.getElementById(loadingSteps[step - 1].id);
      if (prev) { prev.classList.remove('active'); prev.classList.add('done'); }
    }
    if (step < loadingSteps.length) {
      const cur = loadingSteps[step];
      const el = document.getElementById(cur.id);
      if (el) el.classList.add('active');
      bar.style.width = cur.pct + '%';
      title.textContent = cur.title;
      subtitle.textContent = cur.sub;
      step++;
    }
  }

  nextStep();
  const interval = setInterval(() => {
    if (step < loadingSteps.length) nextStep();
    else clearInterval(interval);
  }, 1200);
}

function hideLoading() {
  loadingOverlay.style.display = 'none';
  document.body.style.overflow = '';
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function showError(msg) {
  errorText.textContent = msg;
  uploadError.style.display = 'flex';
}
function hideError() { uploadError.style.display = 'none'; }

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}
