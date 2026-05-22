/**
 * AutoVault – main.js
 * Front-end: HTML5 · CSS3 · JavaScript
 */

// ── Navbar scroll effect ────────────────────────────────────────────────────
window.addEventListener('scroll', () => {
  document.getElementById('navbar')?.classList.toggle('scrolled', window.scrollY > 10);
});

// ── Mobile menu ─────────────────────────────────────────────────────────────
function toggleMobileMenu() {
  document.getElementById('mobile-menu')?.classList.toggle('open');
}

// Close mobile menu on outside click
document.addEventListener('click', (e) => {
  const menu = document.getElementById('mobile-menu');
  const btn   = document.getElementById('hamburger');
  if (menu && btn && !menu.contains(e.target) && !btn.contains(e.target)) {
    menu.classList.remove('open');
  }
});

// ── Auto-dismiss flash messages ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => el.remove(), 5000);
  });
});

// ── Smooth anchor scrolling ─────────────────────────────────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth' }); }
  });
});

// ── Number formatting helper ─────────────────────────────────────────────────
function fmtINR(n) {
  return '₹' + Number(n).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

// ── Star rating (feedback page) ──────────────────────────────────────────────
function setRating(n) {
  const input = document.getElementById('rating-input');
  const label = document.getElementById('rating-label');
  if (!input) return;
  input.value = n;
  document.querySelectorAll('.star').forEach((s, i) => s.classList.toggle('active', i < n));
  const labels = ['', 'Poor 😞', 'Fair 😐', 'Good 🙂', 'Great 😊', 'Excellent! 🤩'];
  if (label) label.textContent = labels[n] || '';
}

// ── Confirm delete ───────────────────────────────────────────────────────────
function confirmDelete(form) {
  if (confirm('Are you sure you want to remove this listing?')) form.submit();
}

// ── Depreciation API + live preview (list_vehicle page) ─────────────────────
let debounceTimer;
function livePreview() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(_doLivePreview, 350);
}

async function _doLivePreview() {
  const g = id => document.getElementById(id);
  const brand = g('l-brand')?.value || '';
  const model = g('l-model')?.value || '';
  const year  = parseInt(g('l-year')?.value) || 0;
  const fuel  = g('l-fuel')?.value || 'Petrol';
  const mil   = parseInt(g('l-mil')?.value) || 0;
  const cond  = g('l-cond')?.value || 'Good';
  const orig  = parseFloat(g('l-orig')?.value) || 0;
  const ask   = parseFloat(g('l-ask')?.value) || 0;
  const emoji = g('l-emoji')?.value || '🚗';

  if (g('p-emoji')) g('p-emoji').textContent = emoji;
  if (g('p-title')) g('p-title').textContent = (brand || 'Brand') + ' ' + (model || 'Model');

  const tags = [fuel, cond, year].filter(Boolean);
  if (g('p-tags')) g('p-tags').innerHTML = tags.map(t => `<span class="vtag">${t}</span>`).join('');

  if (orig && year) {
    try {
      const res = await fetch(
        `/api/depreciation?orig_price=${orig}&year=${year}&fuel_type=${encodeURIComponent(fuel)}&condition=${encodeURIComponent(cond)}&mileage=${mil}`
      );
      const d = await res.json();
      if (!d.error) {
        const disp = ask || d.cur_val;
        if (g('p-price')) g('p-price').textContent = fmtINR(disp);
        if (g('p-dep'))   g('p-dep').textContent   = `Market value: ${fmtINR(d.cur_val)} (−${d.dep_pct}%)`;
        if (g('dep-est-body')) g('dep-est-body').innerHTML = `
          <div class="formula-grid">
            <div class="frow"><span class="fl">Original Price</span><span class="fv">${fmtINR(orig)}</span></div>
            <div class="frow"><span class="fl">Depreciation (${d.dep_pct}%)</span><span class="fv neg">−${fmtINR(d.dep_amt)}</span></div>
            <div class="frow" style="background:rgba(232,255,62,.05)">
              <span class="fl text-accent">Market Value</span>
              <span class="fv text-accent">${fmtINR(d.cur_val)}</span>
            </div>
          </div>`;
      }
    } catch (e) { /* network error — silent */ }
  }
}

// ── Password strength meter (signup page) ───────────────────────────────────
function checkStrength() {
  const p    = document.getElementById('su-pass')?.value || document.getElementById('pwd')?.value || '';
  const fill = document.getElementById('strength-fill');
  const lbl  = document.getElementById('strength-label');
  if (!fill) return;
  let s = 0;
  if (p.length >= 8)          s++;
  if (/[A-Z]/.test(p))        s++;
  if (/[0-9]/.test(p))        s++;
  if (/[^A-Za-z0-9]/.test(p)) s++;
  const colors = ['#ff4455', '#f59e0b', '#86efac', '#22c55e'];
  const labels = ['Weak', 'Fair', 'Good', 'Strong'];
  fill.style.width    = (s * 25) + '%';
  fill.style.background = colors[s - 1] || '#ff4455';
  if (lbl) { lbl.textContent = p ? (labels[s - 1] || 'Weak') + ' password' : 'Enter a password'; lbl.style.color = colors[s - 1] || 'var(--muted)'; }
}
