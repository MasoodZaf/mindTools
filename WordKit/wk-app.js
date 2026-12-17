/* ═══════════════════════════════════════════
   WORDKIT APPLICATION LOGIC (v2 — SEO/AEO MPA)
═══════════════════════════════════════════ */
/* ── WORD LIST (lazy-loaded) ──
   Only pages whose <body> has data-dict-src load the ~1.2 MB wk-dict.js, and they
   fetch it in the background so the page renders first. Solver entry points call
   wkDeferUntilDict(), which queues the call until the list is decoded.

   wk-dict.js is front-coded: each '|'-separated entry is
   <shared-prefix length char (0-9, A-Z = 10-35)><suffix><markers>. Markers: '*' = British
   -ise/-isation variant, '~' = other British spelling, '!' = not tournament-valid
   (see scripts/build_wk_lexicon.py). */
let DICT = [];
let DICT_SET = new Set();
let TOURNAMENT_WORDS = [];   // ENABLE + 107 official two-letter words: Scrabble & Spelling Bee
let COMMON_5 = [];
let WORDLE_POOL = [];
const WK_UK_ONLY = new Set();
let wkDictReady = false;
let wkDictFailed = false;
const WK_DICT_FAIL_MSG = 'Could not load the word list. Check your connection and reload.';
const wkDictQueue = [];

function unpackLexicon(packed){
  const out = [];
  let prev = '';
  for(const e of packed.split('|')){
    const c = e.charCodeAt(0);
    const entry = prev.slice(0, c < 58 ? c - 48 : c - 55) + e.slice(1);
    prev = entry;
    let end = entry.length;
    while(end > 0){ const ch = entry[end - 1]; if(ch === '*' || ch === '~' || ch === '!') end--; else break; }
    const word = entry.slice(0, end), marks = entry.slice(end);
    if(marks.includes('*') || marks.includes('~')) WK_UK_ONLY.add(word);
    if(!marks.includes('!')) TOURNAMENT_WORDS.push(word);
    out.push(word);
  }
  return out;
}

function wkInitDict(){
  DICT = unpackLexicon(window.WK_LEX_PACKED || '');
  DICT_SET = new Set(DICT);
  COMMON_5 = (window.WK_COMMON_5 || '').split(' ').filter(Boolean);
  WORDLE_POOL = DICT.filter(w => w.length === 5);
  wkDictReady = true;
  clearTimeout(wkDeferUntilDict.toastTimer);
  document.body.removeAttribute('aria-busy');
  while(wkDictQueue.length) wkDictQueue.shift()();
}

function wkLoadDict(){
  const src = document.body.dataset.dictSrc;
  if(!src) return;
  if(window.WK_LEX_PACKED){ wkInitDict(); return; }
  document.body.setAttribute('aria-busy', 'true');
  const s = document.createElement('script');
  s.src = src;
  s.async = true;
  s.onload = wkInitDict;
  s.onerror = () => {
    wkDictFailed = true;
    clearTimeout(wkDeferUntilDict.toastTimer);
    document.body.removeAttribute('aria-busy');
    wkDictQueue.length = 0;
    wkToast(WK_DICT_FAIL_MSG);
  };
  document.head.appendChild(s);
}

/* Returns true (and queues fn) when the word list isn't ready yet. The latest call
   per function wins, so repeated clicks while loading run once. */
function wkDeferUntilDict(fn, args){
  if(wkDictReady) return false;
  if(wkDictFailed){ wkToast(WK_DICT_FAIL_MSG); return true; }
  for(let i = wkDictQueue.length - 1; i >= 0; i--) if(wkDictQueue[i].fn === fn) wkDictQueue.splice(i, 1);
  const job = () => fn.apply(null, args);
  job.fn = fn;
  wkDictQueue.push(job);
  // Only mention the wait if it is noticeable (fast connections never see this).
  clearTimeout(wkDeferUntilDict.toastTimer);
  wkDeferUntilDict.toastTimer = setTimeout(() => { if(!wkDictReady) wkToast('Loading word list…'); }, 400);
  return true;
}

const SCRABBLE_VALS = {a:1,e:1,i:1,o:1,u:1,l:1,n:1,s:1,t:1,r:1,d:2,g:2,b:3,c:3,m:3,p:3,f:4,h:4,v:4,w:4,y:4,k:5,j:8,x:8,q:10,z:10};

function scrabbleScore(w){
  let s = 0;
  for(let i=0; i<w.length; i++) s += (SCRABBLE_VALS[w[i].toLowerCase()] || 0);
  return s;
}

/* Blank-aware Scrabble play score: tiles matched by '?' score 0 pts; 7+ rack tiles used = +50 Bingo */
function scrabblePlayInfo(word, rack){
  if(!rack) return {pts: scrabbleScore(word), bingo: false, blanksUsed: 0};
  const avail = {};
  let blanks = 0;
  for(const ch of rack.toLowerCase()){
    if(ch === '?') blanks++;
    else if(ch >= 'a' && ch <= 'z') avail[ch] = (avail[ch] || 0) + 1;
  }
  let pts = 0, used = 0, blanksUsed = 0;
  for(const ch of word.toLowerCase()){
    used++;
    if(avail[ch] > 0){ avail[ch]--; pts += (SCRABBLE_VALS[ch] || 0); }
    else if(blanks > 0){ blanks--; blanksUsed++; }
  }
  const bingo = used >= 7 && rack.replace(/[^a-zA-Z?]/g,'').length >= 7;
  return {pts: pts + (bingo ? 50 : 0), basePts: pts, bingo, blanksUsed};
}

function canMakeWord(word, letters){
  const avail = {};
  let blanks = 0;
  for(const c of letters.toLowerCase()){
    if(c === '?') blanks++;
    else if(c >= 'a' && c <= 'z') avail[c] = (avail[c] || 0) + 1;
  }
  for(const c of word){
    if(avail[c] > 0) avail[c]--;
    else if(blanks > 0) blanks--;
    else return false;
  }
  return true;
}

