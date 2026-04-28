// ── Load data from sessionStorage ────────────────────────────────────────────
const raw = sessionStorage.getItem('resumeResults');

if (!raw) {
  document.getElementById('noData').style.display = 'flex';
} else {
  const data = JSON.parse(raw);
  document.getElementById('dashboard').style.display = 'block';
  renderDashboard(data);
}

function renderDashboard(data) {
  const { role, confidence, skills, missing_skills, matched_skills, required_skills, tips, roadmap } = data;

  // ── Role & confidence ───────────────────────────────────────────────────────
  document.getElementById('roleName').textContent = role;
  document.getElementById('ringPct').textContent   = confidence + '%';
  document.getElementById('roleIcon').textContent  = roleEmoji(role);

  // Confidence ring
  const circumference = 2 * Math.PI * 50; // r=50
  const offset = circumference * (1 - confidence / 100);
  const ringFill = document.getElementById('ringFill');

  // Insert SVG gradient def
  const svgEl = ringFill.closest('svg');
  svgEl.innerHTML = `
    <defs>
      <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#6366f1"/>
        <stop offset="100%" stop-color="#06b6d4"/>
      </linearGradient>
    </defs>
    <circle cx="60" cy="60" r="50" class="ring-bg"/>
    <circle cx="60" cy="60" r="50" class="ring-fill" id="ringFill"
      stroke="url(#ringGrad)"
      stroke-dasharray="${circumference}"
      stroke-dashoffset="${circumference}"
    />
  `;
  setTimeout(() => {
    document.getElementById('ringFill').style.strokeDashoffset = offset;
  }, 200);

  // ── Skill pie chart ─────────────────────────────────────────────────────────
  const matchedCount = matched_skills.length;
  const missingCount = missing_skills.length;

  const ctx = document.getElementById('skillPieChart').getContext('2d');
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Matched Skills', 'Missing Skills', 'Other Skills'],
      datasets: [{
        data: [matchedCount, missingCount, Math.max(0, skills.length - matchedCount)],
        backgroundColor: ['#10b981', '#ef4444', '#6366f1'],
        borderWidth: 0,
        hoverOffset: 6,
      }],
    },
    options: {
      cutout: '72%',
      plugins: { legend: { display: false }, tooltip: { callbacks: {
        label: ctx => ` ${ctx.label}: ${ctx.parsed}`
      }}},
    },
  });

  // Legend
  const legendData = [
    { color: '#10b981', label: `Matched (${matchedCount})` },
    { color: '#ef4444', label: `Missing (${missingCount})` },
    { color: '#6366f1', label: `Other Detected (${Math.max(0, skills.length - matchedCount)})` },
  ];
  document.getElementById('chartLegend').innerHTML = legendData.map(l => `
    <div class="legend-item">
      <div class="legend-dot" style="background:${l.color}"></div>
      <span>${l.label}</span>
    </div>
  `).join('');

  // ── Skill gap bars ──────────────────────────────────────────────────────────
  const gapList = document.getElementById('skillGapList');
  if (required_skills.length === 0) {
    gapList.innerHTML = '<p style="color:var(--text-muted);font-size:.9rem">No required skills data available for this role.</p>';
  } else {
    gapList.innerHTML = required_skills.map(skill => {
      const have = matched_skills.includes(skill);
      return `
        <div class="gap-item">
          <div class="gap-item-header">
            <span class="gap-skill-name">${capitalise(skill)}</span>
            <span class="gap-status ${have ? 'have' : 'missing'}">${have ? '✓ You have this' : '✗ Missing'}</span>
          </div>
          <div class="gap-bar">
            <div class="gap-bar-fill ${have ? 'have' : 'missing'}" style="width:${have ? 100 : 0}%"></div>
          </div>
        </div>
      `;
    }).join('');
  }
  // Animate bars
  setTimeout(() => {
    document.querySelectorAll('.gap-bar-fill.have').forEach(el => el.style.width = '100%');
    document.querySelectorAll('.gap-bar-fill.missing').forEach(el => el.style.width = '20%');
  }, 300);

  // ── Detected skills chips ───────────────────────────────────────────────────
  document.getElementById('skillCount').textContent = skills.length + ' skills';
  document.getElementById('skillChips').innerHTML = skills.length
    ? skills.map(s => `<span class="skill-chip">${capitalise(s)}</span>`).join('')
    : '<p style="color:var(--text-muted);font-size:.9rem">No specific skills detected. Try a resume with a dedicated Skills section.</p>';

  // ── AI Tips ─────────────────────────────────────────────────────────────────
  document.getElementById('resumeTips').textContent  = tips || 'No tips available.';
  document.getElementById('careerRoadmap').textContent = roadmap || 'No roadmap available.';
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function capitalise(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function roleEmoji(role) {
  const map = {
    'Data Scientist': '📊',
    'Web Developer': '🌐',
    'AI Engineer': '🤖',
    'Cloud Engineer': '☁️',
    'Cybersecurity Analyst': '🛡️',
    'Data Engineer': '🗄️',
    'Mobile Developer': '📱',
    'DevOps Engineer': '⚙️',
  };
  return map[role] || '🎯';
}
