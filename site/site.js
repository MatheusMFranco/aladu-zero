(() => {
  'use strict';
  const node = document.getElementById('site-data');
  if (!node) return;
  const S = JSON.parse(node.textContent);
  const page = document.body.dataset.page;
  const CACHE = 10 * 60 * 1000;

  const fmtDate = (iso) => {
    try {
      return new Intl.DateTimeFormat(S.lang, { year: 'numeric', month: 'long', day: 'numeric' }).format(new Date(iso));
    } catch (e) {
      return iso.slice(0, 10);
    }
  };

  const el = (tag, attrs, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === 'class') n.className = v;
      else n.setAttribute(k, v);
    }
    for (const k of kids) n.append(k);
    return n;
  };

  async function getJSON(url, key) {
    try {
      const hit = JSON.parse(sessionStorage.getItem(key) || 'null');
      if (hit && Date.now() - hit.at < CACHE) return hit.data;
    } catch (e) {
      sessionStorage.removeItem(key);
    }
    const res = await fetch(url, { headers: { Accept: 'application/vnd.github+json' } });
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(String(res.status));
    const data = await res.json();
    try {
      sessionStorage.setItem(key, JSON.stringify({ at: Date.now(), data }));
    } catch (e) {
      return data;
    }
    return data;
  }

  const select = document.getElementById('lang-select');
  if (select) {
    select.addEventListener('change', () => {
      try {
        localStorage.setItem('aladu-lang', select.selectedOptions[0].getAttribute('lang'));
      } catch (e) {
        select.blur();
      }
      const r = select.getBoundingClientRect();
      const form = document.body.dataset.form;
      if (window.aladuWarp && window.aladuWarp(select.value, form, r.left + r.width / 2, r.top + r.height / 2)) return;
      window.location.assign(select.value);
    });
    window.addEventListener('pageshow', () => {
      select.selectedIndex = Array.from(select.options).findIndex((o) => o.defaultSelected);
    });
  }

  function suggestLanguage() {
    let chosen = null;
    try {
      chosen = localStorage.getItem('aladu-lang');
    } catch (e) {
      return;
    }
    if (chosen) return;
    const want = (navigator.languages || [navigator.language || '']).map((l) => l.toLowerCase());
    const pick = () => {
      for (const w of want) {
        const exact = S.alts.find((a) => a.h.toLowerCase() === w);
        if (exact) return exact;
        const base = w.split('-')[0];
        if (base === 'pt' && w !== 'pt-pt') return S.alts.find((a) => a.h === 'pt-BR');
        if (base === 'es' && w !== 'es-es') return S.alts.find((a) => a.h === 'es-419');
        if (base === 'zh') return S.alts.find((a) => a.h === (/(tw|hk|mo|hant)/.test(w) ? 'zh-TW' : 'zh-CN'));
        if (base === 'nb' || base === 'nn' || base === 'no') return S.alts.find((a) => a.h === 'nb');
        const near = S.alts.find((a) => a.h.toLowerCase().split('-')[0] === base);
        if (near) return near;
      }
      return null;
    };
    const best = pick();
    if (!best || best.h === S.lang) return;
    const remember = () => {
      try {
        localStorage.setItem('aladu-lang', S.lang);
      } catch (e) {
        bar.remove();
      }
    };
    const link = el('a', { href: best.u, lang: best.h }, best.r);
    link.addEventListener('click', () => {
      try {
        localStorage.setItem('aladu-lang', best.h);
      } catch (e) {
        link.blur();
      }
    });
    const close = el('button', { type: 'button', 'aria-label': S.close }, '×');
    const bar = el('div', { class: 'langbar', role: 'region', 'aria-label': S.close, lang: best.h }, link, close);
    close.addEventListener('click', () => {
      remember();
      bar.remove();
    });
    document.body.append(bar);
  }

  async function releases() {
    const ver = document.getElementById('rel-version');
    const date = document.getElementById('rel-date');
    const status = document.getElementById('rel-status');
    const notes = document.getElementById('rel-notes');
    try {
      const rel = await getJSON(S.api + '/releases/latest', 'aladu-release');
      if (!rel) {
        status.textContent = S.dl.none;
        status.hidden = false;
        ver.parentElement.hidden = true;
        notes.parentElement.hidden = true;
        return;
      }
      status.hidden = true;
      ver.parentElement.hidden = false;
      notes.parentElement.hidden = false;
      ver.textContent = rel.tag_name.replace(/^v/i, '');
      date.textContent = S.dl.released.replace('{date}', fmtDate(rel.published_at));
      notes.href = rel.html_url;
      for (const a of rel.assets || []) {
        const m = a.name.match(/-(NTSC|PAL-M|PAL|PAL60|PAL-N|SECAM)\.zip$/);
        if (!m) continue;
        const btn = document.querySelector('.dl[data-tv="' + m[1] + '"]');
        if (!btn) continue;
        btn.href = a.browser_download_url;
        btn.setAttribute('download', '');
        btn.append(' ', el('small', {}, Math.max(1, Math.round(a.size / 1024)) + ' KB'));
      }
    } catch (e) {
      status.textContent = S.dl.error;
      status.hidden = false;
    }
  }

  async function issues() {
    const box = document.getElementById('issues');
    if (!box) return;
    try {
      const list = await getJSON(S.api + '/issues?state=all&per_page=40&sort=updated', 'aladu-issues');
      const items = (list || []).filter((i) => !i.pull_request).slice(0, 25);
      box.textContent = '';
      if (!items.length) {
        box.append(el('p', { class: 'muted' }, S.issues.none));
        return;
      }
      for (const i of items) {
        const state = i.state === 'open' ? 'open' : 'closed';
        const title = el('a', { href: i.html_url }, i.title);
        const meta = el('small', {}, '#' + i.number + ' · ' + S.issues.updated.replace('{date}', fmtDate(i.updated_at)));
        for (const l of i.labels || []) {
          const c = /^[0-9a-f]{6}$/i.test(l.color) ? l.color : '666666';
          const lum = parseInt(c.slice(0, 2), 16) * 0.299 + parseInt(c.slice(2, 4), 16) * 0.587 + parseInt(c.slice(4, 6), 16) * 0.114;
          meta.append(el('span', { class: 'label', style: 'background:#' + c + ';color:' + (lum > 140 ? '#111' : '#fff') }, l.name));
        }
        box.append(el('div', { class: 'issue' }, el('span', { class: 'state state-' + state }, S.issues[state]), title, meta));
      }
    } catch (e) {
      box.textContent = '';
      box.append(el('p', { class: 'muted' }, S.issues.error));
    }
  }

  function bugForm() {
    const form = document.getElementById('bug-form');
    if (!form) return;
    getJSON(S.api + '/releases/latest', 'aladu-release').then((rel) => {
      const input = form.elements.version;
      if (rel && input && input.value === S.version) input.value = rel.tag_name.replace(/^v/i, '');
    }).catch(() => form.elements.version);
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const f = form.elements;
      const q = new URLSearchParams({ template: 'bug_report.yml', labels: 'bug', title: '[Bug]: ' + f.title.value.trim() });
      for (const k of ['what-happened', 'steps', 'version', 'tv', 'platform']) {
        const v = (f[k].value || '').trim();
        if (v) q.set(k, v);
      }
      const url = S.repo + '/issues/new?' + q.toString();
      const w = window.open(url, '_blank');
      if (w) w.opener = null;
      else window.location.assign(url);
    });
  }

  function clips() {
    const btn = document.getElementById('moves-toggle');
    if (!btn) return;
    const all = document.querySelectorAll('.clip');
    let still = false;
    const freeze = (img) => {
      if (!still || img.hidden || !img.complete || !img.naturalWidth) return;
      const c = el('canvas', { class: 'clip', width: img.naturalWidth, height: img.naturalHeight, 'aria-hidden': 'true' });
      c.getContext('2d').drawImage(img, 0, 0);
      img.after(c);
      img.hidden = true;
    };
    const set = (v) => {
      still = v;
      btn.textContent = v ? btn.dataset.play : btn.dataset.pause;
      for (const img of all) {
        if (v) {
          freeze(img);
        } else if (img.hidden) {
          img.nextElementSibling.remove();
          img.hidden = false;
        }
      }
      try {
        localStorage.setItem('aladu-clips', v ? 'still' : 'play');
      } catch (e) {
        btn.blur();
      }
    };
    for (const img of all) img.addEventListener('load', () => freeze(img));
    btn.addEventListener('click', () => set(!still));
    btn.parentElement.hidden = false;
    let saved = null;
    try {
      saved = localStorage.getItem('aladu-clips');
    } catch (e) {
      saved = null;
    }
    if (saved === 'still') set(true);
  }

  const menu = document.getElementById('menu');
  if (menu) {
    document.addEventListener('click', (e) => {
      if (menu.open && !menu.contains(e.target)) menu.open = false;
    });
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape' || !menu.open) return;
      menu.open = false;
      menu.querySelector('summary').focus();
    });
  }

  const first = document.documentElement.classList;
  const run = document.getElementById('run');
  if (run && first.contains('first')) {
    const stage = document.getElementById('stage');
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const check = () => {
      const ready = !window.Phaser || !stage || stage.classList.contains('game-on');
      if (performance.now() < 2200 || !ready) {
        setTimeout(check, 60);
        return;
      }
      run.classList.add('out');
      setTimeout(() => first.remove('first'), still ? 0 : 740);
    };
    check();
  }

  const initPage = (name) => {
    if (name === 'download') releases();
    if (name === 'troubleshooting') issues();
    if (name === 'bug') bugForm();
    if (name === 'about') clips();
  };

  window.aladuInit = initPage;

  suggestLanguage();
  initPage(page);
})();