/* ── TOAST & CLIPBOARD ── */
function wkToast(msg){
  let t = document.getElementById('wk-toast');
  if(!t){
    t = document.createElement('div');
    t.id = 'wk-toast';
    t.setAttribute('role', 'status');
    t.style.cssText = 'position:fixed;bottom:1.75rem;left:50%;transform:translateX(-50%);background:var(--accent);color:var(--accent-fg);font-family:var(--font-mono);font-size:12.5px;font-weight:700;padding:.55rem 1.25rem;border-radius:20px;z-index:999;transition:opacity .2s;pointer-events:none;box-shadow:0 6px 20px rgba(0,0,0,.22)';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.style.opacity = '1';
  clearTimeout(t._t);
  t._t = setTimeout(()=>{ t.style.opacity = '0'; }, 2000);
}

function copyWord(w){
  navigator.clipboard.writeText(w).then(()=>wkToast(`Copied "${w}"`)).catch(()=>{});
}

function showWKShare(word, found, tool){
  const url = new URL(window.location.href);
  if(word) url.searchParams.set('q', word);
  const text = `I found ${found} valid words from "${word.toUpperCase()}" with WordKit's ${tool}! ${url.toString()}`;
  navigator.clipboard.writeText(text).then(()=>wkToast('Share link copied to clipboard!')).catch(()=>{});
}

/* ── MOBILE NAV DRAWER & THEME ── */
function toggleMobileMenu(){
  const d = document.getElementById('mobile-drawer');
  if(d) d.classList.toggle('open');
}

function initWKTheme(){
  const s = localStorage.getItem('wk-theme');
  if(s === 'light') document.documentElement.setAttribute('data-theme', 'light');
  else document.documentElement.setAttribute('data-theme', 'dark');
  updateWKThemeBtn();
}

function toggleWKTheme(){
  const isLight = document.documentElement.getAttribute('data-theme') === 'light';
  const next = isLight ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('wk-theme', next);
  updateWKThemeBtn();
}

function updateWKThemeBtn(){
  const isLight = document.documentElement.getAttribute('data-theme') === 'light';
  const btn = document.getElementById('wk-theme-btn');
  if(btn) btn.textContent = isLight ? '◑ Dark' : '☀ Light';
}

/* ── STREAK, PINS & RECENT HISTORY ── */
const WK_TOOL_LABELS = {
  unscramble:'Unscrambler', anagram:'Anagram', rhyme:'Rhymes', wordle:'Wordle Helper',
  crossword:'Crossword', wordsearch:'Word Search', hangman:'Hangman',
  wordleplay:'Daily Word', spellingbee:'Spelling Bee', scrabble:'Scrabble',
  wordladder:'Word Ladder', random:'Random Words'
};

function initWKStreak(){
  try {
    const s = JSON.parse(localStorage.getItem('wk-streak') || '{"count":0,"last":""}');
    const today = new Date().toDateString();
    if(s.last === today){ showWKStreak(s.count); return; }
    const yesterday = new Date(Date.now() - 86400000).toDateString();
    const nc = s.last === yesterday ? s.count + 1 : 1;
    localStorage.setItem('wk-streak', JSON.stringify({count:nc, last:today}));
    showWKStreak(nc);
  } catch(e){}
}
function showWKStreak(n){
  const el = document.getElementById('wk-streak');
  if(el) el.textContent = n > 1 ? `🔥 ${n} day streak` : '';
}

function addWKHistory(id){
  if(!WK_TOOL_LABELS[id]) return;
  try {
    let h = JSON.parse(localStorage.getItem('wk-history') || '[]');
    h = h.filter(x => x.id !== id);
    h.unshift({id, label: WK_TOOL_LABELS[id]});
    localStorage.setItem('wk-history', JSON.stringify(h.slice(0, 4)));
    const f = JSON.parse(localStorage.getItem('wk-freq') || '{}');
    f[id] = (f[id] || 0) + 1;
    localStorage.setItem('wk-freq', JSON.stringify(f));
  } catch(e){}
}

function renderWKHistory(){
  const el = document.getElementById('wk-recent');
  if(!el) return;
  try {
    const h = JSON.parse(localStorage.getItem('wk-history') || '[]');
    if(!h.length){ el.innerHTML = ''; return; }
    el.innerHTML = '<span style="font-family:var(--font-mono);font-size:11px;color:var(--ink3)">Recent:</span>' +
      h.map(x => `<a class="wk-recent-btn" style="padding:2px 9px;font-size:11px" href="/${x.id}-tool">${x.label}</a>`).join('');
  } catch(e){}
}

function wkGetPins(){ try{ return JSON.parse(localStorage.getItem('wk-pins')||'[]'); }catch(e){ return []; } }
function wkTogglePin(id, e){
  if(e){ e.preventDefault(); e.stopPropagation(); }
  let pins = wkGetPins();
  pins = pins.includes(id) ? pins.filter(x=>x!==id) : [...pins, id].slice(0,6);
  localStorage.setItem('wk-pins', JSON.stringify(pins));
  wkRenderPers();
}
function wkUpdatePinStars(){
  const pins = wkGetPins();
  document.querySelectorAll('.wk-home-card-pin').forEach(btn => {
    const id = btn.dataset.pinId || btn.id.replace('wkhp-','');
    btn.classList.toggle('pinned', pins.includes(id));
  });
}
function wkRenderPers(){
  const pins = wkGetPins();
  let f = {}; try{ f = JSON.parse(localStorage.getItem('wk-freq')||'{}'); }catch(e){}
  const freq = Object.entries(f).sort((a,b)=>b[1]-a[1]).map(x=>x[0]).filter(id=>!pins.includes(id) && f[id]>1).slice(0,4);
  const pinRow = document.getElementById('wk-pin-row'), pinStrip = document.getElementById('wk-pin-strip');
  const freqRow = document.getElementById('wk-freq-row'), freqStrip = document.getElementById('wk-freq-strip');
  if(pinRow && pinStrip){
    pinRow.style.display = pins.length ? 'block' : 'none';
    pinStrip.innerHTML = pins.map(id=>`<a class="wk-pin-btn" href="/${id}-tool">★ ${WK_TOOL_LABELS[id]||id}</a>`).join('');
  }
  if(freqRow && freqStrip){
    freqRow.style.display = freq.length ? 'block' : 'none';
    freqStrip.innerHTML = freq.map(id=>`<a class="wk-recent-btn" href="/${id}-tool">${WK_TOOL_LABELS[id]||id}<span class="wk-freq-badge">${f[id]}×</span></a>`).join('');
  }
  wkUpdatePinStars();
}

/* ═══════════════════════════════════════════
   1. WORD UNSCRAMBLER
═══════════════════════════════════════════ */
function doUnscramble(){
  if(wkDeferUntilDict(doUnscramble, arguments)) return;
  const inpEl = document.getElementById('unscramble-input');
  if(!inpEl) return;
  const raw = inpEl.value.trim().toLowerCase().replace(/[^a-z?]/g, '');
  if(!raw){ wkToast('Enter letters (use ? for wildcard)'); return; }
  const found = DICT.filter(w => w.length >= 2 && w.length <= raw.length && canMakeWord(w, raw));
  found.sort((a,b) => b.length - a.length || scrabblePlayInfo(b, raw).pts - scrabblePlayInfo(a, raw).pts || a.localeCompare(b));
  window._unscrambleRack = raw;
  renderUnscrambleResults(found, raw);
}

function renderUnscrambleResults(found, raw){
  const container = document.getElementById('unscramble-results');
  const filters = document.getElementById('unscramble-filters');
  if(!found.length){
    container.innerHTML = '<div class="empty-state"><span class="empty-icon">∅</span>No valid dictionary words can be built from those letters.</div>';
    filters.innerHTML = '';
    return;
  }
  const byLen = {};
  found.forEach(w => { (byLen[w.length] || (byLen[w.length] = [])).push(w); });
  const lens = Object.keys(byLen).map(Number).sort((a,b)=>b-a);
  filters.innerHTML = `<button type="button" class="filter-btn on" onclick="setUnscrambleLen('all',this)">All (${found.length})</button>` +
    lens.map(l=>`<button type="button" class="filter-btn" onclick="setUnscrambleLen(${l},this)">${l} letters (${byLen[l].length})</button>`).join('');
  window._unscrambleByLen = byLen;
  window._unscrambleLens = lens;
  window._unscrambleAll = found;
  renderUnscrambleGroups('all');
}

function setUnscrambleLen(len, btn){
  document.querySelectorAll('#unscramble-filters .filter-btn').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
  renderUnscrambleGroups(len);
}

function renderUnscrambleGroups(lenFilter){
  const container = document.getElementById('unscramble-results');
  const byLen = window._unscrambleByLen || {}, lens = window._unscrambleLens || [], all = window._unscrambleAll || [], rack = window._unscrambleRack || '';
  const toShow = lenFilter === 'all' ? lens : lens.filter(l => l == lenFilter);
  const count = lenFilter === 'all' ? all.length : (byLen[lenFilter] ? byLen[lenFilter].length : 0);
  let html = `<div class="results-header"><div class="results-label">${count} playable words (click any word to copy)</div><button type="button" class="wk-btn-outline" style="padding:4px 11px;font-size:12px" onclick="showWKShare('${rack}',${all.length},'Word Unscrambler')">Share (${all.length})</button></div><div class="word-groups">`;
  toShow.forEach(l => {
    const words = byLen[l].slice(0, 120);
    html += `<div class="word-group"><div class="wg-label">${l}-letter words (${byLen[l].length})</div><div class="word-chips">${words.map(w => {
      const info = scrabblePlayInfo(w, rack);
      return `<button type="button" class="word-chip${info.bingo?' highlight':''}" onclick="copyWord('${w.toUpperCase()}')" title="${info.pts} Scrabble pts${info.bingo?' (incl. +50 Bingo!)':''}">${w.toUpperCase()} <span style="font-size:10.5px;opacity:.65">${info.pts}</span></button>`;
    }).join('')}</div></div>`;
  });
  html += '</div>';
  container.innerHTML = html;
}
function quickUnscramble(w){ document.getElementById('unscramble-input').value = w; doUnscramble(); }

/* ═══════════════════════════════════════════
   2. ANAGRAM FINDER
═══════════════════════════════════════════ */
function doAnagram(){
  if(wkDeferUntilDict(doAnagram, arguments)) return;
  const inpEl = document.getElementById('anagram-input');
  if(!inpEl) return;
  const raw = inpEl.value.trim().toLowerCase().replace(/[^a-z?]/g, '');
  if(!raw){ wkToast('Enter a word to find exact anagrams'); return; }
  const found = DICT.filter(w => w.length === raw.length && w !== raw && canMakeWord(w, raw));
  const container = document.getElementById('anagram-results');
  if(!found.length){
    container.innerHTML = `<div class="empty-state"><span class="empty-icon">∅</span>No exact same-length anagrams found for <strong>${raw.toUpperCase()}</strong>. Try <a href="/unscramble-tool?q=${encodeURIComponent(raw)}" style="color:var(--accent)">Unscrambler</a> for shorter sub-words!</div>`;
    return;
  }
  let html = `<div class="results-header"><div class="results-label">Exact anagrams of ${raw.toUpperCase()}</div><div class="results-count">${found.length} found</div></div>`;
  found.forEach(w => {
    html += `<div class="anagram-pair" onclick="copyWord('${w.toUpperCase()}')" style="cursor:pointer" title="Click to copy"><span class="anagram-word">${raw.toUpperCase()}</span><span style="color:var(--ink3)">→</span><span class="anagram-word" style="color:var(--accent)">${w.toUpperCase()}</span><span class="anagram-score">${scrabblePlayInfo(w, raw).pts} pts</span></div>`;
  });
  container.innerHTML = html;
}
function quickAnagram(w){ document.getElementById('anagram-input').value = w; doAnagram(); }

/* ═══════════════════════════════════════════
   3. RHYME FINDER (HYBRID DATAMUSE + PHONETIC OFFLINE ENGINE)
═══════════════════════════════════════════ */
function normalizePhoneticTail(word){
  /* Normalizes common English silent-e & vowel digraph rhyme nuclei for accurate offline rhyming */
  let w = word.toLowerCase();
  const rules = [
    [/ough$/, 'uff'], [/ight$/, 'ite'], [/eigh$/, 'ay'], [/tion$/, 'shun'], [/sion$/, 'zhun'],
    [/ture$/, 'cher'], [/sure$/, 'zher'], [/ious$/, 'us'], [/eous$/, 'us'], [/gue$/, 'g'], [/que$/, 'k'],
    [/ph/g, 'f'], [/ck$/g, 'k'], [/dge$/, 'j'], [/tch$/, 'ch'],
    [/ee([^aeiouy]*)$/, 'EE$1'], [/ea([^aeiouy]*)$/, 'EE$1'], [/ie([^aeiouy]+)$/, 'EE$1'],
    [/oo([^aeiouy]*)$/, 'OO$1'], [/ew$/, 'OO'], [/ue$/, 'OO'],
    [/ai([^aeiouy]+)$/, 'AY$1'], [/ay$/, 'AY'], [/ey$/, 'EE'],
    [/oa([^aeiouy]+)$/, 'OH$1'], [/ow$/, 'OH'],
    [/ou([^aeiouy]+)$/, 'OW$1'],
    [/a([^aeiouy])e$/, 'AY$1'], [/i([^aeiouy])e$/, 'IY$1'], [/o([^aeiouy])e$/, 'OH$1'], [/u([^aeiouy])e$/, 'OO$1'], [/e([^aeiouy])e$/, 'EE$1']
  ];
  for(const [rx, rep] of rules){ w = w.replace(rx, rep); }
  const m = w.match(/([AEIOUY]+|[aeiouy]+)([^aeiouyAEIOUY]*)$/);
  return m ? {nucleus: m[1].toLowerCase(), coda: m[2].toLowerCase(), rime: (m[1]+m[2]).toLowerCase()} : {nucleus:'', coda:w.slice(-2), rime:w.slice(-3)};
}

function getOfflineRhymes(word){
  const w = word.toLowerCase();
  const target = normalizePhoneticTail(w);
  const perfect = [], near = [], slant = [];
  for(const d of DICT){
    if(d === w || d.length < 2) continue;
    if(w.endsWith(d) && d.length <= 3) continue;
    const cand = normalizePhoneticTail(d);
    if(target.rime.length >= 2 && cand.rime === target.rime){
      perfect.push(d);
    } else if(target.nucleus && cand.nucleus === target.nucleus && cand.coda && target.coda && cand.coda.slice(-1) === target.coda.slice(-1)){
      near.push(d);
    } else if(target.coda.length >= 2 && cand.coda === target.coda){
      slant.push(d);
    }
  }
  const sortClean = arr => arr.sort((a,b) => Math.abs(a.length - w.length) - Math.abs(b.length - w.length) || a.localeCompare(b));
  return {perfect: sortClean(perfect).slice(0, 36), near: sortClean(near).slice(0, 28), slant: sortClean(slant).slice(0, 24), source: 'Built-in Phonetic Engine'};
}

async function doRhyme(){
  if(wkDeferUntilDict(doRhyme, arguments)) return;
  const inpEl = document.getElementById('rhyme-input');
  if(!inpEl) return;
  const w = inpEl.value.trim().toLowerCase().replace(/[^a-z]/g, '');
  if(!w){ wkToast('Enter a word to find rhymes'); return; }
  const container = document.getElementById('rhyme-results');
  container.innerHTML = '<div class="empty-state">Searching phonetic rhymes…</div>';

  let result = null;
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 2200);
    const [pRes, nRes] = await Promise.all([
      fetch(`https://api.datamuse.com/words?rel_rhy=${encodeURIComponent(w)}&max=45`, {signal: ctrl.signal}),
      fetch(`https://api.datamuse.com/words?rel_nry=${encodeURIComponent(w)}&max=35`, {signal: ctrl.signal})
    ]);
    clearTimeout(timer);
    if(pRes.ok && nRes.ok){
      const pJson = await pRes.json(), nJson = await nRes.json();
      const cleanFilter = items => items.map(x=>x.word).filter(x => /^[a-z]+$/.test(x) && x !== w && (DICT_SET.has(x) || x.length >= 3));
      const pWords = cleanFilter(pJson);
      const nWords = cleanFilter(nJson).filter(x => !pWords.includes(x));
      if(pWords.length || nWords.length){
        const off = getOfflineRhymes(w);
        result = {perfect: pWords.slice(0, 40), near: nWords.slice(0, 30), slant: off.slant.filter(x=>!pWords.includes(x)&&!nWords.includes(x)).slice(0, 20), source: 'CMU Pronouncing Dictionary'};
      }
    }
  } catch(e){}

  if(!result) result = getOfflineRhymes(w);
  const {perfect, near, slant, source} = result;
  if(!perfect.length && !near.length && !slant.length){
    container.innerHTML = `<div class="empty-state"><span class="empty-icon">♪</span>No close rhymes found for <strong>${w}</strong>.</div>`;
    return;
  }
  const section = (words, cls, label) => words.length ? `<div class="rhyme-section ${cls}"><div class="rhyme-section-title">${label} (${words.length})</div><div class="word-chips">${words.map(ww=>`<button type="button" class="word-chip" onclick="copyWord('${ww}')">${ww}</button>`).join('')}</div></div>` : '';
  container.innerHTML = `<div class="results-header"><div class="results-label">Rhymes for <em style="color:var(--accent)">${w}</em></div><div class="results-count">${perfect.length+near.length+slant.length} matches · ${source}</div></div>` +
    section(perfect, 'perfect', 'Perfect Rhymes (Exact Stressed Vowel + Ending)') +
    section(near, 'near', 'Near / Family Rhymes (Shared Vowel Nucleus)') +
    section(slant, 'slant', 'Slant / Consonance Rhymes');
}
function quickRhyme(w){ document.getElementById('rhyme-input').value = w; doRhyme(); }

/* ═══════════════════════════════════════════
   4. WORDLE HELPER (EXACT DUPLICATE-LETTER LOGIC)
═══════════════════════════════════════════ */
let wordleGuesses = [];

function renderWordleGuesses(){
  const container = document.getElementById('wordle-guesses');
  if(!container) return;
  if(!wordleGuesses.length){
    container.innerHTML = '<div style="font-size:13px;color:var(--ink3);padding:.35rem 0">No guesses added yet — enter your 5-letter guess below, then click tiles to match your Wordle colors.</div>';
    return;
  }
  container.innerHTML = wordleGuesses.map((g, gi) => `
    <div style="display:flex;gap:8px;align-items:center">
      <div style="display:flex;gap:5px">${g.letters.map((l, li) => `
        <button type="button" class="wordle-cell ${l.state}" onclick="cycleWordleTile(${gi},${li})" aria-label="Letter ${l.char}, ${l.state}. Click to cycle color">${l.char}</button>
      `).join('')}</div>
      <button type="button" onclick="removeWordleGuess(${gi})" aria-label="Remove guess" class="wk-btn-outline" style="padding:6px 10px;font-size:12px">✕</button>
    </div>`).join('');
}

function addWordleGuess(){
  const inp = document.getElementById('wordle-guess-input');
  if(!inp) return;
  const val = inp.value.trim().toUpperCase().replace(/[^A-Z]/g, '');
  if(val.length !== 5){ wkToast('Enter an exact 5-letter guess word'); return; }
  wordleGuesses.push({letters: val.split('').map(c => ({char:c, state:'grey'}))});
  inp.value = '';
  renderWordleGuesses();
  solveWordle();
}

function removeWordleGuess(gi){ wordleGuesses.splice(gi, 1); renderWordleGuesses(); solveWordle(); }
function cycleWordleTile(gi, li){
  const states = ['grey', 'yellow', 'green'];
  const cur = wordleGuesses[gi].letters[li].state;
  wordleGuesses[gi].letters[li].state = states[(states.indexOf(cur) + 1) % 3];
  renderWordleGuesses();
  solveWordle();
}
function clearWordleGuesses(){
  wordleGuesses = [];
  const ex = document.getElementById('wordle-excluded');
  if(ex) ex.value = '';
  renderWordleGuesses();
  document.getElementById('wordle-results').innerHTML = '<div class="empty-state"><span class="empty-icon">W</span>Add a 5-letter guess above and click tiles to cycle Grey → Yellow → Green.</div>';
}

