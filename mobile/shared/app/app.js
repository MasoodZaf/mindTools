/* App-only behaviour: tabs, back, favourites, share sheet, haptics. Runs after the website's JS. */
(function(){
  const P = (window.Capacitor && window.Capacitor.Plugins) || {};
  const $ = id => document.getElementById(id), body = document.body, isCalc = body.dataset.app === 'calchive';
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const icon = n => `<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`;
  const quiet = p => { if(p && p.catch) p.catch(() => {}); };
  const tap = () => { if(P.Haptics) quiet(P.Haptics.impact({style:'LIGHT'})); };
  const read = (k, d) => { try { const v = JSON.parse(localStorage.getItem(k)); return v === null ? d : v; } catch(e){ return d; } };
  const theme = () => document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
  const syncBars = () => { if(P.SystemBars) quiet(P.SystemBars.setStyle({style: theme() === 'light' ? 'LIGHT' : 'DARK'})); };
  syncBars();

  document.addEventListener('click', e => { if(e.target.closest('button, a, .cw-cell, .wordle-cell')) tap(); }, true);

  /* Back: header arrow, Android button. A screen opened directly falls back to the main screen. */
  const back = () => {
    const open = document.querySelector('dialog[open]');
    if(open){ open.close(); return; }
    if(body.classList.contains('home')){
      const first = document.querySelector('.tabs button');
      if(first.getAttribute('aria-selected') !== 'true') first.click(); else if(P.App) quiet(P.App.exitApp());
      return;
    }
    if(history.length > 1) history.back(); else location.replace('/index.html');
  };
  if($('back')) $('back').onclick = back;
  if(P.App) P.App.addListener('backButton', back);

  /* Share through the phone's share sheet; fall back to copying. */
  const share = text => {
    if(P.Share) quiet(P.Share.share({text}));
    else if(navigator.clipboard) quiet(navigator.clipboard.writeText(text));
  };
  const viaShareSheet = name => {
    const original = window[name];
    if(typeof original !== 'function' || !P.Share) return;
    window[name] = function(){
      const clip = navigator.clipboard, write = clip.writeText;
      clip.writeText = t => { share(t); return new Promise(() => {}); };
      try { return original.apply(this, arguments); } finally { clip.writeText = write; }
    };
  };
  ['wlShare', 'showWKShare'].forEach(viaShareSheet);

  /* Info sheet */
  const sheet = $('sheet');
  if($('info')) $('info').onclick = () => sheet.showModal();
  if(sheet) sheet.addEventListener('click', e => { if(e.target === sheet || e.target.closest('.sheet-x, .side-card button')) sheet.close(); });

  /* Favourites */
  const favKey = isCalc ? 'ch-pins' : 'wk-pins', favs = () => read(favKey, []);
  const star = $('fav');
  if(star){
    const id = body.dataset.calcId, draw = () => { const on = favs().includes(id); star.classList.toggle('on', on); star.setAttribute('aria-pressed', on); };
    draw();
    star.onclick = () => { const f = favs(); localStorage.setItem(favKey, JSON.stringify(f.includes(id) ? f.filter(x => x !== id) : [...f, id])); draw(); };
  }

  /* Calculators: number pad, live answer, grouped amounts */
  const calcId = body.dataset.calcId;
  if(calcId){
    const w = $('calc-widget'), live = !w.classList.contains('manual');
    const groups = () => w.querySelectorAll('.field-group').forEach(g => {
      const sym = g.querySelector('.cur-sym'), inp = g.querySelector('input[type=number]'), label = g.querySelector('.field-label');
      if(!sym || !inp) return;
      let hint = label.querySelector('.grp');
      if(!hint){ hint = document.createElement('span'); hint.className = 'grp'; label.appendChild(hint); }
      hint.textContent = +inp.value >= 10000 ? fmtMoney(+inp.value) : '';
    });
    const pads = () => w.querySelectorAll('input[type=number]').forEach(i => i.inputMode = 'decimal');
    let timer;
    const update = () => { pads(); groups(); if(!live) return; clearTimeout(timer); timer = setTimeout(() => {
      const t = window.toast; window.toast = () => {};       /* half-typed numbers shouldn't pop messages */
      try { CALC_RUNNERS[calcId](); } finally { window.toast = t; }
    }, 120); };
    w.addEventListener('input', update); w.addEventListener('change', update); w.addEventListener('click', e => { if(e.target.closest('.fields button')) update(); });
    w.addEventListener('focusin', e => { if(e.target.matches('input[type=number], input[type=text]')) e.target.select(); });
    pads(); groups();
    if($('share')) $('share').onclick = () => {
      const main = w.querySelector('.rp-main'), sub = w.querySelector('.rp-sub');
      share(`${document.querySelector('.bar h1').textContent}: ${main ? main.textContent.trim() : ''}${sub ? ' (' + sub.textContent.trim() + ')' : ''}\n${buildShareURL()}`);
    };
  }

  /* Letter tiles drawn over the solver inputs */
  document.querySelectorAll('.rack input').forEach(inp => {
    const box = inp.parentNode.querySelector('div');
    const draw = () => box.innerHTML = [...inp.value.toUpperCase()].map(c => `<i>${esc(c)}</i>`).join('') || '<span>Type your letters</span>';
    inp.addEventListener('input', draw); draw();
  });
  document.querySelectorAll('.wk-input, .wordle-letter-input').forEach(i => { i.autocomplete = 'off'; i.spellcheck = false; i.setAttribute('autocorrect', 'off'); if(i.id !== 'rhyme-input') i.autocapitalize = 'characters'; });

  if(!body.classList.contains('home')) return;

  /* ── Main screen ── */
  const rows = list => list.map(t => `<a class="row" href="${t.href}"><span class="bx">${icon(t.icon)}</span><span>${esc(t.name)}${t.region ? `<span class="tag">${t.region}</span>` : ''}<small>${esc(t.sub)}</small></span>${icon('chevron-right')}</a>`).join('');
  const tabs = [...document.querySelectorAll('.tabs button')];
  const show = name => {
    if(!$('p-' + name)) name = tabs[0].dataset.tab;
    tabs.forEach(b => b.setAttribute('aria-selected', b.dataset.tab === name));
    document.querySelectorAll('.panel').forEach(p => p.hidden = p.id !== 'p-' + name);
    history.replaceState(null, '', '#' + name); scrollTo(0, 0);
  };
  tabs.forEach(b => b.onclick = () => show(b.dataset.tab));
  show(location.hash.slice(1));
  document.querySelectorAll('[data-go]').forEach(b => b.onclick = () => { show(b.dataset.go); if($('q')) $('q').focus(); });

  const themeSel = $('set-theme');
  themeSel.value = theme();
  themeSel.onchange = () => { if(themeSel.value !== theme()) (isCalc ? toggleTheme : toggleWKTheme)(); syncBars(); };

  const render = () => {
    if(isCalc){
      const by = id => APP_TOOLS.find(t => t.id === id), f = favs().map(by).filter(Boolean);
      $('favs').hidden = !f.length; $('fav-list').innerHTML = rows(f.slice(0, 4));
      const recent = read('ch-hist', []).map(h => by(h.id)).filter(t => t && !f.includes(t)).slice(0, 4);
      $('recent').hidden = !recent.length; $('recent-list').innerHTML = rows(recent);
      $('saved-list').innerHTML = f.length ? `<div class="list">${rows(f)}</div>` : `<div class="empty">${icon('star')}<b>Keep your favourites here</b>Open a calculator and tap the star.</div>`;
    } else {
      const g = (read('wk-daily-wl-' + todayKey(), null) || {}).guesses || [], last = g[g.length - 1] || '';
      $('dw-title').textContent = g.length ? `${g.length} of 6 tries used` : 'Six tries. One word.';
      $('dw-cells').innerHTML = [0,1,2,3,4].map(i => `<i>${esc(last[i] || '')}</i>`).join('');
      const w = WOTD_LIST[Math.floor(Date.now() / 864e5) % WOTD_LIST.length];
      $('wd').textContent = w.w[0] + w.w.slice(1).toLowerCase(); $('wd-def').textContent = `${w.pos}. ${w.def}`;
    }
  };
  render(); addEventListener('pageshow', render);

  if(isCalc){
    const cur = $('set-cur');
    const names = new Intl.DisplayNames(['en'], {type: 'currency'});
    cur.innerHTML = Object.keys(CURRENCIES).sort().map(c => `<option value="${c}">${c} · ${esc(names.of(c))}</option>`).join(''); cur.value = activeCur;
    const now = () => $('cur-now').textContent = cur.value; now();
    cur.onchange = () => { setGlobalCurrency(cur.value); now(); };
    const all = $('all-list').innerHTML;
    $('q').oninput = () => {
      const q = $('q').value.trim().toLowerCase();
      if(!q){ $('all-list').innerHTML = all; return; }
      const hit = APP_TOOLS.filter(t => (t.name + ' ' + t.sub + ' ' + t.tags).toLowerCase().includes(q));
      $('all-list').innerHTML = hit.length ? `<div class="list" style="margin-top:16px">${rows(hit)}</div>` : `<div class="empty"><b>No match for "${esc($('q').value)}"</b>Try a shorter word, like "loan".</div>`;
    };
  } else $('quick').onsubmit = e => { e.preventDefault(); const v = $('quick-in').value.trim(); if(v) location.href = '/unscramble-tool.html?q=' + encodeURIComponent(v); else $('quick-in').focus(); };
})();
