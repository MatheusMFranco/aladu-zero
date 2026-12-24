const KEY = 'aladu-warp';
const PREF = 'aladu-motion';
const D = window.ALADU;
const root = document.documentElement;
const body = document.body;
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
const coarse = window.matchMedia('(pointer: coarse)');
const TIMES = { full: { out: 1050, go: 880, hold: 1400, in: 1050 }, calm: { out: 560, go: 480, hold: 800, in: 560 } };

const store = (area, key, value) => {
  try {
    if (value === undefined) return area().getItem(key);
    if (value === null) area().removeItem(key);
    else area().setItem(key, value);
  } catch (e) {
    return null;
  }
  return value;
};
const session = () => window.sessionStorage;
const local = () => window.localStorage;
const motion = () => store(local, PREF) || (reduce.matches ? 'calm' : 'full');
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const frame = () => Promise.race([new Promise((done) => requestAnimationFrame(done)), wait(120)]);

function bounds() {
  const w = root.clientWidth;
  const vh = window.innerHeight;
  const topEl = document.querySelector('.top');
  const stageEl = document.getElementById('stage');
  let top = 0;
  if (topEl) top = Math.max(top, Math.round(topEl.getBoundingClientRect().bottom));
  if (stageEl) top = Math.max(top, Math.round(stageEl.getBoundingClientRect().bottom));
  top = Math.max(0, Math.min(vh, top));
  return { top, w, h: Math.max(0, vh - top) };
}

let lib = null;
const three = import('three').then((m) => (lib = m)).catch(() => null);

const COLOR = /(rgba?\([^)]*\)|color\([^)]*\)|#[0-9a-f]{3,8})\s*(-?[\d.]+%)?/gi;

function gradient(g, css, r) {
  const stops = Array.from(css.matchAll(COLOR)).map((m) => [m[1], m[2] ? parseFloat(m[2]) / 100 : null]);
  if (!stops.length) return null;
  const radial = css.startsWith('radial');
  const fill = radial
    ? g.createRadialGradient(r.x + r.w / 2, r.y + r.h / 2, 0, r.x + r.w / 2, r.y + r.h / 2, Math.hypot(r.w, r.h) / 2)
    : g.createLinearGradient(0, r.y, 0, r.y + r.h);
  stops.forEach(([c, at], i) => {
    fill.addColorStop(Math.max(0, Math.min(1, at === null ? i / Math.max(1, stops.length - 1) : at)), c);
  });
  return fill;
}

function paper(g, cs, r) {
  const image = cs.backgroundImage;
  if (image.startsWith('linear') || image.startsWith('radial')) return gradient(g, image, r);
  return /^rgba\(.*, 0\)$/.test(cs.backgroundColor) || cs.backgroundColor === 'transparent' ? null : cs.backgroundColor;
}

function bevel(g, r, c) {
  g.beginPath();
  g.moveTo(r.x + c, r.y);
  g.lineTo(r.x + r.w - c, r.y);
  g.lineTo(r.x + r.w, r.y + c);
  g.lineTo(r.x + r.w, r.y + r.h - c);
  g.lineTo(r.x + r.w - c, r.y + r.h);
  g.lineTo(r.x + c, r.y + r.h);
  g.lineTo(r.x, r.y + r.h - c);
  g.lineTo(r.x, r.y + c);
  g.closePath();
}

function words(g, node, cs, top, h) {
  const text = node.data;
  if (!text.trim()) return;
  const range = document.createRange();
  g.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
  g.fillStyle = cs.color;
  g.direction = cs.direction;
  g.textAlign = 'left';
  g.textBaseline = 'alphabetic';
  const line = g.measureText('x');
  if ('letterSpacing' in g) g.letterSpacing = cs.letterSpacing === 'normal' ? '0px' : cs.letterSpacing;
  const up = cs.textTransform === 'uppercase';
  const put = (from, to) => {
    range.setStart(node, from);
    range.setEnd(node, to);
    const rects = range.getClientRects();
    if (!rects.length) return;
    if (rects.length > 1 && to - from > 1) {
      const half = (from + to) >> 1;
      put(from, half);
      put(half, to);
      return;
    }
    const r = rects[0];
    if (r.bottom < top || r.top > top + h || r.width < 1) return;
    const s = text.slice(from, to);
    g.fillText(up ? s.toLocaleUpperCase(root.lang) : s, r.left, r.top + (r.height + line.fontBoundingBoxAscent - line.fontBoundingBoxDescent) / 2);
  };
  for (const m of text.matchAll(/\S+/g)) put(m.index, m.index + m[0].length);
}