function solveWordle(){
  if(wkDeferUntilDict(solveWordle, arguments)) return;
  const exEl = document.getElementById('wordle-excluded');
  const excluded = ((exEl && exEl.value) || '').toLowerCase().replace(/[^a-z]/g, '');
  let candidates = [...WORDLE_POOL];

  for(const g of wordleGuesses){
    /* Count green+yellow vs grey per letter within THIS guess to handle duplicate letters accurately! */
    const posCount = {}, greySeen = {};
    g.letters.forEach((l, idx) => {
      const c = l.char.toLowerCase();
      if(l.state === 'green' || l.state === 'yellow') posCount[c] = (posCount[c] || 0) + 1;
      else greySeen[c] = true;
    });

    candidates = candidates.filter(w => {
      for(let i=0; i<5; i++){
        const l = g.letters[i], c = l.char.toLowerCase();
        if(l.state === 'green' && w[i] !== c) return false;
        if(l.state === 'yellow' && w[i] === c) return false;
        if(l.state === 'grey' && w[i] === c) return false;
      }
      for(const c of Object.keys(posCount)){
        let cnt = 0; for(let j=0; j<5; j++) if(w[j] === c) cnt++;
        if(greySeen[c]){ if(cnt !== posCount[c]) return false; }
        else { if(cnt < posCount[c]) return false; }
      }
      for(const c of Object.keys(greySeen)){
        if(!posCount[c] && w.includes(c)) return false;
      }
      return true;
    });
  }

  if(excluded){
    candidates = candidates.filter(w => ![...excluded].some(c => w.includes(c)));
  }

  /* Prioritize common everyday 5-letter answers at the top */
  const commonSet = new Set(COMMON_5);
  candidates.sort((a,b) => (commonSet.has(b)?1:0) - (commonSet.has(a)?1:0) || a.localeCompare(b));

  const container = document.getElementById('wordle-results');
  if(!candidates.length){
    container.innerHTML = '<div class="empty-state"><span class="empty-icon">∅</span>No 5-letter words match those exact tile colors. Double-check your yellow/green tiles!</div>';
    return;
  }
  const top = candidates.slice(0, 90);
  container.innerHTML = `<div class="results-header"><div class="results-label">Matching 5-letter answers (most likely first)</div><div class="results-count">${candidates.length} candidates</div></div>
    <div class="word-chips">${top.map(w => `<button type="button" class="word-chip${commonSet.has(w)?' highlight':''}" onclick="copyWord('${w.toUpperCase()}')" title="${commonSet.has(w)?'Common Wordle answer — click to copy':'Valid 5-letter guess'}">${w.toUpperCase()}</button>`).join('')}</div>
    ${candidates.length > 90 ? `<div style="font-size:12px;color:var(--ink3);margin-top:.75rem">Showing top 90 of ${candidates.length} matches. Highlighted chips are common daily Wordle answers.</div>` : ''}`;
}

/* ═══════════════════════════════════════════
   5. MINI CROSSWORD (30 CHECKED 5×5 GRIDS, A NEW ONE EACH DAY + MOBILE KEYBOARD)
═══════════════════════════════════════════ */
const CW_PUZZLES = [
  {
    title: "Mini #1", size: 5,
    rows: ["#DOTE", "TERRA", "ELDER", "STEAL", "TART#"],
    words: [
      {word:"DOTE",  row:0, col:1, dir:"across", clue:"Shower with affection (on)"},
      {word:"TERRA", row:1, col:0, dir:"across", clue:"___ firma (solid ground)"},
      {word:"ELDER", row:2, col:0, dir:"across", clue:"Respected senior community member"},
      {word:"STEAL", row:3, col:0, dir:"across", clue:"Swipe second base in baseball"},
      {word:"TART",  row:4, col:0, dir:"across", clue:"Tangy fruit pastry"},
      {word:"TEST",  row:1, col:0, dir:"down",   clue:"Classroom exam or trial run"},
      {word:"DELTA", row:0, col:1, dir:"down",   clue:"Triangular river mouth; fourth Greek letter"},
      {word:"ORDER", row:0, col:2, dir:"down",   clue:"Judge's courtroom command"},
      {word:"TREAT", row:0, col:3, dir:"down",   clue:"Halloween candy reward"},
      {word:"EARL",  row:0, col:4, dir:"down",   clue:"___ Grey bergamot tea"}
    ]
  },
  {
    title: "Mini #2", size: 5,
    rows: ["#STEM", "SHOVE", "TAKEN", "UPEND", "BENT#"],
    words: [
      {word:"STEM",  row:0, col:1, dir:"across", clue:"Rose stalk; science & math acronym"},
      {word:"SHOVE", row:1, col:0, dir:"across", clue:"Push roughly in a crowd"},
      {word:"TAKEN", row:2, col:0, dir:"across", clue:"Already spoken for, as a seat"},
      {word:"UPEND", row:3, col:0, dir:"across", clue:"Turn upside down; overturn"},
      {word:"BENT",  row:4, col:0, dir:"across", clue:"Curved out of shape"},
      {word:"STUB",  row:1, col:0, dir:"down",   clue:"Torn movie ticket keepsake"},
      {word:"SHAPE", row:0, col:1, dir:"down",   clue:"Circle, hexagon, or octagon"},
      {word:"TOKEN", row:0, col:2, dir:"down",   clue:"Arcade coin or subway fare piece"},
      {word:"EVENT", row:0, col:3, dir:"down",   clue:"Concert, gala, or Olympic race"},
      {word:"MEND",  row:0, col:4, dir:"down",   clue:"Repair with needle and thread"}
    ]
  },
  {
    title: "Mini #3", size: 5,
    rows: ["#SUCH", "VILLA", "ENTER", "SCRAP", "TEAR#"],
    words: [
      {word:"SUCH",  row:0, col:1, dir:"across", clue:"'No ___ luck!'"},
      {word:"VILLA", row:1, col:0, dir:"across", clue:"Countryside Mediterranean estate"},
      {word:"ENTER", row:2, col:0, dir:"across", clue:"Return key on a keyboard"},
      {word:"SCRAP", row:3, col:0, dir:"across", clue:"Leftover piece of fabric or metal"},
      {word:"TEAR",  row:4, col:0, dir:"across", clue:"Rip along a dotted line"},
      {word:"VEST",  row:1, col:0, dir:"down",   clue:"Sleeveless three-piece suit garment"},
      {word:"SINCE", row:0, col:1, dir:"down",   clue:"From that past moment until now"},
      {word:"ULTRA", row:0, col:2, dir:"down",   clue:"Prefix meaning beyond or extreme"},
      {word:"CLEAR", row:0, col:3, dir:"down",   clue:"Cloudless and transparent"},
      {word:"HARP",  row:0, col:4, dir:"down",   clue:"Plucked 47-string orchestral instrument"}
    ]
  },
  {
    title: "Mini #4", size: 5,
    rows: ["#MUSH", "WINCE", "ONION", "LOTUS", "FRET#"],
    words: [
      {word:"MUSH",  row:0, col:1, dir:"across", clue:"Sled-dog driver's shout"},
      {word:"WINCE", row:1, col:0, dir:"across", clue:"Flinch slightly at a sour taste"},
      {word:"ONION", row:2, col:0, dir:"across", clue:"Tear-inducing kitchen bulb"},
      {word:"LOTUS", row:3, col:0, dir:"across", clue:"Sacred water lily; yoga posture"},
      {word:"FRET",  row:4, col:0, dir:"across", clue:"Raised ridge on a guitar neck"},
      {word:"WOLF",  row:1, col:0, dir:"down",   clue:"Howling pack predator"},
      {word:"MINOR", row:0, col:1, dir:"down",   clue:"Secondary college field; sad musical key"},
      {word:"UNITE", row:0, col:2, dir:"down",   clue:"Join forces as one"},
      {word:"SCOUT", row:0, col:3, dir:"down",   clue:"Talent finder or merit-badge earner"},
      {word:"HENS",  row:0, col:4, dir:"down",   clue:"Egg-laying barnyard birds"}
    ]
  },
  {
    title: "Mini #5", size: 5,
    rows: ["#SHAD", "STALE", "PASTA", "UTTER", "DEER#"],
    words: [
      {word:"SHAD",  row:0, col:1, dir:"across", clue:"Coastal herring-family fish"},
      {word:"STALE", row:1, col:0, dir:"across", clue:"No longer fresh, like day-old bread"},
      {word:"PASTA", row:2, col:0, dir:"across", clue:"Penne, fusilli, or linguine"},
      {word:"UTTER", row:3, col:0, dir:"across", clue:"Speak aloud; complete and total"},
      {word:"DEER",  row:4, col:0, dir:"across", clue:"Antlered forest grazer"},
      {word:"SPUD",  row:1, col:0, dir:"down",   clue:"Informal baked potato"},
      {word:"STATE", row:0, col:1, dir:"down",   clue:"Solid, liquid, or gas"},
      {word:"HASTE", row:0, col:2, dir:"down",   clue:"'___ makes waste'"},
      {word:"ALTER", row:0, col:3, dir:"down",   clue:"Tailor a hemline"},
      {word:"DEAR",  row:0, col:4, dir:"down",   clue:"Traditional letter opener"}
    ]
  }
];

