(function () {
  'use strict';

  /* ---------- theme toggle ---------- */
  var root = document.documentElement;
  var themeBtn = document.getElementById('themeToggle');
  function paintThemeBtn() {
    var ic = (window.DZ && window.DZ.icons) || {};
    if (themeBtn) themeBtn.innerHTML = root.getAttribute('data-bs-theme') === 'dark' ? (ic.sun || '') : (ic.moon || '');
  }
  paintThemeBtn();
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = root.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-bs-theme', next);
      try { localStorage.setItem('theme', next); } catch (e) {}
      paintThemeBtn();
    });
  }

  function csrf() {
    var el = document.querySelector('input[name=csrfmiddlewaretoken]');
    return el ? el.value : '';
  }

  /* ---------- report modal: remember the page ---------- */
  var reportUrl = document.getElementById('reportPageUrl');
  if (reportUrl) reportUrl.value = location.pathname + location.search;

  /* ---------- search suggestions ---------- */
  var input = document.getElementById('searchInput');
  var list = document.getElementById('suggestList');
  if (input && list && window.DZ) {
    var timer = null;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      var q = input.value.trim();
      if (q.length < 2) { list.classList.add('d-none'); return; }
      timer = setTimeout(function () {
        fetch(window.DZ.suggestUrl + '?q=' + encodeURIComponent(q))
          .then(function (r) { return r.json(); })
          .then(function (data) {
            list.innerHTML = '';
            data.results.forEach(function (it) {
              var a = document.createElement('a');
              a.className = 'list-group-item list-group-item-action';
              a.href = it.url;
              var ics = window.DZ.icons || {};
              a.innerHTML = (it.type === 'document' ? ics.document : ics.procedure) || '';
              a.appendChild(document.createTextNode(' ' + it.label));
              list.appendChild(a);
            });
            list.classList.toggle('d-none', !data.results.length);
          })
          .catch(function () { list.classList.add('d-none'); });
      }, 200);
    });
    document.addEventListener('click', function (e) {
      if (!list.contains(e.target) && e.target !== input) list.classList.add('d-none');
    });
  }

  /* ---------- wizard: show only the questions of the chosen case ---------- */
  var wizard = document.getElementById('wizardForm');
  if (wizard) {
    var qs = wizard.querySelectorAll('.wizard-q');
    var apply = function () {
      var chosen = wizard.querySelector('input[name=variant]:checked');
      var id = chosen ? chosen.value : null;
      qs.forEach(function (q) {
        var allowed = q.getAttribute('data-variants');
        var show = allowed === 'all' || (id && allowed.split(',').indexOf(id) !== -1);
        q.style.display = show ? '' : 'none';
        q.querySelectorAll('input').forEach(function (i) {
          i.disabled = !show;
          i.required = show;
        });
      });
    };
    wizard.querySelectorAll('input[name=variant]').forEach(function (r) { r.addEventListener('change', apply); });
    apply();
  }

  /* ---------- dossier checklist: toggle without reloading ---------- */
  document.querySelectorAll('form.item-toggle, form.item-meta').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      fetch(form.action, {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': csrf() },
        body: new FormData(form)
      }).then(function (r) { return r.json(); }).then(function (d) {
        var li = form.closest('.doc-item');
        if (form.classList.contains('item-toggle') && li) {
          var ready = d.status === 'ready';
          li.classList.toggle('is-ready', ready);
          var btn = form.querySelector('button');
          btn.className = 'btn btn-check-lg ' + (ready ? 'btn-success' : 'btn-outline-secondary');
          btn.innerHTML = ready ? ((window.DZ.icons || {}).check || '') : '&nbsp;';
        }
        var bar = document.querySelector('[data-progress-bar]');
        if (bar) {
          bar.style.width = d.progress + '%';
          bar.textContent = d.progress + '%';
          bar.className = 'progress-bar ' + (d.progress < 40 ? 'bg-danger' : d.progress < 80 ? 'bg-warning' : 'bg-success');
        }
        var set = function (id, v) { var el = document.getElementById(id); if (el) el.textContent = v; };
        set('readyCount', d.ready); set('totalCount', d.total); set('essentialLeft', d.essential_left);
        if (form.classList.contains('item-meta')) {
          var btn2 = form.querySelector('button[type=submit]');
          if (btn2) { var old = btn2.innerHTML; btn2.innerHTML = (window.DZ.icons || {}).check || ''; setTimeout(function () { btn2.innerHTML = old; }, 900); }
        }
      }).catch(function () { form.submit(); });
    });
  });

  /* ---------- confirm dialogs ---------- */
  document.querySelectorAll('form[data-confirm]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (!window.confirm(f.getAttribute('data-confirm'))) e.preventDefault();
    });
  });

  /* ---------- assistant chat ---------- */
  var chatForm = document.getElementById('chatForm');
  if (chatForm) {
    var log = document.getElementById('chatLog');
    var chatInput = document.getElementById('chatInput');
    var send = document.getElementById('chatSend');
    var add = function (cls, text) {
      var d = document.createElement('div');
      d.className = 'chat-msg ' + cls;
      d.textContent = text;
      log.appendChild(d);
      log.scrollTop = log.scrollHeight;
      return d;
    };
    chatForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = chatInput.value.trim();
      if (!q) return;
      add('user', q);
      chatInput.value = '';
      send.disabled = true;
      var wait = add('bot', (window.DZ.i18n || {}).thinking || '...');
      fetch(chatForm.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() },
        body: JSON.stringify({ question: q })
      }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (!res.ok) { wait.textContent = res.j.error || (window.DZ.i18n || {}).error; return; }
          wait.textContent = res.j.answer;
          (res.j.sources || []).forEach(function (s) {
            var a = document.createElement('a');
            a.className = 'src'; a.href = s.url;
            a.innerHTML = (window.DZ.icons || {}).link || '';
            a.appendChild(document.createTextNode(' ' + s.title));
            if (/^https?:/.test(s.url)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
            wait.appendChild(a);
          });
        })
        .catch(function () { wait.textContent = (window.DZ.i18n || {}).error || 'Error'; })
        .finally(function () { send.disabled = false; chatInput.focus(); log.scrollTop = log.scrollHeight; });
    });
  }

  /* ---------- PWA ---------- */
  if ('serviceWorker' in navigator && window.DZ && window.DZ.swUrl) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register(window.DZ.swUrl, { scope: '/' }).catch(function () {});
    });
  }
})();