function vector(g, svg, r) {
  const box = svg.viewBox.baseVal;
  if (!box || !box.width) return;
  g.save();
  g.beginPath();
  g.rect(r.x, r.y, r.w, r.h);
  g.clip();
  g.translate(r.x, r.y);
  g.scale(r.w / box.width, r.h / box.height);
  g.translate(-box.x, -box.y);
  for (const n of svg.querySelectorAll('path, circle')) {
    g.fillStyle = getComputedStyle(n).fill;
    if (n.tagName === 'circle') {
      g.beginPath();
      g.arc(n.cx.baseVal.value, n.cy.baseVal.value, n.r.baseVal.value, 0, 7);
      g.fill();
    } else {
      g.fill(new Path2D(n.getAttribute('d')));
    }
  }
  g.restore();
}

function still(w, h, top = 0) {
  const k = Math.min(2, window.devicePixelRatio || 1, Math.sqrt(4e6 / (w * h)));
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(w * k);
  canvas.height = Math.round(h * k);
  const g = canvas.getContext('2d');
  g.scale(canvas.width / w, canvas.height / h);
  g.fillStyle = '#0d070a';
  g.fillRect(0, 0, w, h);
  g.translate(0, -top);
  const late = [];

  const visit = (el, topPass) => {
    if (el.classList.contains('warp') || el.classList.contains('top') || el.id === 'stage' || el.id === 'run' || el.tagName === 'SCRIPT') return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.opacity === '0') return;
    if (!topPass && (cs.position === 'fixed' || cs.position === 'sticky' || Number(cs.zIndex) > 0)) {
      late.push([Number(cs.zIndex) || 0, el]);
      return;
    }
    const q = el.getBoundingClientRect();
    if (q.width && q.height && (q.bottom < top || q.top > top + h || q.right < 0 || q.left > w)) return;
    if (cs.clip !== 'auto' && q.width <= 1) return;
    const r = { x: q.left, y: q.top, w: q.width, h: q.height };
    g.save();
    g.globalAlpha *= Number(cs.opacity);
    const shown = cs.visibility !== 'hidden';
    if (shown && r.w && r.h) {
      const fill = paper(g, cs, r);
      if (fill && !el.classList.contains('frame')) {
        g.fillStyle = fill;
        g.fillRect(r.x, r.y, r.w, r.h);
      }
      for (const [side, x, y, bw, bh] of [
        ['Top', r.x, r.y, r.w, 0], ['Bottom', r.x, r.y + r.h, r.w, 0], ['Left', r.x, r.y, 0, r.h], ['Right', r.x + r.w, r.y, 0, r.h],
      ]) {
        const t = cs['border' + side + 'Style'] === 'none' ? 0 : parseFloat(cs['border' + side + 'Width']);
        if (!t) continue;
        g.fillStyle = cs['border' + side + 'Color'];
        g.fillRect(x - (side === 'Right' ? t : 0), y - (side === 'Bottom' ? t : 0), bw || t, bh || t);
      }
      for (const part of ['::before', '::after']) {
        const ps = getComputedStyle(el, part);
        if (ps.content === 'none' || !ps.clipPath.startsWith('polygon')) continue;
        const d = parseFloat(ps.top) || 0;
        const p = { x: r.x + d, y: r.y + d, w: r.w - 2 * d, h: r.h - 2 * d };
        const ink = paper(g, ps, p);
        if (!ink) continue;
        bevel(g, p, parseFloat(cs.getPropertyValue('--cut')) || 0);
        g.fillStyle = ink;
        g.fill();
      }
    }
    if (shown && el.classList.contains('frame')) {
      g.fillStyle = '#f2c04c';
      for (const x of [r.x, r.x + r.w]) {
        for (const y of [r.y, r.y + r.h]) {
          g.fillRect(x === r.x ? x : x - 20, y === r.y ? y : y - 2, 20, 2);
          g.fillRect(x === r.x ? x : x - 2, y === r.y ? y : y - 20, 2, 20);
        }
      }
    }
    if (cs.overflow !== 'visible' && r.w) {
      g.beginPath();
      g.rect(r.x, r.y, r.w, r.h);
      g.clip();
    }
    if (shown && (el.tagName === 'IMG' ? el.complete && el.naturalWidth : el.tagName === 'CANVAS' && el.width)) {
      g.imageSmoothingEnabled = cs.imageRendering === 'auto';
      const pad = parseFloat(cs.borderLeftWidth) || 0;
      g.drawImage(el, r.x + pad, r.y + pad, r.w - 2 * pad, r.h - 2 * pad);
    } else if (shown && el.tagName === 'svg') {
      vector(g, el, r);
    } else if (el.tagName === 'SELECT') {
      const o = el.selectedOptions[0];
      const rtl = cs.direction === 'rtl';
      g.font = cs.fontSize + ' ' + cs.fontFamily;
      g.fillStyle = cs.color;
      g.textBaseline = 'middle';
      g.textAlign = rtl ? 'right' : 'left';
      if (o) g.fillText(o.text, rtl ? r.x + r.w - parseFloat(cs.paddingRight) : r.x + parseFloat(cs.paddingLeft) + 1, r.y + r.h / 2 + 1);
    } else {
      const lead = getComputedStyle(el, '::before');
      if (shown && el.tagName === 'H2' && lead.display !== 'none' && lead.content !== 'none') {
        const card = el.closest('.ghosts > *');
        const rtl = cs.direction === 'rtl';
        const mark = card ? Array.from(card.parentElement.children).indexOf(card) + 1 + '.' : '//';
        const at = document.createRange();
        at.selectNodeContents(el);
        const box = at.getClientRects()[0] || q;
        g.font = cs.fontSize + ' ' + cs.fontFamily;
        const gap = g.measureText(card ? ' ' : mark + ' ').width + parseFloat(cs.letterSpacing || 0);
        g.fillStyle = lead.color;
        g.textBaseline = 'middle';
        g.textAlign = card || rtl ? 'right' : 'left';
        const x = !card ? (rtl ? r.x + r.w : r.x) : rtl ? r.x + r.w : box.left - gap;
        g.fillText(mark, x, r.y + parseFloat(cs.lineHeight) / 2);
      }
      for (const n of el.childNodes) {
        if (n.nodeType === 1) visit(n, false);
        else if (n.nodeType === 3 && shown) words(g, n, cs, top, h);
      }
    }
    g.restore();
  };

  visit(body, true);
  late.sort((a, b) => a[0] - b[0]);
  for (let i = 0; i < late.length; i++) visit(late[i][1], true);
  return canvas;
}