/* Each extra puzzle is [rows, across clues top to bottom, down clues left to right]; the answers come from the grid. */
CW_PUZZLES.push(...[
  [["##HAM", "DRAMA", "ROBIN", "ASIDE", "GET##"], ["Cured pork in a deli sandwich", "Play staged in a theater", "Red-breasted garden bird", "Out of the way; off to one ___", "Obtain or receive"], ["Pull along the ground", "Thorny Valentine's Day flower", "Routine that is hard to break", "In the middle of", "Long hair on a lion's neck"]],
  [["##GEM", "ARRAY", "ROOST", "CLOTH", "HEM##"], ["Ruby or emerald, for example", "Impressive display or range", "Place where birds settle to sleep", "Woven material for making clothes", "Bottom edge of a skirt"], ["Curved top of a doorway", "Part played by an actor", "Person getting married, with the bride", "Where the sun rises", "Story about gods and heroes"]],
  [["##PUP", "SPARE", "LARGE", "OTTER", "WHY##"], ["Young dog", "Extra tire in the trunk", "Big; one size up from medium", "River animal that floats on its back", "Question that asks for a reason"], ["The opposite of fast", "Walking trail through a park", "Celebration with cake and balloons", "Strong desire to do something", "Look closely; an equal"]],
  [["##ASH", "SLICE", "TIDAL", "AMEND", "RED##"], ["What a wood fire leaves behind", "Single piece of pizza", "___ wave", "Change a law or document", "Color of a stop sign"], ["Twinkling light in the night sky", "Green citrus fruit", "Helped", "Check quickly, as a page or barcode", "Kept in one's hand"]],
  [["##SIT", "SCARY", "TULIP", "ERASE", "WED##"], ["Command for a dog", "Like a good Halloween costume", "Spring flower linked with the Netherlands", "Rub out pencil marks", "Get married"], ["Thick dish of meat and vegetables", "Remedy for an illness", "Bowl of mixed greens", "Colored part of the eye", "Use a keyboard"]],
  [["##NOR", "STOVE", "WOVEN", "AGENT", "PAL##"], ["Neither this ___ that", "Kitchen appliance for boiling a kettle", "Made on a loom", "Spy, or an actor's representative", "Good friend"], ["Trade one thing for another", "Garment worn in ancient Rome", "Long work of fiction", "Where bread is baked", "Monthly payment to a landlord"]],
  [["##FED", "CHILI", "HORSE", "ASSET", "PET##"], ["Gave food to", "Spicy bean and beef dish", "Animal with a saddle and reins", "Something valuable that you own", "Cat, dog or goldfish, perhaps"], ["Fellow, informally", "Garden watering tube", "Ahead of everyone else", "Or ___ (otherwise)", "The food a person usually eats"]],
  [["##AND", "IGLOO", "TALON", "CLONE", "HAY##"], ["Salt ___ pepper", "Dome-shaped house of snow", "Sharp claw of an eagle", "Exact genetic copy", "Dried grass fed to horses"], ["Feeling that makes you scratch", "Grand festive occasion", "Mixture of metals, such as brass", "Midday", "Finished; cooked enough"]],
  [["##AID", "WORSE", "ANGLE", "GLUED", "EYE##"], ["First ___ kit", "Less good than before", "Corner measured in degrees", "Stuck together with paste", "Organ used for seeing"], ["Pay for hourly work", "One and ___", "Disagree out loud", "Small island", "Brave act; house ownership paper"]],
  [["##SOB", "HIPPO", "IDEAL", "DEALT", "EAR##"], ["Cry noisily", "Large African river animal, for short", "Perfect in every way", "Handed out playing cards", "Body part that hears"], ["Conceal from view", "What a light bulb stands for in cartoons", "Long pointed weapon", "Milky gem that flashes with color", "Flash of lightning"]],
  [["##SOW", "GRAPE", "RULER", "ALONE", "MEN##"], ["Plant seeds", "Small fruit used to make wine", "Twelve-inch measuring stick", "With nobody else", "Adult males"], ["Small metric unit of weight", "Something you must follow in a game", "Place to get a haircut", "Not shut", "\"We ___ here first\""]],
  [["##ROW", "STORE", "ORGAN", "FAULT", "APE##"], ["Line of theater seats", "Shop", "Heart, liver or lung", "Crack in the earth that causes quakes", "Gorilla or chimpanzee"], ["Couch", "Device for catching mice", "Dishonest but likable person", "Spoken rather than written", "Left; departed"]],
  [["##HER", "GLIDE", "RANGE", "ANGEL", "BEE##"], ["Belonging to that woman", "Move smoothly, like a skater", "Row of mountains", "Winged figure on top of a Christmas tree", "Insect that makes honey"], ["Take hold of suddenly", "Narrow country road", "Metal part that lets a door swing", "Border or rim", "Spool for a fishing line"]],
  [["##HAT", "SCORE", "OUTER", "DREAM", "ALL##"], ["Baseball cap or beret", "Final points in a game", "On the outside; ___ space", "Story your mind tells while you sleep", "Every one of them"], ["Fizzy soft drink", "Twist of hair", "Place to stay on vacation", "Length times width", "School period, such as fall or spring"]],
  [["##NET", "BRAVE", "RISEN", "APART", "GEL##"], ["What a tennis ball must clear", "Showing courage", "Up, as the sun after dawn", "Separated by distance", "Hair-styling product"], ["Boast", "Ready to eat, as a banana", "Relating to the nose", "At any time", "Canvas shelter for campers"]],
  [["##ROD", "SHAVE", "HAVEN", "EVERY", "DEN##"], ["Pole for catching fish", "Remove a beard", "Safe place", "Each and ___", "Home of a fox"], ["Garden building for tools", "Own or possess", "Large black bird", "Finished; above", "Say that something isn't true"]],
  [["#MUST", "DANCE", "INDEX", "AGENT", "LORE#"], ["Have to", "Waltz or tango", "Alphabetical list at the back of a book", "Secret ___ (James Bond, for one)", "Traditional stories and knowledge"], ["Round face of a clock", "Sweet tropical fruit with a large stone", "Beneath", "Part of a play or movie", "Message sent by phone"]],
  [["##RIM", "STONE", "TRUCE", "EIGHT", "WOE##"], ["Edge of a basketball hoop", "Small rock", "Agreement to stop fighting", "Number of legs on a spider", "Great sadness"], ["Worry quietly; slow-cooked meal", "Group of three", "Makeup for the cheeks", "Twelfth part of a foot", "Get together with"]],
  [["##WEB", "PROVE", "EAVES", "SCENT", "TEN##"], ["What a spider spins", "Show that something is true", "Roof edges that hang past the walls", "Pleasant smell", "Number of fingers on two hands"], ["Annoying insect or person", "Running event", "Made by crossing threads", "Flat and level; not odd", "Better than all the others"]],
  [["##WHO", "STRIP", "AWOKE", "LINEN", "EGG##"], ["Question word for a person", "Long, narrow piece", "Stopped sleeping", "Cloth made from flax", "Breakfast food that comes in a shell"], ["Event with lower prices", "Small thin branch", "Not right", "Long walk in the hills", "Ready for customers"]],
  [["##ACT", "HUMOR", "OPERA", "MONEY", "END##"], ["Perform on stage", "What makes a joke funny", "Play in which the words are sung", "Cash in your wallet", "Finish"], ["Where the heart is, they say", "Once ___ a time", "Make changes to a text", "Middle of an apple", "Flat board for carrying drinks"]],
  [["##SAW", "STAGE", "HATER", "OXIDE", "TIN##"], ["Tool for cutting wood", "Platform for a band", "Person who criticizes everything", "Rust is an iron ___", "Metal used to coat cans"], ["Photo, or an injection", "Yellow car for hire", "Smooth, shiny fabric", "Matured, like cheese or wine", "They ___ late yesterday"]],
  [["##HOW", "CRANE", "LANCE", "AIDED", "PLY##"], ["In what way?", "Tall machine on a building site; long-legged bird", "Weapon carried by a knight on horseback", "Gave assistance to", "Layer of plywood or toilet paper"], ["Show appreciation after a concert", "Track for a train", "Useful and close by", "___ upon a time", "Unwanted garden plant"]],
  [["##ADD", "COLOR", "ABOVE", "RENEW", "DYE##"], ["Find the sum", "Red, blue or green", "Higher than", "Extend a library loan", "Change the shade of fabric or hair"], ["Birthday greeting in an envelope", "Do as you are told", "By yourself", "Bird that stands for peace", "Made a picture with a pencil"]],
  [["##APT", "IGLOO", "DRILL", "LEVEL", "EWE##"], ["Suitable", "Arctic shelter built from snow blocks", "Tool for making holes", "Perfectly flat", "Female sheep"], ["Doing nothing", "Became larger", "Living", "Tall support for a tent or flag", "Charge for using a road or bridge"]]
].map(([rows, across, down], i) => {
  const entry = (line, clue, dir, n) => {
    const at = line.search(/[^#]/);
    return {word: line.replace(/#/g, ''), row: dir === 'across' ? n : at, col: dir === 'across' ? at : n, dir, clue};
  };
  return {title: `Mini #${i + 6}`, size: 5, rows, words: [
    ...rows.map((line, r) => entry(line, across[r], 'across', r)),
    ...rows.map((_, c) => entry(rows.map(line => line[c]).join(''), down[c], 'down', c))
  ]};
}));

let cwIdx = Math.floor(Date.now() / 86400000) % CW_PUZZLES.length, cwPuzzle = null, cwActiveCell = null, cwActiveDir = 'across', cwTab = 'across';

function newCrossword(next=true){
  if(next && cwPuzzle) cwIdx = (cwIdx + 1) % CW_PUZZLES.length;
  cwPuzzle = CW_PUZZLES[cwIdx];
  buildCrossword();
}

function buildCrossword(){
  const gEl = document.getElementById('cw-grid');
  if(!gEl) return;
  const doneMsg = document.getElementById('cw-complete-msg');
  if(doneMsg) doneMsg.style.display = 'none';
  const p = cwPuzzle, SIZE = p.size;

  /* Number starting cells in reading order */
  let numCounter = 1;
  const cellNums = {};
  for(let r=0; r<SIZE; r++){
    for(let c=0; c<SIZE; c++){
      if(p.rows[r][c] === '#') continue;
      const startsA = p.words.some(w => w.dir==='across' && w.row===r && w.col===c);
      const startsD = p.words.some(w => w.dir==='down' && w.row===r && w.col===c);
      if(startsA || startsD) cellNums[r+','+c] = numCounter++;
    }
  }
  p.words.forEach(w => { w.num = cellNums[w.row+','+w.col]; });

  gEl.style.gridTemplateColumns = `repeat(${SIZE}, 52px)`;
  gEl.innerHTML = '';
  const cellMap = {};
  window._cwAnswers = {};

  for(let r=0; r<SIZE; r++){
    for(let c=0; c<SIZE; c++){
      const isBlack = p.rows[r][c] === '#';
      const div = document.createElement('div');
      div.className = 'cw-cell' + (isBlack ? ' black' : '');
      const key = r+','+c;
      if(!isBlack){
        window._cwAnswers[key] = '';
        if(cellNums[key]){
          const sp = document.createElement('span');
          sp.className = 'cw-cell-num';
          sp.textContent = cellNums[key];
          div.appendChild(sp);
        }
        const letterSpan = document.createElement('span');
        letterSpan.className = 'cw-letter';
        div.appendChild(letterSpan);
        div.addEventListener('click', () => cwClickCell(r, c));
      }
      cellMap[key] = div;
      gEl.appendChild(div);
    }
  }
  window._cwCellMap = cellMap;
  /* Select first across word by default */
  const firstW = p.words.find(w => w.dir === 'across');
  cwActiveDir = 'across';
  cwActiveCell = {r: firstW.row, c: firstW.col};
  renderCWClues();
  highlightCWWord();
}

function setCWCellText(key, ch){
  window._cwAnswers[key] = ch;
  const el = window._cwCellMap && window._cwCellMap[key];
  if(el){
    const sp = el.querySelector('.cw-letter');
    if(sp) sp.textContent = ch;
  }
}

function isCWWordSolved(w){
  const ans = window._cwAnswers || {};
  for(let i=0; i<w.word.length; i++){
    const r = w.dir==='across' ? w.row : w.row+i;
    const c = w.dir==='across' ? w.col+i : w.col;
    if((ans[r+','+c] || '').toUpperCase() !== w.word[i]) return false;
  }
  return true;
}

function renderCWClues(){
  const clues = document.getElementById('cw-clues');
  if(!clues || !cwPuzzle) return;
  const filtered = cwPuzzle.words.filter(w => w.dir === cwTab).sort((a,b)=>a.num - b.num);
  const activeW = cwActiveCell ? findCWWord(cwActiveCell.r, cwActiveCell.c, cwActiveDir) : null;
  clues.innerHTML = filtered.map(w => {
    const solved = isCWWordSolved(w);
    const isAct = activeW && activeW.dir === w.dir && activeW.num === w.num;
    return `<div class="clue-item${isAct?' active':''}" onclick="cwClickClue('${w.dir}',${w.num})"><span class="clue-num">${w.num}${w.dir==='across'?'A':'D'}</span><span class="clue-text${solved?' solved':''}">${w.clue}</span></div>`;
  }).join('');
}

function setCWTab(t){
  cwTab = t;
  document.getElementById('cwt-across').classList.toggle('on', t==='across');
  document.getElementById('cwt-down').classList.toggle('on', t==='down');
  renderCWClues();
}

function findCWWord(r, c, dir){
  return cwPuzzle.words.find(w => {
    if(w.dir !== dir) return false;
    for(let i=0; i<w.word.length; i++){
      const wr = w.dir==='across' ? w.row : w.row+i;
      const wc = w.dir==='across' ? w.col+i : w.col;
      if(wr===r && wc===c) return true;
    }
    return false;
  });
}

function cwClickCell(r, c){
  if(cwActiveCell && cwActiveCell.r === r && cwActiveCell.c === c){
    const alt = cwActiveDir === 'across' ? 'down' : 'across';
    if(findCWWord(r, c, alt)) cwActiveDir = alt;
  } else {
    cwActiveCell = {r, c};
    if(!findCWWord(r, c, cwActiveDir)) cwActiveDir = cwActiveDir === 'across' ? 'down' : 'across';
  }
  cwTab = cwActiveDir;
  document.getElementById('cwt-across').classList.toggle('on', cwTab==='across');
  document.getElementById('cwt-down').classList.toggle('on', cwTab==='down');
  highlightCWWord();
  renderCWClues();
  focusCWMobileInput();
}

function cwClickClue(dir, num){
  cwActiveDir = dir;
  cwTab = dir;
  const w = cwPuzzle.words.find(x => x.dir===dir && x.num===num);
  if(w){
    cwActiveCell = {r:w.row, c:w.col};
    highlightCWWord();
    renderCWClues();
    focusCWMobileInput();
  }
}

function focusCWMobileInput(){
  const inp = document.getElementById('cw-mobile-input');
  if(inp){ inp.value = ''; inp.focus({preventScroll:true}); }
}

function highlightCWWord(){
  const m = window._cwCellMap || {};
  Object.values(m).forEach(el => el.classList.remove('active','word-active'));
  if(!cwActiveCell || !cwPuzzle) return;
  const w = findCWWord(cwActiveCell.r, cwActiveCell.c, cwActiveDir);
  if(w){
    for(let i=0; i<w.word.length; i++){
      const r = w.dir==='across' ? w.row : w.row+i;
      const c = w.dir==='across' ? w.col+i : w.col;
      if(m[r+','+c]) m[r+','+c].classList.add('word-active');
    }
    const bar = document.getElementById('cw-active-clue');
    if(bar) bar.textContent = `${cwPuzzle.title} · ${w.num}${w.dir==='across'?'A':'D'}: ${w.clue}`;
  }
  const cur = m[cwActiveCell.r+','+cwActiveCell.c];
  if(cur){ cur.classList.remove('word-active'); cur.classList.add('active'); }
}

function cwTypeKey(ch){
  if(!cwActiveCell || !cwPuzzle) return;
  setCWCellText(cwActiveCell.r+','+cwActiveCell.c, ch);
  const dr = cwActiveDir==='down' ? 1 : 0, dc = cwActiveDir==='across' ? 1 : 0;
  const nr = cwActiveCell.r + dr, nc = cwActiveCell.c + dc;
  if(nr < cwPuzzle.size && nc < cwPuzzle.size && cwPuzzle.rows[nr][nc] !== '#'){
    cwActiveCell = {r:nr, c:nc};
  }
  highlightCWWord();
  renderCWClues();
  if(cwPuzzle.words.every(isCWWordSolved)){
    const msg = document.getElementById('cw-complete-msg');
    if(msg) msg.style.display = 'flex';
  }
}

function cwBackspace(){
  if(!cwActiveCell || !cwPuzzle) return;
  const k = cwActiveCell.r+','+cwActiveCell.c;
  if(window._cwAnswers[k]){
    setCWCellText(k, '');
  } else {
    const dr = cwActiveDir==='down' ? -1 : 0, dc = cwActiveDir==='across' ? -1 : 0;
    const nr = cwActiveCell.r + dr, nc = cwActiveCell.c + dc;
    if(nr >= 0 && nc >= 0 && cwPuzzle.rows[nr][nc] !== '#'){
      cwActiveCell = {r:nr, c:nc};
      setCWCellText(nr+','+nc, '');
    }
  }
  highlightCWWord();
  renderCWClues();
}

function cwMoveNextWord(){
  if(!cwPuzzle) return;
  const ordered = [...cwPuzzle.words].sort((a,b) => a.dir.localeCompare(b.dir) || a.num - b.num);
  const curW = cwActiveCell ? findCWWord(cwActiveCell.r, cwActiveCell.c, cwActiveDir) : null;
  const next = ordered[(ordered.indexOf(curW) + 1) % ordered.length];
  cwActiveDir = next.dir; cwTab = next.dir;
  document.getElementById('cwt-across').classList.toggle('on', cwTab==='across');
  document.getElementById('cwt-down').classList.toggle('on', cwTab==='down');
  cwActiveCell = {r:next.row, c:next.col};
  highlightCWWord();
  renderCWClues();
}

function checkCrossword(){
  if(!cwPuzzle) return;
  let right = 0, filled = 0;
  Object.keys(window._cwAnswers).forEach(k => {
    const [r,c] = k.split(',').map(Number);
    const val = window._cwAnswers[k];
    const el = window._cwCellMap[k];
    if(val){
      filled++;
      if(val === cwPuzzle.rows[r][c]){ right++; el.classList.add('correct'); }
      else { el.classList.remove('correct'); }
    }
  });
  const solvedWords = cwPuzzle.words.filter(isCWWordSolved).length;
  wkToast(`${solvedWords}/${cwPuzzle.words.length} words solved (${right}/${filled||0} filled squares right)`);
}

function revealCrossword(){
  if(!cwPuzzle) return;
  for(let r=0; r<cwPuzzle.size; r++){
    for(let c=0; c<cwPuzzle.size; c++){
      if(cwPuzzle.rows[r][c] !== '#'){
        setCWCellText(r+','+c, cwPuzzle.rows[r][c]);
        window._cwCellMap[r+','+c].classList.add('correct');
      }
    }
  }
  renderCWClues();
  const msg = document.getElementById('cw-complete-msg');
  if(msg) msg.style.display = 'flex';
}

/* ═══════════════════════════════════════════
   6. WORD SEARCH (DRAG + TWO-CLICK + CLEAN STATE RESET)
═══════════════════════════════════════════ */
const WS_THEMES = {
  animals:{words:['LION','TIGER','ELEPHANT','PANDA','KOALA','EAGLE','SHARK','WHALE','COBRA','CRANE','ZEBRA','GIRAFFE','CAMEL','OTTER','RABBIT','MONKEY','DOLPHIN','PENGUIN','LEOPARD','BEAVER','HAMSTER','PARROT','TURTLE','LIZARD','BADGER','WALRUS','FALCON','DONKEY','SQUIRREL','OSTRICH']},
  fruits:{words:['APPLE','MANGO','GRAPE','PEACH','MELON','LEMON','BERRY','PLUM','KIWI','GUAVA','BANANA','ORANGE','CHERRY','PAPAYA','APRICOT','LYCHEE','QUINCE','COCONUT','AVOCADO','RAISIN','CURRANT','NECTARINE','PINEAPPLE','MANDARIN','TANGERINE','POMELO','PEAR','DATE','LIME','FIG']},
  countries:{words:['INDIA','JAPAN','ITALY','SPAIN','EGYPT','CANADA','BRAZIL','KENYA','CHILE','PERU','PAKISTAN','FRANCE','GERMANY','TURKEY','MEXICO','NORWAY','SWEDEN','FINLAND','GREECE','PORTUGAL','MOROCCO','NIGERIA','GHANA','VIETNAM','THAILAND','MALAYSIA','NEPAL','QATAR','CUBA','ICELAND']},
  sports:{words:['TENNIS','CRICKET','SOCCER','BOXING','RUGBY','HOCKEY','ROWING','YOGA','CHESS','GOLF','SQUASH','FENCING','KARATE','SAILING','SURFING','SKIING','CYCLING','ARCHERY','BOWLING','BASEBALL','NETBALL','HANDBALL','SWIMMING','DIVING','RUNNING','WRESTLING','LACROSSE','SNOOKER','CURLING','POLO']},
  colors:{words:['CRIMSON','INDIGO','EMERALD','AMBER','VIOLET','CORAL','IVORY','LILAC','SILVER','TEAL','SCARLET','MAROON','OLIVE','BEIGE','PURPLE','YELLOW','ORANGE','TURQUOISE','MAGENTA','CYAN','KHAKI','BRONZE','COPPER','LAVENDER','SAPPHIRE','CHARCOAL','BURGUNDY','GOLD','NAVY','PINK']}
};

let wsGrid=[], wsWords=[], wsFound=[], wsFirstClick=null, wsDragging=false, wsSize=12;

function newWordSearch(){
  const thEl = document.getElementById('ws-theme');
  if(!thEl) return;
  /* Ten words from the theme's thirty; the longest go in first, while the grid is emptiest. */
  const pool = [...(WS_THEMES[thEl.value] || WS_THEMES.animals).words];
  for(let i=pool.length-1; i>0; i--){ const j = Math.floor(Math.random()*(i+1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
  wsWords = pool.slice(0, 10).sort((a,b) => b.length - a.length);
  wsFound = [];
  wsFirstClick = null;
  wsDragging = false;
  window._wsFoundCells = new Set(); /* Fixed state leak from previous puzzle */
  buildWordSearch();
}

function buildWordSearch(){
  wsSize = 12;
  wsGrid = Array.from({length:wsSize}, () => new Array(wsSize).fill(''));
  const placed = [];
  const dirs = [[0,1],[1,0],[1,1],[0,-1],[-1,0],[-1,-1],[1,-1],[-1,1]];
  wsWords.forEach(word => {
    for(let tries=0; tries<250; tries++){
      const dir = dirs[Math.floor(Math.random()*8)];
      const r = Math.floor(Math.random()*wsSize), c = Math.floor(Math.random()*wsSize);
      let ok = true;
      for(let i=0; i<word.length; i++){
        const nr = r + dir[0]*i, nc = c + dir[1]*i;
        if(nr<0 || nr>=wsSize || nc<0 || nc>=wsSize || (wsGrid[nr][nc] && wsGrid[nr][nc]!==word[i])){ ok=false; break; }
      }
      if(ok){
        const cells = [];
        for(let i=0; i<word.length; i++){
          const nr = r + dir[0]*i, nc = c + dir[1]*i;
          wsGrid[nr][nc] = word[i];
          cells.push({r:nr, c:nc});
        }
        placed.push({word, cells});
        break;
      }
    }
  });
  window._wsPlaced = placed;
  const alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  for(let r=0; r<wsSize; r++) for(let c=0; c<wsSize; c++) if(!wsGrid[r][c]) wsGrid[r][c] = alpha[Math.floor(Math.random()*26)];
  renderWSGrid();
  renderWSWords();
  document.getElementById('ws-score').textContent = `0 of ${placed.length} words found`;
  document.getElementById('ws-complete').style.display = 'none';
  document.getElementById('ws-status').textContent = 'Drag across a word, or click its first and last letters';
}

function getLineCells(r1, c1, r2, c2){
  const dr = r2 - r1, dc = c2 - c1;
  const steps = Math.max(Math.abs(dr), Math.abs(dc));
  if(steps === 0) return [{r:r1, c:c1}];
  if(dr !== 0 && dc !== 0 && Math.abs(dr) !== Math.abs(dc)) return null;
  const sr = Math.sign(dr), sc = Math.sign(dc);
  const out = [];
  for(let i=0; i<=steps; i++) out.push({r: r1 + sr*i, c: c1 + sc*i});
  return out;
}

function highlightWSLine(r1, c1, r2, c2){
  document.querySelectorAll('.ws-cell.selecting').forEach(e => e.classList.remove('selecting'));
  const line = getLineCells(r1, c1, r2, c2);
  if(!line) return;
  line.forEach(pt => {
    const el = document.querySelector(`.ws-cell[data-r="${pt.r}"][data-c="${pt.c}"]`);
    if(el) el.classList.add('selecting');
  });
}

function renderWSGrid(){
  const gEl = document.getElementById('ws-grid');
  if(!gEl) return;
  gEl.style.gridTemplateColumns = `repeat(${wsSize}, 31px)`;
  gEl.innerHTML = '';
  for(let r=0; r<wsSize; r++){
    for(let c=0; c<wsSize; c++){
      const div = document.createElement('div');
      div.className = 'ws-cell' + (window._wsFoundCells.has(r+','+c) ? ' found' : '');
      div.textContent = wsGrid[r][c];
      div.dataset.r = r; div.dataset.c = c;
      div.addEventListener('pointerdown', e => {
        e.preventDefault();
        if(wsFirstClick && !wsDragging && (wsFirstClick.r !== r || wsFirstClick.c !== c)){
          const s = wsFirstClick; wsFirstClick = null;
          checkWSSelection(s.r, s.c, r, c);
          return;
        }
        wsFirstClick = {r, c};
        wsDragging = true;
        highlightWSLine(r, c, r, c);
      });
      div.addEventListener('pointerenter', () => {
        if(wsDragging && wsFirstClick) highlightWSLine(wsFirstClick.r, wsFirstClick.c, r, c);
      });
      div.addEventListener('pointerup', () => {
        if(wsDragging && wsFirstClick){
          wsDragging = false;
          if(wsFirstClick.r !== r || wsFirstClick.c !== c){
            const s = wsFirstClick; wsFirstClick = null;
            checkWSSelection(s.r, s.c, r, c);
          } else {
            document.getElementById('ws-status').textContent = 'Now click the last letter of the word';
          }
        }
      });
      gEl.appendChild(div);
    }
  }
}

function renderWSWords(){
  const container = document.getElementById('ws-words');
  if(!container) return;
  const placed = window._wsPlaced || [];
  container.innerHTML = placed.map(p => `<span class="ws-word${wsFound.includes(p.word)?' found':''}">${p.word}</span>`).join('');
}

function checkWSSelection(r1, c1, r2, c2){
  document.querySelectorAll('.ws-cell.selecting').forEach(e => e.classList.remove('selecting'));
  const placed = window._wsPlaced || [];
  let hit = null;
  placed.forEach(p => {
    if(wsFound.includes(p.word)) return;
    const f = p.cells[0], l = p.cells[p.cells.length-1];
    if((f.r===r1&&f.c===c1&&l.r===r2&&l.c===c2) || (f.r===r2&&f.c===c2&&l.r===r1&&l.c===c1)){
      wsFound.push(p.word);
      p.cells.forEach(cell => window._wsFoundCells.add(cell.r+','+cell.c));
      hit = p.word;
    }
  });
  renderWSGrid();
  renderWSWords();
  document.getElementById('ws-score').textContent = `${wsFound.length} of ${placed.length} words found`;
  document.getElementById('ws-status').textContent = hit ? `Found ${hit}!` : 'Not a hidden word — try again';
  if(wsFound.length === placed.length) document.getElementById('ws-complete').style.display = 'flex';
}

/* ═══════════════════════════════════════════
   7. HANGMAN
═══════════════════════════════════════════ */
const HM_WORDS = {
  animals:['ELEPHANT','PENGUIN','DOLPHIN','GIRAFFE','KANGAROO','CHEETAH','ALLIGATOR','OCTOPUS','BUTTERFLY','CHAMELEON','CROCODILE','HEDGEHOG','LEOPARD','FLAMINGO','TORTOISE','SQUIRREL','RACCOON','PORCUPINE','WOODPECKER','JELLYFISH','SEAHORSE','OSTRICH','MONGOOSE','CATERPILLAR','GRASSHOPPER'],
  countries:['ARGENTINA','PORTUGAL','SINGAPORE','AUSTRALIA','INDONESIA','MONGOLIA','SWITZERLAND','COLOMBIA','MOROCCO','ICELAND','PAKISTAN','BANGLADESH','ETHIOPIA','PHILIPPINES','THAILAND','VENEZUELA','JAMAICA','DENMARK','MADAGASCAR','CAMBODIA','KAZAKHSTAN','ZIMBABWE','BELGIUM','LITHUANIA','ECUADOR'],
  tech:['ALGORITHM','JAVASCRIPT','DATABASE','ENCRYPTION','BANDWIDTH','FRAMEWORK','COMPILER','INTERFACE','PROTOCOL','TELEMETRY','KEYBOARD','SATELLITE','BROWSER','PASSWORD','SMARTPHONE','PROCESSOR','BLUETOOTH','DOWNLOAD','FIREWALL','HEADPHONES','MICROCHIP','NAVIGATION','PROJECTOR','SOFTWARE','WEBSITE'],
  food:['CROISSANT','ASPARAGUS','GUACAMOLE','PISTACHIO','QUESADILLA','PINEAPPLE','BLUEBERRY','ARTICHOKE','CHOCOLATE','CINNAMON','SPAGHETTI','PANCAKE','CHEESECAKE','CAULIFLOWER','MUSHROOM','POMEGRANATE','SANDWICH','TURMERIC','AVOCADO','LASAGNE','BISCUIT','CARDAMOM','COCONUT','DUMPLING','OMELETTE'],
  sports:['BADMINTON','WRESTLING','VOLLEYBALL','BASKETBALL','DECATHLON','GYMNASTICS','ARCHERY','MARATHON','FENCING','TRIATHLON','SWIMMING','SNOWBOARD','SKATING','CYCLING','BASEBALL','LACROSSE','WATERPOLO','HANDBALL','CANOEING','JAVELIN','SURFING','CRICKET','SOFTBALL','BOBSLEIGH','PENTATHLON']
};

let hmWord='', hmGuessed=[], hmWrong=0, hmActive=false;
let hmWins = parseInt(localStorage.getItem('hm-wins')||'0', 10);
let hmLosses = parseInt(localStorage.getItem('hm-losses')||'0', 10);

const HM_DRAW = [
  s => { const c=document.createElementNS('http://www.w3.org/2000/svg','circle'); c.setAttribute('cx','90'); c.setAttribute('cy','45'); c.setAttribute('r','14'); c.setAttribute('fill','none'); s.appendChild(c); },
  s => { const l=document.createElementNS('http://www.w3.org/2000/svg','line'); l.setAttribute('x1','90'); l.setAttribute('y1','59'); l.setAttribute('x2','90'); l.setAttribute('y2','104'); s.appendChild(l); },
  s => { const l=document.createElementNS('http://www.w3.org/2000/svg','line'); l.setAttribute('x1','90'); l.setAttribute('y1','70'); l.setAttribute('x2','66'); l.setAttribute('y2','90'); s.appendChild(l); },
  s => { const l=document.createElementNS('http://www.w3.org/2000/svg','line'); l.setAttribute('x1','90'); l.setAttribute('y1','70'); l.setAttribute('x2','114'); l.setAttribute('y2','90'); s.appendChild(l); },
  s => { const l=document.createElementNS('http://www.w3.org/2000/svg','line'); l.setAttribute('x1','90'); l.setAttribute('y1','104'); l.setAttribute('x2','68'); l.setAttribute('y2','132'); s.appendChild(l); },
  s => { const l=document.createElementNS('http://www.w3.org/2000/svg','line'); l.setAttribute('x1','90'); l.setAttribute('y1','104'); l.setAttribute('x2','112'); l.setAttribute('y2','132'); s.appendChild(l); }
];

function newHangman(){
  const catEl = document.getElementById('hm-cat');
  if(!catEl) return;
  const words = HM_WORDS[catEl.value] || HM_WORDS.animals;
  hmWord = words[Math.floor(Math.random()*words.length)];
  hmGuessed = []; hmWrong = 0; hmActive = true;
  document.getElementById('hm-svg').innerHTML = '<line x1="12" y1="152" x2="128" y2="152"/><line x1="38" y1="152" x2="38" y2="12"/><line x1="38" y1="12" x2="90" y2="12"/><line x1="90" y1="12" x2="90" y2="31"/>';
  document.getElementById('hm-wins').textContent = hmWins;
  document.getElementById('hm-losses').textContent = hmLosses;
  renderHM();
}

function renderHM(){
  document.getElementById('hm-letters').innerHTML = hmWord.split('').map(c => `<div class="hangman-letter">${hmGuessed.includes(c)?c:''}</div>`).join('');
  document.getElementById('hm-wrong').textContent = `${hmWrong}/6 (${hmGuessed.filter(c=>!hmWord.includes(c)).join(' ') || 'none'})`;
  document.getElementById('hm-msg').textContent = '';
  ['hm-kbd-row1','hm-kbd-row2'].forEach((id, ri) => {
    const row = ri===0 ? 'ABCDEFGHIJKLM' : 'NOPQRSTUVWXYZ';
    document.getElementById(id).innerHTML = row.split('').map(c => {
      const used = hmGuessed.includes(c), right = used && hmWord.includes(c), wrong = used && !hmWord.includes(c);
      return `<button type="button" class="kbd-key${right?' used-right':wrong?' used-wrong':''}" onclick="hmGuess('${c}')">${c}</button>`;
    }).join('');
  });
}

function hmGuess(c){
  if(!hmActive || hmGuessed.includes(c)) return;
  hmGuessed.push(c);
  if(!hmWord.includes(c)){
    hmWrong++;
    if(hmWrong <= HM_DRAW.length) HM_DRAW[hmWrong - 1](document.getElementById('hm-svg'));
  }
  renderHM();
  const won = hmWord.split('').every(ch => hmGuessed.includes(ch));
  if(won){
    hmActive = false; hmWins++; localStorage.setItem('hm-wins', hmWins);
    document.getElementById('hm-wins').textContent = hmWins;
    document.getElementById('hm-msg').textContent = `Solved! The word was ${hmWord} 🎉`;
  } else if(hmWrong >= 6){
    hmActive = false; hmLosses++; localStorage.setItem('hm-losses', hmLosses);
    document.getElementById('hm-losses').textContent = hmLosses;
    document.getElementById('hm-msg').textContent = `Out of guesses! The word was ${hmWord}.`;
    document.getElementById('hm-letters').innerHTML = hmWord.split('').map(ch => `<div class="hangman-letter">${ch}</div>`).join('');
  }
}

/* ═══════════════════════════════════════════
   8. DAILY WORD GAME (UNIFIED INPUT + PRACTICE MODE)
═══════════════════════════════════════════ */
let wlGuesses = [], wlCurrentGuess = '', wlAnswer = '', wlGameOver = false, wlPractice = false;

function todayKey(){
  return new Date().toISOString().slice(0, 10); /* UTC, like the daily answer, so the two change together */
}

function initWordlePlay(practiceMode=false){
  if(wkDeferUntilDict(initWordlePlay, arguments)) return;
  const g = document.getElementById('wl-grid');
  if(!g) return;
  wlPractice = practiceMode;
  const pool = COMMON_5.length ? COMMON_5 : ['crane','stone','brave','flame','heart','night','dream','plant','swift','orbit'];
  if(practiceMode){
    wlAnswer = pool[Math.floor(Math.random()*pool.length)].toUpperCase();
    wlGuesses = []; wlCurrentGuess = ''; wlGameOver = false;
  } else {
    const dayIdx = Math.floor(Date.now() / 86400000);
    wlAnswer = pool[(dayIdx * 37) % pool.length].toUpperCase();
    try {
      const saved = JSON.parse(localStorage.getItem('wk-daily-wl-' + todayKey()) || 'null');
      wlGuesses = (saved && Array.isArray(saved.guesses)) ? saved.guesses : [];
    } catch(e){ wlGuesses = []; }
    wlCurrentGuess = '';
    wlGameOver = wlGuesses.includes(wlAnswer) || wlGuesses.length >= 6;
  }
  const modeBadge = document.getElementById('wl-mode-badge');
  if(modeBadge) modeBadge.textContent = practiceMode ? 'Practice Unlimited' : `Daily #${Math.floor(Date.now()/86400000) - 19000}`;
  buildWLGrid();
  buildWLKeyboard();
  wlGuesses.forEach((gu, ri) => renderWLGuess(gu, ri));
  const msg = document.getElementById('wl-msg');
  if(msg){
    if(wlGuesses.includes(wlAnswer)) msg.textContent = `Solved in ${wlGuesses.length}/6! 🎉`;
    else if(wlGuesses.length >= 6) msg.textContent = `Answer: ${wlAnswer}. Click "Practice Word" to play more!`;
    else msg.textContent = 'Type on your keyboard or tap the letters below';
  }
  updateWLStats();
}

function buildWLGrid(){
  const g = document.getElementById('wl-grid');
  g.innerHTML = '';
  for(let r=0; r<6; r++){
    const row = document.createElement('div');
    row.className = 'wl-row';
    for(let c=0; c<5; c++){
      const cell = document.createElement('div');
      cell.className = 'wl-cell';
      cell.id = `wl-cell-${r}-${c}`;
      row.appendChild(cell);
    }
    g.appendChild(row);
  }
}

function buildWLKeyboard(){
  const kb = document.getElementById('wl-keyboard');
  if(!kb) return;
  const rows = [
    ['Q','W','E','R','T','Y','U','I','O','P'],
    ['A','S','D','F','G','H','J','K','L'],
    ['ENTER','Z','X','C','V','B','N','M','⌫']
  ];
  kb.innerHTML = '';
  rows.forEach(keys => {
    const rEl = document.createElement('div');
    rEl.className = 'wl-kb-row';
    keys.forEach(k => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'kbd-key';
      if(k.length === 1) btn.id = 'wl-kb-' + k;
      else btn.classList.add('wide');
      btn.textContent = k;
      btn.onclick = () => handleWLKey(k);
      rEl.appendChild(btn);
    });
    kb.appendChild(rEl);
  });
}

function handleWLKey(k){
  if(wlGameOver) return;
  if(k === 'ENTER') submitWLGuess();
  else if(k === '⌫' || k === 'BACKSPACE'){
    wlCurrentGuess = wlCurrentGuess.slice(0, -1);
    updateWLCurrentRow();
  } else if(/^[A-Z]$/.test(k) && wlCurrentGuess.length < 5){
    wlCurrentGuess += k;
    updateWLCurrentRow();
  }
}

function updateWLCurrentRow(){
  const ri = wlGuesses.length;
  for(let c=0; c<5; c++){
    const cell = document.getElementById(`wl-cell-${ri}-${c}`);
    if(cell) cell.textContent = wlCurrentGuess[c] || '';
  }
}

function evaluateWordleGuess(guess, answer){
  const res = new Array(5).fill('absent');
  const ans = answer.split(''), gu = guess.split(''), used = new Array(5).fill(false);
  for(let i=0; i<5; i++){ if(gu[i] === ans[i]){ res[i] = 'correct'; used[i] = true; } }
  for(let i=0; i<5; i++){
    if(res[i] === 'correct') continue;
    const fi = ans.findIndex((c, j) => c === gu[i] && !used[j]);
    if(fi >= 0){ res[i] = 'present'; used[fi] = true; }
  }
  return res;
}

function renderWLGuess(guess, ri){
  const result = evaluateWordleGuess(guess, wlAnswer);
  for(let c=0; c<5; c++){
    const cell = document.getElementById(`wl-cell-${ri}-${c}`);
    if(cell){ cell.textContent = guess[c]; cell.className = 'wl-cell ' + result[c]; }
    const btn = document.getElementById('wl-kb-' + guess[c]);
    if(btn){
      if(result[c] === 'correct'){ btn.classList.remove('used-present','used-wrong'); btn.classList.add('used-right'); }
      else if(result[c] === 'present' && !btn.classList.contains('used-right')){ btn.classList.remove('used-wrong'); btn.classList.add('used-present'); }
      else if(result[c] === 'absent' && !btn.classList.contains('used-right') && !btn.classList.contains('used-present')){ btn.classList.add('used-wrong'); }
    }
  }
}

function submitWLGuess(){
  if(wkDeferUntilDict(submitWLGuess, arguments)) return;
  if(wlGameOver) return;
  const guess = wlCurrentGuess.trim().toUpperCase();
  const msg = document.getElementById('wl-msg');
  if(guess.length !== 5){ msg.textContent = 'Need 5 letters!'; return; }
  if(!DICT_SET.has(guess.toLowerCase())){ msg.textContent = `"${guess}" isn't in the word list`; return; }
  renderWLGuess(guess, wlGuesses.length);
  wlGuesses.push(guess);
  wlCurrentGuess = '';
  if(!wlPractice){
    localStorage.setItem('wk-daily-wl-' + todayKey(), JSON.stringify({guesses: wlGuesses}));
  }
  if(guess === wlAnswer){
    wlGameOver = true;
    msg.textContent = `Brilliant! Solved in ${wlGuesses.length}/6 🎉`;
    if(!wlPractice) saveWLStats(true);
  } else if(wlGuesses.length >= 6){
    wlGameOver = true;
    msg.textContent = `The word was ${wlAnswer}. Try Practice Mode for another round!`;
    if(!wlPractice) saveWLStats(false);
  } else {
    msg.textContent = `${6 - wlGuesses.length} tries remaining`;
  }
}

function saveWLStats(won){
  try {
    const stats = JSON.parse(localStorage.getItem('wl-stats') || '{"streak":0,"played":0,"lastDate":""}');
    const tk = todayKey();
    if(stats.lastDate === tk) return;
    stats.played++;
    stats.streak = won ? stats.streak + 1 : 0;
    stats.lastDate = tk;
    localStorage.setItem('wl-stats', JSON.stringify(stats));
    updateWLStats();
  } catch(e){}
}

function updateWLStats(){
  try {
    const stats = JSON.parse(localStorage.getItem('wl-stats') || '{"streak":0,"played":0}');
    const sEl = document.getElementById('wl-streak-n'), pEl = document.getElementById('wl-played-n');
    if(sEl) sEl.textContent = stats.streak;
    if(pEl) pEl.textContent = stats.played;
  } catch(e){}
}

function wlShare(){
  if(!wlGuesses.length){ wkToast('Make at least one guess before sharing!'); return; }
  const solved = wlGuesses.includes(wlAnswer);
  const score = solved ? `${wlGuesses.length}/6` : 'X/6';
  const grid = wlGuesses.map(g => evaluateWordleGuess(g, wlAnswer).map(s => s==='correct'?'🟩':s==='present'?'🟨':'⬛').join('')).join('\n');
  const text = `WordKit ${wlPractice?'Practice':'Daily'} Word ${score}\n\n${grid}\n\nhttps://wordkitapp.com/wordleplay-tool`;
  navigator.clipboard.writeText(text).then(()=>wkToast('Emoji grid copied to clipboard!')).catch(()=>{});
}

/* ═══════════════════════════════════════════
   9. SPELLING BEE SOLVER
═══════════════════════════════════════════ */
function doSpellingBee(){
  if(wkDeferUntilDict(doSpellingBee, arguments)) return;
  const allEl = document.getElementById('bee-all'), cenEl = document.getElementById('bee-center');
  if(!allEl || !cenEl) return;
  const allRaw = allEl.value.trim().toUpperCase().replace(/[^A-Z]/g, '');
  const center = (cenEl.value.trim().toUpperCase().replace(/[^A-Z]/g, '')[0]) || '';
  const letters = new Set(allRaw.split(''));
  if(letters.size < 4 || !center){ wkToast('Enter your honeycomb letters and center letter'); return; }
  if(!letters.has(center)){ wkToast(`Center letter "${center}" must be included in the 7 letters`); return; }

  const valid = TOURNAMENT_WORDS.filter(w => {
    if(w.length < 4) return false;
    const wU = w.toUpperCase();
    if(!wU.includes(center)) return false;
    for(let i=0; i<wU.length; i++) if(!letters.has(wU[i])) return false;
    return true;
  });

  const scored = valid.map(w => {
    const wU = w.toUpperCase();
    const pangram = letters.size === 7 && new Set(wU.split('')).size === 7;
    const pts = (wU.length === 4 ? 1 : wU.length) + (pangram ? 7 : 0);
    return {w, pts, pangram};
  }).sort((a,b) => (b.pangram - a.pangram) || b.pts - a.pts || a.w.localeCompare(b.w));

  const container = document.getElementById('bee-results');
  if(!scored.length){
    container.innerHTML = '<div class="empty-state"><span class="empty-icon">🐝</span>No 4+ letter words found with that letter set.</div>';
    return;
  }
  const pangrams = scored.filter(x => x.pangram), regular = scored.filter(x => !x.pangram);
  const totalPts = scored.reduce((s,x)=>s+x.pts, 0);
  const geniusPts = Math.round(totalPts * 0.70);
  let html = `<div class="results-header"><div class="results-label">${scored.length} valid words · Genius threshold ≈ ${geniusPts} pts</div><div class="results-count">${totalPts} max pts</div></div>`;
  if(pangrams.length){
    html += `<div class="word-group" style="margin-bottom:1.1rem"><div class="wg-label" style="color:var(--accent)">★ Pangrams (${pangrams.length})</div><div class="word-chips">${pangrams.map(x=>`<button type="button" class="word-chip highlight" onclick="copyWord('${x.w.toUpperCase()}')">${x.w.toUpperCase()} +${x.pts}</button>`).join('')}</div></div>`;
  }
  const byLen = {}; regular.forEach(x => { (byLen[x.w.length] || (byLen[x.w.length] = [])).push(x); });
  Object.keys(byLen).map(Number).sort((a,b)=>b-a).forEach(l => {
    html += `<div class="word-group" style="margin-bottom:.85rem"><div class="wg-label">${l} letters (${byLen[l].length})</div><div class="word-chips">${byLen[l].slice(0,100).map(x=>`<button type="button" class="word-chip" onclick="copyWord('${x.w.toUpperCase()}')">${x.w.toUpperCase()}</button>`).join('')}</div></div>`;
  });
  container.innerHTML = html;
}

/* ═══════════════════════════════════════════
   10. SCRABBLE WORD FINDER (BLANK-AWARE + BINGO BONUS)
═══════════════════════════════════════════ */
function doScrabble(){
  if(wkDeferUntilDict(doScrabble, arguments)) return;
  const rackEl = document.getElementById('scr-rack');
  if(!rackEl) return;
  const rack = rackEl.value.trim().toUpperCase().replace(/[^A-Z?]/g, '');
  const twoOnly = document.getElementById('scr-2letter') && document.getElementById('scr-2letter').checked;
  const highFirst = !document.getElementById('scr-highscore') || document.getElementById('scr-highscore').checked;
  const container = document.getElementById('scr-results');

  if(!rack && !twoOnly){
    container.innerHTML = '<div class="empty-state"><span class="empty-icon">S</span>Enter up to 10 rack tiles (use ? for blank) to rank plays</div>';
    return;
  }
  let valid;
  if(twoOnly && !rack){
    valid = TOURNAMENT_WORDS.filter(w => w.length === 2).map(w => ({w, ...scrabblePlayInfo(w, '')}));
  } else if(twoOnly){
    valid = TOURNAMENT_WORDS.filter(w => w.length === 2 && canMakeWord(w, rack)).map(w => ({w, ...scrabblePlayInfo(w, rack)}));
  } else {
    valid = TOURNAMENT_WORDS.filter(w => w.length >= 2 && w.length <= rack.length && canMakeWord(w, rack)).map(w => ({w, ...scrabblePlayInfo(w, rack)}));
  }
  valid.sort((a,b) => highFirst ? (b.pts - a.pts || b.w.length - a.w.length || a.w.localeCompare(b.w)) : (b.w.length - a.w.length || b.pts - a.pts || a.w.localeCompare(b.w)));

  if(!valid.length){
    container.innerHTML = '<div class="empty-state"><span class="empty-icon">∅</span>No legal Scrabble plays match those tiles.</div>';
    return;
  }
  const top = valid.slice(0, 90);
  let html = `<div class="results-header"><div class="results-label">${valid.length} tournament-valid plays (ENABLE list + official 2-letter words · blank tiles = 0 pts · 7-tile Bingo = +50)</div><div class="results-count">Sorted by ${highFirst?'highest score':'length'}</div></div>`;
  if(highFirst){
    html += `<div class="word-chips">${top.map(x => `<button type="button" class="word-chip${x.bingo?' highlight':''}" onclick="copyWord('${x.w.toUpperCase()}')" title="${x.pts} pts${x.bingo?' (includes +50 Bingo!)':''}">${x.w.toUpperCase()} <span style="font-size:10.5px;opacity:.7">${x.pts}</span></button>`).join('')}</div>`;
  } else {
    const byLen = {}; top.forEach(x => { (byLen[x.w.length] || (byLen[x.w.length] = [])).push(x); });
    html += '<div class="word-groups">' + Object.keys(byLen).map(Number).sort((a,b)=>b-a).map(l => `<div class="word-group"><div class="wg-label">${l} letters</div><div class="word-chips">${byLen[l].map(x=>`<button type="button" class="word-chip${x.bingo?' highlight':''}" onclick="copyWord('${x.w.toUpperCase()}')">${x.w.toUpperCase()} <span style="font-size:10.5px;opacity:.7">${x.pts}</span></button>`).join('')}</div></div>`).join('') + '</div>';
  }
  container.innerHTML = html;
}

/* ═══════════════════════════════════════════
   11. WORD LADDER (UNBOUNDED BFS SHORTEST PATH)
═══════════════════════════════════════════ */
const LADDER_PUZZLES = [['CAT','DOG'],['COLD','WARM'],['LOVE','HATE'],['LEAD','GOLD'],['HEAD','TAIL'],['DAWN','DUSK'],['SHIP','DOCK'],['SLOW','FAST']];
let ladderChain = [], ladderTarget = '';

function bfsLadder(start, target){
  start = start.toLowerCase(); target = target.toLowerCase();
  if(start.length !== target.length) return null;
  const len = start.length;
  const wordSet = new Set(DICT.filter(w => w.length === len));
  if(!wordSet.has(start) || !wordSet.has(target)) return null;
  const q = [[start]], visited = new Set([start]);
  let head = 0;
  while(head < q.length && head < 8000){
    const path = q[head++];
    const cur = path[path.length - 1];
    if(cur === target) return path.map(w => w.toUpperCase());
    for(let i=0; i<len; i++){
      for(let c=97; c<=122; c++){
        const ch = String.fromCharCode(c);
        if(ch === cur[i]) continue;
        const next = cur.slice(0,i) + ch + cur.slice(i+1);
        if(!visited.has(next) && wordSet.has(next)){
          visited.add(next);
          q.push([...path, next]);
        }
      }
    }
  }
  return null;
}

function solveWordLadder(){
  if(wkDeferUntilDict(solveWordLadder, arguments)) return;
  const sEl = document.getElementById('wl-start'), tEl = document.getElementById('wl-target');
  if(!sEl || !tEl) return;
  const s = sEl.value.trim().toUpperCase().replace(/[^A-Z]/g, '');
  const t = tEl.value.trim().toUpperCase().replace(/[^A-Z]/g, '');
  if(!s || !t){ wkToast('Enter both start and target words'); return; }
  if(s.length !== t.length){ wkToast('Start and target words must have the same length!'); return; }
  const container = document.getElementById('wl-ladder-results');
  const path = bfsLadder(s, t);
  if(!path){
    container.innerHTML = `<div class="empty-state"><span class="empty-icon">∅</span>No valid single-letter dictionary bridge found between <strong>${s}</strong> and <strong>${t}</strong>.</div>`;
    return;
  }
  let html = `<div class="results-header"><div class="results-label">Shortest path: ${path.length - 1} steps</div><div class="results-count">${path.length} words</div></div>`;
  html += `<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:.85rem 0 1.1rem">` +
    path.map((w, i) => {
      const prev = i > 0 ? path[i-1] : w;
      const styled = w.split('').map((ch, idx) => (i>0 && ch!==prev[idx]) ? `<span style="color:var(--accent);text-decoration:underline">${ch}</span>` : ch).join('');
      return `<span class="word-chip" style="cursor:default">${styled}</span>${i < path.length-1 ? '<span style="color:var(--ink3)">→</span>' : ''}`;
    }).join('') + `</div>`;
  container.innerHTML = html;

  ladderTarget = t; ladderChain = [s];
  renderLadderPlay();
  const playArea = document.getElementById('wl-play-area');
  if(playArea) playArea.style.display = 'block';
}

function renderLadderPlay(){
  const el = document.getElementById('wl-play-chain');
  if(!el) return;
  el.innerHTML = ladderChain.map((w, i) => {
    const done = w === ladderTarget;
    return `<div style="display:flex;align-items:center;gap:10px;padding:6px 10px;border-radius:6px;background:var(--surface2);border:1px solid ${done?'var(--ok)':'var(--border)'}"><span style="font-family:var(--font-mono);font-size:15px;font-weight:700;color:${done?'var(--ok)':'var(--ink)'}">${w}</span><span style="font-size:11px;color:var(--ink3)">${i===0?'start':done?'🎉 target reached!':'step '+i}</span></div>`;
  }).join('');
}

function submitLadderStep(){
  if(wkDeferUntilDict(submitLadderStep, arguments)) return;
  const inpEl = document.getElementById('wl-play-input');
  const msg = document.getElementById('wl-play-msg');
  if(!inpEl || !ladderChain.length) return;
  const inp = inpEl.value.trim().toUpperCase().replace(/[^A-Z]/g, '');
  const cur = ladderChain[ladderChain.length - 1];
  if(inp.length !== cur.length){ msg.textContent = `Must be ${cur.length} letters`; return; }
  const diffs = inp.split('').filter((c,i) => c !== cur[i]).length;
  if(diffs !== 1){ msg.textContent = 'Change exactly 1 letter per step!'; return; }
  if(!DICT_SET.has(inp.toLowerCase())){ msg.textContent = `${inp} is not in dictionary`; return; }
  if(ladderChain.includes(inp)){ msg.textContent = `Already used ${inp}`; return; }
  ladderChain.push(inp);
  inpEl.value = '';
  msg.textContent = inp === ladderTarget ? `Solved in ${ladderChain.length-1} steps! 🎉` : '';
  renderLadderPlay();
}
function setLadder(s, t){ document.getElementById('wl-start').value = s; document.getElementById('wl-target').value = t; solveWordLadder(); }
function randomWordLadder(){ const p = LADDER_PUZZLES[Math.floor(Math.random()*LADDER_PUZZLES.length)]; setLadder(p[0], p[1]); }

/* ═══════════════════════════════════════════
   12. RANDOM WORD GENERATOR
═══════════════════════════════════════════ */
let lastRandomWords = [];
function generateRandomWords(){
  if(wkDeferUntilDict(generateRandomWords, arguments)) return;
  const cntEl = document.getElementById('rw-count');
  if(!cntEl) return;
  const count = Math.min(Math.max(parseInt(cntEl.value,10)||10, 1), 50);
  const minL = parseInt(document.getElementById('rw-min').value,10) || 4;
  const maxL = parseInt(document.getElementById('rw-max').value,10) || 8;
  const starts = (document.getElementById('rw-starts').value || '').trim().toLowerCase();
  const type = document.getElementById('rw-type').value;

  let pool = DICT.filter(w => {
    if(type === 'short' && (w.length < 2 || w.length > 4)) return false;
    if(type === 'medium' && (w.length < 5 || w.length > 7)) return false;
    if(type === 'long' && w.length < 8) return false;
    if(type === 'any' && (w.length < minL || w.length > maxL)) return false;
    if(starts && !w.startsWith(starts)) return false;
    return true;
  });
  if(type === 'highscore') pool = pool.filter(w => scrabbleScore(w) >= 16);
  if(!pool.length){
    document.getElementById('rw-results').innerHTML = '<div class="empty-state"><span class="empty-icon">∅</span>No words match those filters — widen min/max length.</div>';
    return;
  }
  /* Fisher-Yates partial sample */
  const copy = [...pool];
  const out = [];
  const take = Math.min(count, copy.length);
  for(let i=0; i<take; i++){
    const j = i + Math.floor(Math.random() * (copy.length - i));
    const tmp = copy[i]; copy[i] = copy[j]; copy[j] = tmp;
    out.push(copy[i]);
  }
  lastRandomWords = out;
  document.getElementById('rw-results').innerHTML = `<div class="results-header"><div class="results-label">${out.length} random words</div><div class="results-count">click any chip to copy</div></div>
    <div class="word-chips">${out.map(w => `<button type="button" class="word-chip" onclick="copyWord('${w.toUpperCase()}')" title="${scrabbleScore(w)} Scrabble pts">${w.toUpperCase()}</button>`).join('')}</div>`;
}
function copyRandomWords(){
  if(!lastRandomWords.length) return;
  navigator.clipboard.writeText(lastRandomWords.map(w=>w.toUpperCase()).join(', ')).then(()=>wkToast(`Copied all ${lastRandomWords.length} words!`)).catch(()=>{});
}
function setRWPreset(count, min, max, starts, type){
  document.getElementById('rw-count').value = count;
  document.getElementById('rw-min').value = min;
  document.getElementById('rw-max').value = max;
  document.getElementById('rw-starts').value = starts;
  document.getElementById('rw-type').value = type;
  generateRandomWords();
}

/* ═══════════════════════════════════════════
   HOME DAILY WORD & CHALLENGE
═══════════════════════════════════════════ */
const WOTD_LIST = [
  {w:'EPHEMERAL',pos:'adjective',def:'Lasting for a remarkably brief time; fleeting and transitory.',ex:'"The desert wildflowers are ephemeral, blooming for just a few days after rain."'},
  {w:'SERENDIPITY',pos:'noun',def:'The fortunate discovery of valuable or agreeable things not actively sought.',ex:'"Finding the out-of-print novel in a tiny station bookshop was pure serendipity."'},
  {w:'ELOQUENT',pos:'adjective',def:'Fluid, vivid, and persuasive in speaking or writing.',ex:'"Her eloquent closing argument held the entire courtroom silent."'},
  {w:'MELANCHOLY',pos:'noun · adjective',def:'A gentle, reflective sadness without a single sharp cause.',ex:'"Autumn dusk carries a quiet, golden melancholy."'},
  {w:'RESILIENT',pos:'adjective',def:'Able to rebound quickly in form or spirit after adversity.',ex:'"Coastal mangroves are astonishingly resilient against storm surges."'},
  {w:'LABYRINTH',pos:'noun',def:'An intricate, winding network of passages difficult to navigate.',ex:'"Venice unfolds as a sunlit labyrinth of canals and footbridges."'},
  {w:'ENIGMATIC',pos:'adjective',def:'Mysterious and open to multiple interpretations.',ex:'"The inscription ended with an enigmatic three-word riddle."'},
  {w:'AUDACIOUS',pos:'adjective',def:'Showing fearless originality and willingness to take bold risks.',ex:'"Using all seven tiles across two triple-word squares was an audacious opening move."'}
];

const WK_CHALLENGES = [
  {q:'Which of these words is an exact 6-letter anagram of "LISTEN"?',opts:['SILENT','ENLIST','TINSEL','All three!'],ans:3,exp:'AEILNST (no A: EILNST) forms LISTEN, SILENT, ENLIST, TINSEL, and INLETS!'},
  {q:'How many official 2-letter words are legal in North American Tournament Scrabble (NWL)?',opts:['52 words','107 words','142 words','84 words'],ans:1,exp:'There are 107 valid 2-letter words in NWL/TWL—knowing them is the #1 Scrabble score booster.'},
  {q:'Which valid word contains all five vowels A, E, I, O, U in alphabetical order?',opts:['EQUATIONS','FACETIOUS','EDUCATION','DIALOGUES'],ans:1,exp:'F-A-C-E-T-I-O-U-S (and ABSTEMIOUS) places A, E, I, O, U in strict alphabetical sequence.'},
  {q:'In Scrabble, how many bonus points do you earn for playing all 7 rack tiles ("Bingo")?',opts:['+25 points','+35 points','+50 points','Double word'],ans:2,exp:'Playing all 7 tiles on one turn earns a flat +50 bonus on top of all letter and board multipliers.'},
  {q:'Which Q-without-U word means a traditional underground aqueduct?',opts:['QOPH','QANAT','QINTAR','TRANQ'],ans:1,exp:'QANAT (14 pts base) is a classic Scrabble Q-dump meaning an ancient gently sloping underground water channel.'}
];

function initHomeDaily(){
  const idx = Math.floor(Date.now() / 86400000);
  const w = WOTD_LIST[idx % WOTD_LIST.length];
  ['wotd-word','ht-wotd-word'].forEach(id => { const el=document.getElementById(id); if(el) el.textContent = w.w; });
  ['wotd-pos','ht-wotd-pos'].forEach(id => { const el=document.getElementById(id); if(el) el.textContent = w.pos; });
  ['wotd-def','ht-wotd-def'].forEach(id => { const el=document.getElementById(id); if(el) el.textContent = w.def; });
  const ex = document.getElementById('wotd-ex'); if(ex) ex.textContent = w.ex;

  const di = idx % WK_CHALLENGES.length;
  const c = WK_CHALLENGES[di];
  const saved = localStorage.getItem('wk-daily-' + di);
  [['wk-daily-q','wk-daily-opts'],['ht-wk-daily-q','ht-wk-daily-opts']].forEach(([qid, oid]) => {
    const qEl = document.getElementById(qid), oEl = document.getElementById(oid);
    if(!qEl || !oEl) return;
    qEl.textContent = c.q;
    if(saved !== null){
      const ch = parseInt(saved, 10);
      oEl.innerHTML = c.opts.map((o,i) => `<div style="padding:7px 10px;border-radius:8px;font-size:12.5px;font-weight:700;border:1px solid ${i===c.ans?'var(--ok)':i===ch?'var(--accent3)':'var(--border)'};color:${i===c.ans?'var(--ok)':i===ch?'var(--accent3)':'var(--ink2)'};background:var(--surface2)">${o}${i===c.ans?' ✓':i===ch?' ✗':''}</div>`).join('') +
        `<div style="font-size:12px;color:var(--ink2);margin-top:.4rem;padding:.55rem .75rem;background:var(--bg);border-radius:8px;border:1px solid var(--border)">${c.exp}</div>`;
    } else {
      oEl.innerHTML = c.opts.map((o,i) => `<button type="button" onclick="answerWKDaily(${di},${i})" class="wk-btn-outline" style="text-align:left;width:100%;padding:7px 11px;font-size:12.5px">${o}</button>`).join('');
    }
  });
}
function answerWKDaily(di, chosen){ localStorage.setItem('wk-daily-' + di, chosen); initHomeDaily(); }

function initWKHomeTabs(){
  const bar = document.getElementById('wk-home-tabs');
  if(!bar) return;
  bar.addEventListener('click', e => {
    const btn = e.target.closest('.wk-tab');
    if(!btn) return;
    document.querySelectorAll('#wk-home-tabs .wk-tab').forEach(b => b.classList.remove('on'));
    btn.classList.add('on');
    ['wk-ht-tools','wk-ht-games','wk-ht-daily','wk-ht-lists'].forEach(id => {
      const el = document.getElementById(id);
      if(el) el.style.display = id === btn.dataset.wt ? 'grid' : 'none';
    });
  });
}

/* ── KEYBOARD LISTENERS FOR ACTIVE GAME PAGES ── */
document.addEventListener('keydown', e => {
  const tool = document.body.dataset.toolId;
  if(e.target && ['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName) && e.target.id !== 'cw-mobile-input') return;

  if(tool === 'crossword' && cwPuzzle && cwActiveCell){
    if(e.key === 'Tab'){ e.preventDefault(); cwMoveNextWord(); }
    else if(e.key === 'ArrowRight'){ e.preventDefault(); cwActiveDir='across'; const nc=cwActiveCell.c+1; if(nc<cwPuzzle.size&&cwPuzzle.rows[cwActiveCell.r][nc]!=='#'){cwActiveCell.c=nc; highlightCWWord();} }
    else if(e.key === 'ArrowLeft'){ e.preventDefault(); cwActiveDir='across'; const nc=cwActiveCell.c-1; if(nc>=0&&cwPuzzle.rows[cwActiveCell.r][nc]!=='#'){cwActiveCell.c=nc; highlightCWWord();} }
    else if(e.key === 'ArrowDown'){ e.preventDefault(); cwActiveDir='down'; const nr=cwActiveCell.r+1; if(nr<cwPuzzle.size&&cwPuzzle.rows[nr][cwActiveCell.c]!=='#'){cwActiveCell.r=nr; highlightCWWord();} }
    else if(e.key === 'ArrowUp'){ e.preventDefault(); cwActiveDir='down'; const nr=cwActiveCell.r-1; if(nr>=0&&cwPuzzle.rows[nr][cwActiveCell.c]!=='#'){cwActiveCell.r=nr; highlightCWWord();} }
    else if(e.key === 'Backspace'){ e.preventDefault(); cwBackspace(); }
    else if(/^[a-zA-Z]$/.test(e.key) && !e.metaKey && !e.ctrlKey){ e.preventDefault(); cwTypeKey(e.key.toUpperCase()); }
  } else if(tool === 'wordleplay' && !wlGameOver){
    if(e.key === 'Enter'){ e.preventDefault(); handleWLKey('ENTER'); }
    else if(e.key === 'Backspace'){ e.preventDefault(); handleWLKey('BACKSPACE'); }
    else if(/^[a-zA-Z]$/.test(e.key) && !e.metaKey && !e.ctrlKey){ handleWLKey(e.key.toUpperCase()); }
  } else if(tool === 'hangman' && hmActive){
    if(/^[a-zA-Z]$/.test(e.key) && !e.metaKey && !e.ctrlKey) hmGuess(e.key.toUpperCase());
  }
});

/* ── BOOT PER PAGE ── */
(function bootWK(){
  wkLoadDict();
  initWKTheme();
  initWKStreak();
  const tool = document.body.dataset.toolId;
  if(tool) addWKHistory(tool);
  renderWKHistory();
  wkRenderPers();
  initHomeDaily();
  initWKHomeTabs();

  const params = new URLSearchParams(window.location.search);
  const q = params.get('q') || params.get('word') || '';

  /* Bind mobile crossword hidden input */
  const cwMob = document.getElementById('cw-mobile-input');
  if(cwMob){
    cwMob.addEventListener('input', e => {
      const val = (e.target.value || '').replace(/[^a-zA-Z]/g, '');
      if(val){ cwTypeKey(val.slice(-1).toUpperCase()); e.target.value = ''; }
    });
  }

  /* Bind Enter key on solver inputs */
  const bindEnter = (id, fn) => {
    const el = document.getElementById(id);
    if(el) el.addEventListener('keydown', e => { if(e.key === 'Enter'){ e.preventDefault(); fn(); } });
  };
  bindEnter('unscramble-input', doUnscramble);
  bindEnter('anagram-input', doAnagram);
  bindEnter('rhyme-input', doRhyme);
  bindEnter('wordle-guess-input', addWordleGuess);
  bindEnter('wordle-excluded', solveWordle);
  bindEnter('bee-all', doSpellingBee);
  bindEnter('bee-center', doSpellingBee);
  bindEnter('scr-rack', doScrabble);
  bindEnter('wl-start', solveWordLadder);
  bindEnter('wl-target', solveWordLadder);
  bindEnter('wl-play-input', submitLadderStep);

  /* Initialize active tool with sensible defaults or URL query params */
  if(tool === 'unscramble'){
    document.getElementById('unscramble-input').value = q || 'AELRST';
    doUnscramble();
  } else if(tool === 'anagram'){
    document.getElementById('anagram-input').value = q || 'LISTEN';
    doAnagram();
  } else if(tool === 'rhyme'){
    document.getElementById('rhyme-input').value = q || 'night';
    doRhyme();
  } else if(tool === 'wordle'){
    renderWordleGuesses();
  } else if(tool === 'crossword'){
    newCrossword(false);
  } else if(tool === 'wordsearch'){
    newWordSearch();
  } else if(tool === 'hangman'){
    newHangman();
  } else if(tool === 'wordleplay'){
    initWordlePlay(false);
  } else if(tool === 'spellingbee'){
    document.getElementById('bee-all').value = params.get('letters') || 'AEILNRT';
    document.getElementById('bee-center').value = params.get('center') || 'R';
    doSpellingBee();
  } else if(tool === 'scrabble'){
    document.getElementById('scr-rack').value = q || 'QUARTZ?';
    doScrabble();
  } else if(tool === 'wordladder'){
    document.getElementById('wl-start').value = params.get('start') || 'COLD';
    document.getElementById('wl-target').value = params.get('end') || 'WARM';
    solveWordLadder();
  } else if(tool === 'random'){
    generateRandomWords();
  }
})();
