// Mobile menu, accessibility panel, bot-safe email links, contact form status.
(function () {
  var html = document.documentElement;

  var toggle = document.querySelector('.menu-toggle');
  var mnav = document.getElementById('mobile-nav');
  if (toggle && mnav) {
    toggle.addEventListener('click', function () {
      var open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!open));
      mnav.hidden = open;
    });
    mnav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { mnav.hidden = true; toggle.setAttribute('aria-expanded', 'false'); }
    });
  }

  // Accessibility settings, stored only in this browser (localStorage key "bk-a11y").
  var KEY = 'bk-a11y', FLAGS = ['focus', 'contrast', 'gray', 'read', 'links', 'motion'];
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; } }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  var state = load();
  function apply() {
    if (state.fs && state.fs !== 'md') html.setAttribute('data-fs', state.fs); else html.removeAttribute('data-fs');
    FLAGS.forEach(function (k) { html.classList.toggle('a11y-' + k, !!state[k]); });
    document.querySelectorAll('.a11y-size').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.fs === (state.fs || 'md'))); });
    document.querySelectorAll('.a11y-switch').forEach(function (b) { b.setAttribute('aria-checked', String(!!state[b.dataset.a11y])); });
  }
  var btn = document.querySelector('.a11y-btn'), panel = document.getElementById('a11y-panel');
  if (btn && panel) {
    function setOpen(open) { panel.hidden = !open; btn.setAttribute('aria-expanded', String(open)); }
    btn.addEventListener('click', function (e) { e.stopPropagation(); setOpen(panel.hidden); });
    document.addEventListener('click', function (e) { if (!panel.hidden && !panel.contains(e.target)) setOpen(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) { setOpen(false); btn.focus(); } });
    panel.addEventListener('click', function (e) {
      var t = e.target.closest('button'); if (!t) return;
      if (t.dataset.fs) state.fs = t.dataset.fs;
      else if (t.dataset.a11y) state[t.dataset.a11y] = !state[t.dataset.a11y];
      else if (t.classList.contains('a11y-reset')) state = {};
      save(state); apply();
    });
    apply();
  }

  // The address never appears in the HTML source; it is assembled only in the browser.
  document.querySelectorAll('.js-mail').forEach(function (a) {
    var addr = a.dataset.u + '@' + a.dataset.d;
    a.href = 'mailto:' + addr;
    a.textContent = addr;
  });

  var form = document.querySelector('.contact-form');
  if (!form) return;
  var status = form.querySelector('.form-status');
  function show(msg) { status.textContent = msg; status.hidden = false; }
  if (/[?&]sent=1/.test(location.search)) show(form.dataset.ok);
  form.addEventListener('submit', function (e) {
    if (form.querySelector('[name="_honey"]').value) { e.preventDefault(); return; }
    if (form.action.indexOf('FORMSUBMIT_ALIAS') !== -1) { e.preventDefault(); show(form.dataset.demo); }
  });
})();