const VERTEX = `
attribute vec2 aCell;
attribute vec4 aRand;
attribute vec4 aHome;
uniform vec2 uView, uOrigin;
uniform float uCell, uSub, uUnit, uOut, uIn, uTurn, uTime, uCalm;
uniform vec3 uColor;
varying vec2 vUv, vMid;
varying vec3 vNorm, vTint;
varying float vK, vPix, vDeep;

mat3 spin(vec3 a, float t) {
  float s = sin(t), c = cos(t), o = 1.0 - c;
  return mat3(o * a.x * a.x + c, o * a.x * a.y + a.z * s, o * a.z * a.x - a.y * s,
              o * a.x * a.y - a.z * s, o * a.y * a.y + c, o * a.y * a.z + a.x * s,
              o * a.z * a.x + a.y * s, o * a.y * a.z - a.x * s, o * a.z * a.z + c);
}

void main() {
  vec2 c = (aCell + 0.5) * uCell;
  vec2 flatPos = vec2(c.x - uView.x * 0.5, uView.y * 0.5 - c.y);
  float reach = uTurn > 0.5 ? length(flatPos) / length(uView * 0.5) : length(flatPos - uOrigin) / length(uView);
  float late = reach * 0.42 + aRand.w * 0.1;
  float k = uTurn > 0.5 ? 1.0 - clamp((uIn - late) / 0.48, 0.0, 1.0) : clamp((uOut - late) / 0.48, 0.0, 1.0);
  float e = k * k * (3.0 - 2.0 * k);
  float ring = aHome.w;

  vec3 home;
  float size;
  if (ring < 0.5) {
    float t = sin(uTime * 1.7) * 0.5 * (1.0 - uCalm);
    home = aHome.xyz * uUnit;
    home = vec3(home.x * cos(t) + home.z * sin(t), home.y, home.z * cos(t) - home.x * sin(t));
    home.y += sin(uTime * 2.2) * uUnit * 0.012 * (1.0 - uCalm);
    size = uSub * 0.96;
  } else {
    float a = aRand.x * 6.28318 + uTime * (1.2 + aRand.y * 0.8);
    float d = uUnit * (0.37 + 0.13 * aRand.z * aRand.z);
    home = vec3(cos(a) * d, (aRand.w - 0.5) * uUnit * 0.05, sin(a) * d);
    home = spin(vec3(0.0, 0.0, 1.0), 0.32) * spin(vec3(1.0, 0.0, 0.0), 1.12) * home;
    size = uCell * (0.22 + 0.5 * aRand.y * aRand.y);
  }

  vec3 pos;
  mat3 turn = mat3(1.0);
  if (uCalm > 0.5) {
    pos = k < 0.5 ? vec3(flatPos, 0.0) : home;
    size = k < 0.5 ? uCell * (1.0 - 2.0 * k) : ring > 0.5 ? 0.0 : size * (2.0 * k - 1.0);
  } else {
    float w = e * 1.8;
    vec2 swirl = mat2(cos(w), sin(w), -sin(w), cos(w)) * flatPos;
    float arc = sin(3.14159 * k);
    pos = mix(vec3(swirl, 0.0), home, e);
    pos.z += arc * uUnit * (0.15 + 0.5 * aRand.y) * (aRand.z > 0.45 ? 1.0 : -0.8);
    size = mix(uCell, size, e);
    turn = spin(normalize(aRand.xyz - 0.499), arc * (2.0 + 5.0 * aRand.x) + ring * e * uTime * 2.0);
  }

  vec3 shape = turn * (position * size);
  shape.z -= size * 0.5 * (1.0 - e);
  vUv = (aCell + vec2(position.x + 0.5, 0.5 - position.y)) * uCell / uView;
  vMid = (aCell + 0.5) * uCell / uView;
  vNorm = turn * normal;
  vK = k;
  vPix = uTurn > 0.5 ? smoothstep(0.0, 0.05, k) : smoothstep(late - 0.14, late - 0.02, uOut);
  vDeep = pos.z / uUnit;
  vec3 spark = aRand.y < 0.4 ? vec3(0.816, 0.133, 0.165) : aRand.y < 0.6 ? vec3(0.949, 0.753, 0.298) : uColor;
  vTint = ring > 0.5 ? spark : uColor * (0.8 + 0.3 * aRand.x);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(pos + shape, 1.0);
}`;

