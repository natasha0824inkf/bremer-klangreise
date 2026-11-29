// Mobile menu, bot-safe email links, contact form status.
(function () {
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
