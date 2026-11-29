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
  var darkMQ = window.matchMedia('(prefers-color-scheme: dark)');
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; } }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  var state = load();
  function isDarkActive() { return state.dark === true || (state.dark === undefined && darkMQ.matches); }
  function apply() {
    if (state.fs && state.fs !== 'md') html.setAttribute('data-fs', state.fs); else html.removeAttribute('data-fs');
    FLAGS.forEach(function (k) { html.classList.toggle('a11y-' + k, !!state[k]); });
    var dark = isDarkActive();
    html.classList.toggle('a11y-dark', dark);
    document.querySelectorAll('.a11y-size').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.fs === (state.fs || 'md'))); });
    document.querySelectorAll('.a11y-switch').forEach(function (b) {
      var val = b.dataset.a11y === 'dark' ? dark : !!state[b.dataset.a11y];
      b.setAttribute('aria-checked', String(val));
    });
  }
  darkMQ.addEventListener('change', function () { if (state.dark === undefined) apply(); });
  var btn = document.querySelector('.a11y-btn'), panel = document.getElementById('a11y-panel');
  if (btn && panel) {
    function setOpen(open) { panel.hidden = !open; btn.setAttribute('aria-expanded', String(open)); }
    btn.addEventListener('click', function (e) { e.stopPropagation(); setOpen(panel.hidden); });
    document.addEventListener('click', function (e) { if (!panel.hidden && !panel.contains(e.target)) setOpen(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) { setOpen(false); btn.focus(); } });
    panel.addEventListener('click', function (e) {
      var t = e.target.closest('button'); if (!t) return;
      if (t.dataset.fs) state.fs = t.dataset.fs;
      else if (t.dataset.a11y === 'dark') state.dark = !isDarkActive();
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

  // Google Maps 2-click consent
  var mapWrap = document.getElementById('map-wrap');
  var mapBtn = document.getElementById('map-load-btn');
  var MAP_KEY = 'bk-map-consent';
  var MAP_SRC = 'https://maps.google.com/maps?q=Schwachhauser+Heerstra%C3%9Fe+57,28211+Bremen&hl=de&output=embed';
  function loadMap() {
    if (!mapWrap) return;
    var frame = document.createElement('iframe');
    frame.src = MAP_SRC;
    frame.width = '100%'; frame.height = '280'; frame.style.border = '0';
    frame.setAttribute('allowfullscreen', ''); frame.setAttribute('loading', 'lazy');
    frame.setAttribute('referrerpolicy', 'no-referrer-when-downgrade');
    frame.setAttribute('title', 'Lage auf Google Maps');
    mapWrap.innerHTML = '';
    mapWrap.appendChild(frame);
  }
  if (mapWrap) {
    try { if (localStorage.getItem(MAP_KEY) === '1') { loadMap(); } } catch (e) {}
    if (mapBtn) {
      mapBtn.addEventListener('click', function () {
        try { localStorage.setItem(MAP_KEY, '1'); } catch (e) {}
        loadMap();
      });
    }
  }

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