const FRAGMENT = `
uniform sampler2D uPage;
uniform float uLod;
varying vec2 vUv, vMid;
varying vec3 vNorm, vTint;
varying float vK, vPix, vDeep;

void main() {
  vec3 col = mix(texture(uPage, vUv).rgb, textureLod(uPage, vMid, uLod).rgb, vPix);
  col = mix(col, vTint, smoothstep(0.12, 0.8, vK));
  float light = 0.62 + 0.7 * max(0.0, dot(normalize(vNorm), normalize(vec3(0.35, 0.6, 0.75))));
  col *= mix(1.0, light, smoothstep(0.0, 0.15, vK));
  col *= mix(1.0, clamp(1.0 + vDeep * 0.9, 0.25, 1.25), smoothstep(0.0, 0.3, vK));
  gl_FragColor = vec4(col, 1.0);
}`;

const rng = (seed) => () => {
  seed = (seed * 1103515245 + 12345) & 0x7fffffff;
  return seed / 0x7fffffff;
};

const tint = (form) => D.scarf[Math.max(0, D.forms.indexOf(form))];

class Warp {
  constructor(state, box) {
    const T = lib;
    const { w, h } = box;
    this.state = state;
    this.box = box;
    this.time = TIMES[state.mode];
    this.size = { w, h };
    this.canvas = document.createElement('canvas');
    this.canvas.className = 'warp';
    this.canvas.setAttribute('aria-hidden', 'true');
    this.place(box);
    T.ColorManagement.enabled = false;
    this.renderer = new T.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.outputColorSpace = T.LinearSRGBColorSpace;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
    this.renderer.setSize(w, h, false);
    this.renderer.setClearColor(0x0d070a, 1);
    const fov = 45;
    const far = h / 2 / Math.tan((fov * Math.PI) / 360);
    this.camera = new T.PerspectiveCamera(fov, w / h, far / 50, far * 4);
    this.camera.position.z = far;
    this.scene = new T.Scene();
    this.scene.add(this.pixels(T, w, h));
    this.on = true;
    this.loop = this.loop.bind(this);
  }

