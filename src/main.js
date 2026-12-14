/* Автошкола «Двигун» — site scripts (no dependencies) */
(function () {
  'use strict';
  var d = document, w = window, html = d.documentElement;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var reduce = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Лід-форми надсилаються в ту саму форму Contact Form 7, що й на поточному сайті */
  var CF7 = {
    url: 'https://dvyhun.pp.ua/wp-json/contact-form-7/v1/contact-forms/1510/feedback',
    id: '1510', unit: 'wpcf7-f1510-o2', version: '6.2.5'
  };
  var PHONE = '+38 097 034 91 91', TG = 'https://t.me/+h336DHDEfNw3YWJi';
  var isLocal = /^(localhost|127\.|0\.0\.0\.0|\[::1\])/.test(location.hostname) || location.protocol === 'file:';

  /* ---------- UTM capture ---------- */
  try {
    var q = new URLSearchParams(location.search), utm = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid'].forEach(function (k) { if (q.get(k)) utm[k] = q.get(k); });
    if (Object.keys(utm).length) sessionStorage.setItem('dv_utm', JSON.stringify(utm));
  } catch (e) {}

  /* ---------- header ---------- */
  var hdr = $('[data-hdr]');
  var mbar = $('[data-mbar]');
  var cta = $('#zapys');
  var ctaVisible = false;
  function onScroll() {
    var y = w.scrollY || 0;
    if (hdr) hdr.classList.toggle('is-scrolled', y > 8);
    if (mbar) mbar.classList.toggle('is-on', y > 520 && !ctaVisible);
  }
  w.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (cta && 'IntersectionObserver' in w) {
    new IntersectionObserver(function (en) { ctaVisible = en[0].isIntersecting; onScroll(); }, { threshold: 0.15 }).observe(cta);
  }

  /* ---------- dropdown (click / keyboard) ---------- */
  $$('.nav__item--dd').forEach(function (li) {
    var btn = $('button', li);
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = !li.classList.contains('is-open');
      $$('.nav__item--dd.is-open').forEach(function (o) { o.classList.remove('is-open'); $('button', o).setAttribute('aria-expanded', 'false'); });
      li.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', String(open));
    });
  });
  d.addEventListener('click', function () {
    $$('.nav__item--dd.is-open').forEach(function (o) { o.classList.remove('is-open'); $('button', o).setAttribute('aria-expanded', 'false'); });
  });

  /* ---------- mobile drawer ---------- */
  var burger = $('.burger'), drawer = $('#drawer');
  function setDrawer(open) {
    if (!drawer) return;
    drawer.hidden = !open;
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Закрити меню' : 'Відкрити меню');
    d.body.classList.toggle('is-locked', open);
    if (open) { var f = $('a, button', drawer); if (f) f.focus({ preventScroll: true }); }
  }
  if (burger) burger.addEventListener('click', function () { setDrawer(drawer.hidden); });
  if (drawer) {
    drawer.addEventListener('click', function (e) { if (e.target === drawer || e.target.closest('a')) setDrawer(false); });
  }
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && drawer && !drawer.hidden) { setDrawer(false); burger.focus(); } });
  w.addEventListener('resize', function () { if (w.innerWidth > 1120 && drawer && !drawer.hidden) setDrawer(false); });

  /* ---------- modal ---------- */
  var modal = $('#lead-modal');
  var modalSub = modal && $('[data-modal-sub]', modal);
  var defaultSub = modalSub ? modalSub.textContent : '';
  var lastFocus = null;
  function openModal(course) {
    if (!modal) return;
    setDrawer(false);
    var form = $('[data-lead-form]', modal), ok = $('.form-ok', modal);
    if (form && ok && form.hidden) { form.hidden = false; ok.hidden = true; form.reset(); }
    var sel = $('[data-course-select]', modal);
    if (sel) {
      sel.selectedIndex = 0;
      if (course) $$('option', sel).forEach(function (o, i) { if (o.textContent.trim() === course.trim()) sel.selectedIndex = i; });
    }
    if (modalSub) modalSub.textContent = course ? ('Курс: ' + course + '. Залиште номер — передзвонимо, підкажемо дати старту та графік.') : defaultSub;
    lastFocus = d.activeElement;
    if (typeof modal.showModal === 'function') modal.showModal(); else modal.setAttribute('open', '');
    d.body.classList.add('is-locked');
    setTimeout(function () { var inp = $('input[name="your-phone"]', modal); if (inp && w.innerWidth > 700) inp.focus(); }, 60);
    track('open_lead_form', { course: course || '' });
  }
  function closeModal() {
    if (!modal) return;
    if (typeof modal.close === 'function') modal.close(); else modal.removeAttribute('open');
  }
  if (modal) {
    modal.addEventListener('close', function () { d.body.classList.remove('is-locked'); if (lastFocus) lastFocus.focus({ preventScroll: true }); });
    modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
    $$('[data-close-modal]', modal).forEach(function (b) { b.addEventListener('click', closeModal); });
  }
  d.addEventListener('click', function (e) {
    var t = e.target.closest('[data-open-form]');
    if (!t) return;
    e.preventDefault();
    var course = t.getAttribute('data-course');
    if (t.hasAttribute('data-calc-cta')) course = t.getAttribute('data-course') || null;
    openModal(course);
  });

  /* ---------- phone mask ---------- */
  function digits(v) {
    v = v || '';
    var x = v.replace(/\D/g, '');
    if (/^\s*\+\s*38/.test(v)) { x = x.slice(2); if (x.length > 10 && x.indexOf('038') === 0) x = x.slice(3); }
    else if (x.indexOf('380') === 0 && x.length >= 12) x = x.slice(2);
    else if (x.indexOf('80') === 0 && x.length === 11) x = x.slice(1);
    while (x.indexOf('00') === 0) x = x.slice(1);
    if (x && x[0] !== '0') x = '0' + x;
    return x.slice(0, 10);
  }
  function fmtPhone(x) {
    if (!x) return '';
    var o = '+38 (' + x.slice(0, 3);
    if (x.length > 3) o += ') ';
    if (x.length > 3) o += x.slice(3, 6);
    if (x.length > 6) o += '-' + x.slice(6, 8);
    if (x.length > 8) o += '-' + x.slice(8, 10);
    return o;
  }
  $$('input[name="your-phone"]').forEach(function (inp) {
    inp.addEventListener('focus', function () { if (!inp.value) inp.value = '+38 (0'; });
    inp.addEventListener('blur', function () { if (digits(inp.value).length <= 1) inp.value = ''; });
    inp.addEventListener('input', function () {
      var x = digits(inp.value);
      inp.value = fmtPhone(x);
      var f = inp.closest('.field');
      if (f.classList.contains('is-error') && x.length === 10) { f.classList.remove('is-error'); $('.field__err', f).textContent = ''; }
    });
  });

  /* ---------- lead forms ---------- */
  function utmString() {
    try { var u = JSON.parse(sessionStorage.getItem('dv_utm') || '{}'); return Object.keys(u).map(function (k) { return k + '=' + u[k]; }).join('; '); } catch (e) { return ''; }
  }
  $$('[data-lead-form]').forEach(function (form) {
    var ok = form.nextElementSibling && form.nextElementSibling.classList.contains('form-ok') ? form.nextElementSibling : null;
    var status = $('.form__status', form);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      status.textContent = ''; status.className = 'form__status';
      var phone = $('input[name="your-phone"]', form), pf = phone.closest('.field');
      var x = digits(phone.value);
      if (x.length !== 10) {
        pf.classList.add('is-error');
        $('.field__err', pf).textContent = x.length ? 'Номер неповний — перевірте, будь ласка, 10 цифр.' : 'Вкажіть номер телефону, щоб ми могли передзвонити.';
        phone.focus();
        return;
      }
      var name = ($('input[name="your-name"]', form).value || '').trim();
      var course = ($('select[name="course"]', form) || {}).value || '';
      var gearEl = $('input[name="gear"]:checked', form);
      var gear = gearEl ? gearEl.value : '';
      var fd = new FormData();
      fd.append('_wpcf7', CF7.id);
      fd.append('_wpcf7_version', CF7.version);
      fd.append('_wpcf7_locale', 'uk');
      fd.append('_wpcf7_unit_tag', CF7.unit);
      fd.append('_wpcf7_container_post', '0');
      fd.append('_wpcf7_posted_data_hash', '');
      fd.append('your-name', name || 'Без імені');
      fd.append('your-phone', '+38' + x);
      fd.append('utm_data', utmString());
      fd.append('page_url', location.href);
      fd.append('page_name', d.title + ' | Курс: ' + course + ' | КПП: ' + gear);
      var btn = $('button[type="submit"]', form);
      btn.classList.add('is-loading'); btn.disabled = true;
      var ctrl = 'AbortController' in w ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 15000);
      fetch(CF7.url, { method: 'POST', body: fd, signal: ctrl ? ctrl.signal : undefined, credentials: 'omit' })
        .then(function (r) { return r.json(); })
        .then(function (res) {
          if (res && res.status === 'mail_sent') {
            form.hidden = true;
            if (ok) { ok.hidden = false; }
            track('generate_lead', { course: course, gear: gear });
          } else if (res && res.status === 'validation_failed' && res.invalid_fields && res.invalid_fields.length) {
            fail(res.invalid_fields[0].message);
          } else { fail(); }
        })
        .catch(function () { fail(); })
        .then(function () { clearTimeout(timer); btn.classList.remove('is-loading'); btn.disabled = false; });
      function fail(msg) {
        status.className = 'form__status is-err';
        status.innerHTML = (msg ? msg + ' ' : 'Не вдалося надіслати заявку. ') +
          'Зателефонуйте нам: <a href="tel:+380970349191">' + PHONE + '</a> або напишіть у <a href="' + TG + '" target="_blank" rel="noopener">Telegram</a>.';
      }
    });
  });

  /* ---------- calculator ---------- */
  var calc = $('[data-calc]');
  if (calc) {
    var total = $('[data-calc-total]'), brk = $('[data-calc-break]'), parts = $('[data-calc-parts]'), cbtn = $('[data-calc-cta]');
    var n = function (v) { return Math.round(v).toLocaleString('uk-UA').replace(/ |,/g, ' '); };
    var update = function () {
      var p = $('input[name="calc-plan"]:checked', calc);
      var base = +p.value, min = base, max = base;
      var rows = '<li><span>' + p.getAttribute('data-label') + '</span><b>' + n(base) + ' грн</b></li>';
      $$('.calc__fee input', calc).forEach(function (c) {
        if (!c.checked) return;
        var a = +c.getAttribute('data-min'), b = +c.getAttribute('data-max');
        min += a; max += b;
        rows += '<li><span>' + c.getAttribute('data-label') + '</span><b>' + (a === b ? n(a) : n(a) + '–' + n(b)) + ' грн</b></li>';
      });
      total.textContent = (min === max ? n(min) : n(min) + ' – ' + n(max)) + ' грн';
      brk.innerHTML = rows;
      parts.textContent = 'Навчання частинами: 3 платежі по ≈ ' + n(base / 3) + ' грн без переплат';
      var lab = p.getAttribute('data-label');
      cbtn.setAttribute('data-course', lab === 'Повна підготовка' ? 'Повна підготовка (теорія + практика)' : lab);
    };
    calc.addEventListener('change', update);
    update();
  }

  /* ---------- autopark ---------- */
  var park = $('[data-park]');
  if (park) {
    $$('[data-gear-filter]').forEach(function (b) {
      b.addEventListener('click', function () {
        var g = b.getAttribute('data-gear-filter');
        $$('[data-gear-filter]').forEach(function (x) { x.classList.toggle('is-on', x === b); x.setAttribute('aria-pressed', String(x === b)); });
        $$('.car', park).forEach(function (c) { c.classList.toggle('is-hidden', g !== 'all' && c.getAttribute('data-gear') !== g); });
        park.scrollTo({ left: 0, behavior: reduce ? 'auto' : 'smooth' });
      });
    });
    $$('[data-scroll]').forEach(function (b) {
      b.addEventListener('click', function () {
        var card = $('.car:not(.is-hidden)', park);
        var step = card ? card.getBoundingClientRect().width + 18 : 340;
        park.scrollBy({ left: step * +b.getAttribute('data-scroll'), behavior: reduce ? 'auto' : 'smooth' });
      });
    });
  }

  /* ---------- copy to clipboard ---------- */
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-copy');
      var done = function () { b.classList.add('is-done'); b.setAttribute('aria-label', 'Скопійовано'); setTimeout(function () { b.classList.remove('is-done'); }, 1600); };
      if (navigator.clipboard && w.isSecureContext) navigator.clipboard.writeText(v).then(done, function () {});
      else { var t = d.createElement('textarea'); t.value = v; d.body.appendChild(t); t.select(); try { d.execCommand('copy'); done(); } catch (e) {} t.remove(); }
    });
  });

  /* ---------- lazy maps ---------- */
  $$('[data-map]').forEach(function (m) {
    var b = $('button', m);
    b.addEventListener('click', function () {
      var f = d.createElement('iframe');
      f.src = 'https://maps.google.com/maps?q=' + encodeURIComponent(m.getAttribute('data-map')) + '&z=16&output=embed&hl=uk';
      f.title = 'Карта: ' + m.getAttribute('data-map');
      f.loading = 'lazy';
      f.referrerPolicy = 'no-referrer-when-downgrade';
      m.appendChild(f); b.remove();
    });
  });

  /* ---------- reveal on scroll ---------- */
  var rv = $$('.reveal');
  if ('IntersectionObserver' in w && !reduce) {
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target, sib = el.parentElement ? $$(':scope > .reveal', el.parentElement) : [];
        var i = Math.max(0, sib.indexOf(el));
        el.style.transitionDelay = Math.min(i, 5) * 70 + 'ms';
        el.classList.add('is-in');
        io.unobserve(el);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
  } else { rv.forEach(function (el) { el.classList.add('is-in'); }); }

  /* ---------- analytics (як на поточному сайті), завантажуються після взаємодії ---------- */
  w.dataLayer = w.dataLayer || [];
  function track(ev, params) {
    try {
      w.dataLayer.push(Object.assign({ event: ev }, params || {}));
      if (ev === 'generate_lead' && w.fbq) w.fbq('track', 'Lead');
    } catch (e) {}
  }
  var analyticsLoaded = false;
  function loadAnalytics() {
    if (analyticsLoaded || isLocal) return;
    analyticsLoaded = true;
    w.dataLayer.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    var s = d.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-KTSMF9JL'; d.head.appendChild(s);
    !function (f, b, e, v, n, t, s2) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s2 = b.getElementsByTagName(e)[0]; s2.parentNode.insertBefore(t, s2); }(w, d, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    w.fbq('init', '695011168679320'); w.fbq('track', 'PageView');
  }
  ['pointerdown', 'keydown', 'scroll', 'touchstart'].forEach(function (ev) { w.addEventListener(ev, loadAnalytics, { once: true, passive: true }); });
  setTimeout(loadAnalytics, 4000);

  /* ---------- tel/telegram click tracking ---------- */
  d.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="tel:"], a[href*="t.me/"]');
    if (a) track(a.href.indexOf('tel:') === 0 ? 'click_phone' : 'click_telegram');
  });
})();