  place(box) {
    this.box = box;
    this.canvas.style.setProperty('--warp-top', box.top + 'px');
    this.canvas.style.setProperty('--warp-h', box.h + 'px');
  }

  pixels(T, w, h) {
    const cell = Math.max(7, Math.ceil(Math.sqrt((w * h) / (coarse.matches ? 6000 : 9500))));
    const cols = Math.ceil(w / cell);
    const total = cols * Math.ceil(h / cell);
    const guard = D.guard[this.state.form];
    const art = guard || D.hero.idle0;
    const sx = guard ? 2 : 1;
    const on = [];
    art.forEach((row, y) => Array.from(row).forEach((c, x) => {
      if (c !== '.') for (let i = 0; i < sx; i++) on.push([x * sx + i, y]);
    }));
    const wide = art[0].length * sx;
    const unit = Math.min(0.4 / art.length, 0.4 / wide);
    const fine = Math.max(1, Math.floor(Math.sqrt((total * 0.6) / on.length / 2)));
    const solid = Math.min(total, on.length * fine * fine * 2);
    const next = rng(20260 + art.length);
    const order = Array.from({ length: total }, (_, i) => i);
    for (let i = total - 1; i > 0; i--) {
      const j = Math.floor(next() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    const cells = new Float32Array(total * 2);
    const rand = new Float32Array(total * 4);
    const home = new Float32Array(total * 4);
    for (let i = 0; i < total; i++) {
      cells[i * 2] = i % cols;
      cells[i * 2 + 1] = Math.floor(i / cols);
      for (let n = 0; n < 4; n++) rand[i * 4 + n] = next();
      const j = order[i];
      if (j < solid) {
        const [x, y] = on[j % on.length];
        const s = Math.floor(j / on.length);
        home[i * 4] = (x - wide / 2 + ((s % fine) + 0.5) / fine) * unit;
        home[i * 4 + 1] = (art.length / 2 - y - ((Math.floor(s / fine) % fine) + 0.5) / fine) * unit;
        home[i * 4 + 2] = ((s >= fine * fine ? 0.5 : -0.5) * unit) / fine;
      } else {
        home[i * 4 + 3] = 1;
      }
    }
    const box = new T.BoxGeometry(1, 1, 1);
    const geo = new T.InstancedBufferGeometry();
    geo.index = box.index;
    geo.setAttribute('position', box.attributes.position);
    geo.setAttribute('normal', box.attributes.normal);
    geo.setAttribute('aCell', new T.InstancedBufferAttribute(cells, 2));
    geo.setAttribute('aRand', new T.InstancedBufferAttribute(rand, 4));
    geo.setAttribute('aHome', new T.InstancedBufferAttribute(home, 4));
    geo.instanceCount = total;
    const least = Math.min(w, h * 0.9);
    const blank = document.createElement('canvas');
    blank.width = blank.height = 1;
    const ink = blank.getContext('2d');
    ink.fillStyle = tint(this.state.form);
    ink.fillRect(0, 0, 1, 1);
    this.u = {
      uView: { value: new T.Vector2(w, h) },
      uOrigin: { value: new T.Vector2((this.state.x - 0.5) * w, (0.5 - this.state.y) * h) },
      uCell: { value: cell },
      uSub: { value: (unit * least) / fine },
      uUnit: { value: least },
      uOut: { value: 0 },
      uIn: { value: 0 },
      uTurn: { value: 0 },
      uTime: { value: 0 },
      uCalm: { value: this.state.mode === 'calm' ? 1 : 0 },
      uColor: { value: new T.Color(tint(this.state.form)) },
      uPage: { value: this.sheet(blank) },
      uLod: { value: 0 },
    };
    this.cell = cell;
    const mesh = new T.Mesh(geo, new T.ShaderMaterial({ uniforms: this.u, vertexShader: VERTEX, fragmentShader: FRAGMENT }));
    mesh.frustumCulled = false;
    return mesh;
  }

  sheet(canvas) {
    const t = new lib.CanvasTexture(canvas);
    t.flipY = false;
    t.generateMipmaps = true;
    t.minFilter = lib.LinearMipmapLinearFilter;
    t.magFilter = lib.LinearFilter;
    return t;
  }

  page(canvas) {
    this.u.uPage.value.dispose();
    this.u.uPage.value = this.sheet(canvas);
    this.u.uLod.value = Math.log2((this.cell * canvas.width) / this.size.w);
  }

  draw() {
    const now = Date.now();
    const t = now - this.state.at;
    this.u.uTime.value = t / 1000;
    this.u.uOut.value = Math.min(1, t / this.time.out);
    if (this.landing) {
      this.u.uTurn.value = 1;
      this.u.uIn.value = Math.min(1, (now - this.landing) / this.time.in);
    }
    this.renderer.render(this.scene, this.camera);
  }

  loop() {
    if (!this.on) return;
    this.draw();
    requestAnimationFrame(this.loop);
  }

  close() {
    if (!this.on) return;
    this.on = false;
    this.canvas.remove();
    this.u.uPage.value.dispose();
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}

let current = null;
let lastPath = window.location.pathname;

function syncLinks(curList, nextList) {
  const len = Math.min(curList.length, nextList.length);
  for (let i = 0; i < len; i++) {
    const a = curList[i];
    const b = nextList[i];
    const href = b.getAttribute('href');
    if (href !== null) a.setAttribute('href', href);
    const aria = b.getAttribute('aria-current');
    if (aria) a.setAttribute('aria-current', aria);
    else a.removeAttribute('aria-current');
    const imgA = a.querySelector('img');
    const imgB = b.querySelector('img');
    if (imgA && imgB) imgA.setAttribute('src', imgB.getAttribute('src'));
  }
}

function syncChrome(doc) {
  document.title = doc.title;
  body.dataset.page = doc.body.dataset.page || '';
  body.dataset.form = doc.body.dataset.form || 'sword';
  body.dataset.sky = doc.body.dataset.sky || '0';
  body.style.cssText = doc.body.style.cssText;

  for (const sel of ['.brand', '.btn-bug']) {
    const a = document.querySelector(sel);
    const b = doc.querySelector(sel);
    if (a && b) a.setAttribute('href', b.getAttribute('href'));
  }
  syncLinks(document.querySelectorAll('#menu nav a'), doc.querySelectorAll('#menu nav a'));
  syncLinks(document.querySelectorAll('#stage .gate'), doc.querySelectorAll('#stage .gate'));

  const selA = document.getElementById('lang-select');
  const selB = doc.getElementById('lang-select');
  if (selA && selB) {
    const optsA = selA.options;
    const optsB = selB.options;
    for (let i = 0; i < Math.min(optsA.length, optsB.length); i++) {
      optsA[i].value = optsB[i].value;
      optsA[i].defaultSelected = optsB[i].defaultSelected;
      optsA[i].selected = optsB[i].defaultSelected;
    }
  }

  const dataA = document.getElementById('site-data');
  const dataB = doc.getElementById('site-data');
  if (dataA && dataB) dataA.textContent = dataB.textContent;

  const mainA = document.getElementById('main');
  const mainB = doc.getElementById('main');
  if (mainA && mainB) mainA.replaceWith(document.importNode(mainB, true));

  if (window.aladuStage) window.aladuStage(body.dataset.form, body.dataset.sky);
  if (window.aladuInit) window.aladuInit(body.dataset.page);
}

function refit(warp, box) {
  if (box.w === warp.size.w && box.h === warp.size.h) {
    if (box.top !== warp.box.top) warp.place(box);
    return warp;
  }
  const fresh = new Warp(warp.state, box);
  fresh.draw();
  body.append(fresh.canvas);
  warp.close();
  current = fresh;
  requestAnimationFrame(fresh.loop);
  return fresh;
}

window.addEventListener('scroll', () => {
  if (current && current.canvas) current.place(bounds());
}, { passive: true });

async function depart(url, form, x, y, inside, push = true) {
  const box = bounds();
  const mode = motion();
  const fetching = inside ? fetch(url).then((r) => (r.ok ? r.text() : null)).catch(() => null) : null;
  if (box.h < 60) {
    current = null;
    if (fetching) {
      const html = await fetching;
      if (html) {
        const doc = new DOMParser().parseFromString(html, 'text/html');
        if (doc.documentElement.lang === root.lang && doc.documentElement.dir === root.dir && doc.getElementById('main')) {
          if (push) history.pushState(null, '', url);
          lastPath = window.location.pathname;
          syncChrome(doc);
          return;
        }
      }
    }
    window.location.assign(url);
    return;
  }
  if (!lib) await Promise.race([three, wait(600)]);
  let warp = null;
  try {
    if (!lib) throw new Error('three');
    const ny = Math.max(0, Math.min(1, (y - box.top) / box.h));
    warp = new Warp({ form, mode, x: x / box.w, y: ny, at: Date.now() }, box);
    warp.page(still(box.w, box.h, box.top));
    warp.state.at = Date.now();
    warp.draw();
  } catch (e) {
    if (warp) warp.close();
    current = null;
    window.location.assign(url);
    return;
  }
  current = warp;
  body.append(warp.canvas);
  requestAnimationFrame(warp.loop);

  const [html] = await Promise.all([fetching, wait(warp.time.go)]);
  if (current !== warp) return;

  if (inside && html) {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    if (doc.documentElement.lang === root.lang && doc.documentElement.dir === root.dir && doc.getElementById('main')) {
      const holdLeft = Math.max(0, warp.state.at + warp.time.hold - Date.now());
      if (holdLeft > 0) await wait(holdLeft);
      if (current !== warp) return;

      if (push) history.pushState(null, '', url);
      lastPath = window.location.pathname;
      syncChrome(doc);

      const target = new URL(url, window.location.href);
      const anchor = target.hash ? document.getElementById(target.hash.slice(1)) : null;
      if (anchor) anchor.scrollIntoView({ behavior: 'instant' });
      else if (window.scrollY > 0) window.scrollTo(0, 0);

      if (document.fonts) await Promise.race([document.fonts.ready, wait(200)]);
      await frame();
      await frame();
      if (current !== warp) return;

      const nextBox = bounds();
      if (nextBox.h < 60) {
        reset();
        return;
      }
      warp = refit(warp, nextBox);
      warp.page(still(nextBox.w, nextBox.h, nextBox.top));
      warp.landing = Date.now();
      await wait(warp.time.in + 30);
      if (current !== warp) return;
      warp.canvas.style.transition = 'opacity 0.14s linear';
      warp.canvas.style.opacity = '0';
      await wait(160);
      if (current === warp) reset();
      return;
    }
  }

  if (inside) store(session, KEY, JSON.stringify(warp.state));
  window.location.assign(url);
  await wait(9000);
  if (current === warp) reset();
}

function reset() {
  if (current && current.close) current.close();
  current = null;
  store(session, KEY, null);
  root.classList.remove('warp-in');
}

async function arrive() {
  let state = null;
  try {
    state = JSON.parse(store(session, KEY));
  } catch (e) {
    state = null;
  }
  store(session, KEY, null);
  if (!root.classList.contains('warp-in')) return;
  if (document.hidden || !state || !TIMES[state.mode] || !D.forms.includes(state.form)) {
    reset();
    return;
  }
  await Promise.race([three, wait(2200)]);
  if (!root.classList.contains('warp-in')) return;
  try {
    const startBox = bounds();
    if (startBox.h < 60) {
      reset();
      return;
    }
    let warp = new Warp(state, startBox);
    warp.draw();
    current = warp;
    body.append(warp.canvas);
    requestAnimationFrame(warp.loop);
    const stage = document.getElementById('stage');
    const ready = async () => {
      const until = Date.now() + 1500;
      while (stage && !stage.classList.contains('game-on') && Date.now() < until) await wait(30);
      if (document.fonts) await Promise.race([document.fonts.ready, wait(400)]);
    };
    await Promise.all([ready(), wait(Math.max(0, state.at + warp.time.hold - Date.now()))]);
    if (current !== warp) return;
    root.classList.remove('warp-in');
    await frame();
    await frame();
    if (current !== warp) return;
    const nextBox = bounds();
    if (nextBox.h < 60) {
      reset();
      return;
    }
    warp = refit(warp, nextBox);
    warp.page(still(nextBox.w, nextBox.h, nextBox.top));
    warp.landing = Date.now();
    await wait(warp.time.in + 30);
    if (current !== warp) return;
    warp.canvas.style.transition = 'opacity 0.14s linear';
    warp.canvas.style.opacity = '0';
    await wait(160);
    if (current === warp) reset();
  } catch (e) {
    reset();
  }
}

function emblem(a, url) {
  if (a && a.dataset.form) return a.dataset.form;
  const id = url.hash.slice(1);
  if (D.guard[id]) return id;
  const gate = Array.from(document.querySelectorAll('.gate')).find((g) => g.href === url.origin + url.pathname);
  return gate ? gate.dataset.form : body.dataset.form;
}

window.aladuWarp = (href, form, x, y, push = true) => {
  if (current) reset();
  if (!D || !window.WebGL2RenderingContext) return false;
  const url = new URL(href, window.location.href);
  const inside = url.origin === window.location.origin;
  const box = bounds();
  current = {};
  depart(url.href, form || emblem(null, url), x === undefined ? box.w / 2 : x, y === undefined ? box.top + box.h / 2 : y, inside, push);
  return true;
};

window.addEventListener('popstate', () => {
  if (window.location.pathname === lastPath) return;
  lastPath = window.location.pathname;
  const url = new URL(window.location.href);
  if (!window.aladuWarp(url.href, emblem(null, url), undefined, undefined, false)) {
    window.location.reload();
  }
});

document.addEventListener('click', (e) => {
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest && e.target.closest('a[href]');
  if (!a || a.target === '_blank' || a.hasAttribute('download')) return;
  const url = new URL(a.href, window.location.href);
  if (url.origin !== window.location.origin) return;
  if (url.pathname === window.location.pathname && url.hash) return;
  const r = a.getBoundingClientRect();
  const keyed = e.detail === 0;
  const x = keyed ? r.left + r.width / 2 : e.clientX;
  const y = keyed ? r.top + r.height / 2 : e.clientY;
  if (window.aladuWarp(url.href, emblem(a, url), x, y)) e.preventDefault();
});

window.addEventListener('pageshow', (e) => {
  if (e.persisted) reset();
});

const fx = document.getElementById('fx');
if (fx) {
  const buttons = Array.from(fx.querySelectorAll('button'));
  const mark = () => buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.fx === motion())));
  fx.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    store(local, PREF, b.dataset.fx);
    mark();
  });
  mark();
  fx.hidden = false;
}

arrive();
