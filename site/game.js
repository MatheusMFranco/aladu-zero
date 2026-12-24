(() => {
  'use strict';
  const D = window.ALADU;
  const stage = document.getElementById('stage');
  const host = document.getElementById('game');
  if (!D || !window.Phaser || !stage || !host) return;

  const body = document.body;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const H = 96;
  const FLOOR = 84;
  const CEIL = 2;
  const GAP = 48;
  const EDGE = 40;
  const GY = FLOOR - 26;
  const STEP = 1000 / 60;
  let skyIndex = Number(body.dataset.sky) || 0;
  let skyBands = D.sky[skyIndex];
  const forms = D.forms;
  const scarf = (f) => D.scarf[Math.max(0, forms.indexOf(f))];
  const num = (c) => parseInt(c.slice(1), 16);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const overlap = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
  const mix = (a, b, t) => {
    const p = num(a);
    const q = num(b);
    let out = 0;
    for (const s of [16, 8, 0]) {
      const x = (p >> s) & 255;
      const y = (q >> s) & 255;
      out |= Math.round(x + (y - x) * t) << s;
    }
    return out;
  };
  const rng = (seed) => () => {
    seed = (seed * 1103515245 + 12345) & 0x7fffffff;
    return seed / 0x7fffffff;
  };

  const touch = window.matchMedia('(pointer: coarse)');
  const links = Array.from(stage.querySelectorAll('.gate'));
  const menu = document.getElementById('menu');
  const gates = links.map((a, i) => ({
    i, a, form: a.dataset.form, current: a.getAttribute('aria-current') === 'page', x: 0, y: GY, img: null, taken: false,
  }));
  const keys = { left: false, right: false, up: false, down: false, fire: false };
  const pressed = new Set();
  const KEYMAP = {
    ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up',
    ArrowDown: 'down', KeyS: 'down', Space: 'fire', KeyZ: 'fire', KeyX: 'fire', KeyJ: 'fire', KeyK: 'fire',
  };
  let active = true;
  let focusGate = null;
  let scene = null;

  function layout() {
    const w = stage.clientWidth || window.innerWidth;
    if (touch.matches) {
      const vh = document.documentElement.clientHeight;
      const dpr = Math.max(1, window.devicePixelRatio || 1);
      const fit = Math.min(3, w / 150, (vh * (vh > w ? 0.4 : 0.5)) / H);
      const zoom = Math.max(1.5, Math.round(fit * dpr) / dpr);
      return { zoom, w: Math.ceil(w / zoom) };
    }
    const zoom = Math.max(2, Math.min(5, Math.floor(w / 300), Math.floor((window.innerHeight * 0.62) / H)));
    return { zoom, w: Math.ceil(w / zoom) };
  }

  function tex(sc, key, art, color, sx = 1, sy = 1) {
    if (sc.textures.exists(key)) return key;
    const w = art[0].length;
    const h = art.length;
    const c = document.createElement('canvas');
    c.width = w * sx;
    c.height = h * sy;
    const g = c.getContext('2d');
    g.fillStyle = color;
    art.forEach((r, y) => {
      for (let x = 0; x < w; x++) if (r[x] !== '.') g.fillRect(x * sx, y * sy, sx, sy);
    });
    sc.textures.addCanvas(key, c);
    return key;
  }

  function typing() {
    const e = document.activeElement;
    return !!e && (e.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName));
  }

  class Street extends Phaser.Scene {
    constructor() {
      super('street');
    }

    create() {
      scene = this;
      this.t = 0;
      this.acc = 0;
      this.camX = 0;
      this.look = null;
      this.fxs = [];
      this.parts = [];
      this.blocks = [];
      this.trail = [];
      this.weather = [];
      this.cap = null;
      this.leaving = false;
      this.flash = 0;
      this.makeTextures();
      this.skyG = this.add.graphics().setScrollFactor(0).setDepth(0);
      this.flashG = this.add.graphics().setScrollFactor(0).setDepth(1);
      this.farG = this.add.graphics().setScrollFactor(0.4).setDepth(2);
      this.wisps = [0, 1].map((i) => ({
        img: this.add.image(0, 0, 'w_hitodama0').setScrollFactor(0.6).setDepth(2.5),
        x: 70 + i * 190, y: 26 + i * 12, p: i * 40,
      }));
      this.landG = this.add.graphics().setDepth(3);
      gates.forEach((g) => {
        g.img = this.add.image(0, 0, 'g_' + g.form).setDepth(6).setVisible(!g.current);
      });
      this.backG = this.add.graphics().setDepth(8);
      this.scarfG = this.add.graphics().setDepth(9);
      this.echo = [0, 1].map(() => this.add.image(0, 0, 'h_idle0').setOrigin(0.5, 1).setDepth(9).setVisible(false));
      this.heroImg = this.add.image(0, 0, 'h_idle0').setOrigin(0.5, 1).setDepth(10);
      this.slashImg = this.add.image(0, 0, 's0').setOrigin(0, 1).setDepth(11).setVisible(false);
      this.ectoImg = this.add.image(0, 0, 'e_sword').setDepth(14).setVisible(false);
      this.fxG = this.add.graphics().setDepth(12);
      this.weatherG = this.add.graphics().setScrollFactor(0).setDepth(13);
      this.hudG = this.add.graphics().setScrollFactor(0).setDepth(20);
      this.hero = {
        x: 0, y: FLOOR, vx: 0, vy: 0, f: 1, ground: true, jumps: 0, form: body.dataset.form || 'sword', act: null,
        dash: null, flip: false, fly: false, rise: 0, crouch: false, glint: 0, runT: 0, walkTo: null, travel: null,
        on: null, hist: [],
      };
      this.cameras.main.setRoundPixels(true);
      this.relayout(true);
      stage.classList.add('game-on');
      this.arrive();
    }

    makeTextures() {
      for (const k of Object.keys(D.hero)) tex(this, 'h_' + k, D.hero[k], '#000000');
      D.slash.forEach((art, i) => tex(this, 's' + i, art, '#ffffff', 2, 1));
      tex(this, 'g_sword', D.zero, D.scarf[0], 2, 1);
      tex(this, 'e_sword', D.zero, D.ecto, 2, 1);
      for (const g of Object.keys(D.guard)) {
        tex(this, 'g_' + g, D.guard[g], scarf(g), 2, 1);
        tex(this, 'e_' + g, D.guard[g], D.ecto, 2, 1);
      }
      tex(this, 'w_hitodama0', D.spirits.hitodama0, D.ecto);
      tex(this, 'w_hitodama1', D.spirits.hitodama1, D.ecto);
    }

    heroTex(frame, color, prefix) {
      return tex(this, prefix + frame, D.hero[frame], color);
    }

    relayout(first) {
      const v = layout();
      this.view = v;
      const span = GAP * (gates.length - 1);
      const worldW = Math.max(v.w, span + EDGE * 2);
      const off = Math.round((worldW - span) / 2);
      const shift = first ? 0 : off - gates[0].x;
      gates.forEach((g, i) => {
        g.x = off + i * GAP;
      });
      this.worldW = worldW;
      if (!first) {
        this.hero.x += shift;
        this.camX += shift;
        this.blocks.forEach((b) => { b.x += shift; });
      }
      this.scale.resize(v.w, H);
      this.scale.setZoom(v.zoom);
      stage.style.setProperty('--z', v.zoom);
      host.style.height = H * v.zoom + 'px';
      this.drawSky();
      this.drawFar();
      this.drawLand();
      this.initWeather();
    }

    arrive() {
      const cur = gates.find((g) => g.current) || gates[0];
      const h = this.hero;
      h.x = cur.x;
      h.f = cur.i > gates.length / 2 ? -1 : 1;
      this.camX = clamp(h.x - this.view.w / 2, 0, Math.max(0, this.worldW - this.view.w));
      this.cameras.main.setScroll(Math.round(this.camX), 0);
      let came = null;
      try {
        came = sessionStorage.getItem('aladu-arrive');
        sessionStorage.removeItem('aladu-arrive');
      } catch (e) {
        came = null;
      }
      if (came === h.form) {
        h.glint = 20;
        this.burst(h.x, h.y - 9, scarf(h.form), 16);
      }
    }

    drawSky() {
      const g = this.skyG.clear();
      const w = this.view.w;
      const bh = FLOOR / skyBands.length;
      skyBands.forEach((c, i) => {
        g.fillStyle(num(c), 1);
        g.fillRect(0, Math.floor(i * bh), w, Math.ceil(bh) + 1);
      });
      if (skyIndex === 6 || skyIndex === 5) {
        const cx = Math.round(w * 0.72);
        const cy = skyIndex === 6 ? 54 : 60;
        const r = 15;
        for (let dy = -r; dy <= r; dy++) {
          if (dy > 0 && (dy % 4 === 1 || (dy > 6 && dy % 4 === 2))) continue;
          const half = Math.floor(Math.sqrt(r * r - dy * dy));
          g.fillStyle(num(dy <= 0 ? D.sun[0] : D.sun[1]), 1);
          g.fillRect(cx - half, cy + dy, half * 2 + 1, 1);
        }
      }
      if (skyIndex === 2) {
        g.fillStyle(0xf4f4e8, 1);
        g.fillCircle(Math.round(w * 0.8), 16, 6);
        g.fillStyle(num(skyBands[1]), 1);
        g.fillCircle(Math.round(w * 0.8) + 3, 14, 5);
      }
    }

    drawFar() {
      const g = this.farG.clear();
      const W = Math.ceil(this.worldW * 0.4 + this.view.w + 40);
      const r = rng(skyIndex * 97 + 13);
      const dark = mix(skyBands[skyBands.length - 1], '#000000', 0.38);
      const soft = mix(skyBands[skyBands.length - 1], '#000000', 0.2);
      const hills = (color, base, amp) => {
        g.fillStyle(color, 1);
        for (let x = -20; x < W; x += 26 + Math.floor(r() * 20)) g.fillCircle(x, FLOOR + base, amp + Math.floor(r() * amp));
      };
      if (skyIndex === 0) {
        for (let x = 0; x < W; x += 6 + Math.floor(r() * 8)) {
          const top = 6 + Math.floor(r() * 30);
          const c = r() < 0.5 ? soft : dark;
          g.fillStyle(c, 1);
          g.fillRect(x, top, 2, FLOOR - top);
          g.fillStyle(mix(skyBands[0], '#000000', 0.55), 1);
          for (let y = top + 6; y < FLOOR; y += 9) g.fillRect(x, y, 2, 1);
          g.fillStyle(c, 1);
          g.fillTriangle(x + 1, top + 4, x + 7, top - 1, x + 5, top + 5);
        }
      } else if (skyIndex === 1 || skyIndex === 6) {
        hills(soft, 14, 18);
        for (let x = 30 + Math.floor(r() * 40); x < W; x += 110 + Math.floor(r() * 60)) {
          g.fillStyle(dark, 1);
          for (let i = 0; i < 3; i++) {
            const w2 = 26 - i * 6;
            const y = FLOOR - 10 - i * 12;
            g.fillRect(x - w2 / 2 + 3, y, w2 - 6, 10);
            g.fillTriangle(x - w2 / 2 - 3, y + 1, x + w2 / 2 + 3, y + 1, x, y - 6);
          }
        }
      } else if (skyIndex === 2) {
        hills(soft, 16, 16);
        g.fillStyle(dark, 1);
        for (let x = 10; x < W; x += 14 + Math.floor(r() * 22)) {
          const h = 5 + Math.floor(r() * 5);
          g.fillRect(x, FLOOR - h, 4, h);
          g.fillRect(x + 1, FLOOR - h - 1, 2, 1);
          if (r() < 0.4) g.fillRect(x + 8, FLOOR - h - 6, 1, h + 6);
        }
        for (let x = 60; x < W; x += 170 + Math.floor(r() * 80)) {
          g.fillRect(x, FLOOR - 34, 2, 34);
          g.fillTriangle(x + 1, FLOOR - 26, x + 12, FLOOR - 38, x + 2, FLOOR - 24);
          g.fillTriangle(x + 1, FLOOR - 20, x - 10, FLOOR - 30, x, FLOOR - 18);
        }
      } else if (skyIndex === 3) {
        g.fillStyle(dark, 1);
        for (let x = 0; x < W; x += 5 + Math.floor(r() * 9)) {
          const len = 6 + Math.floor(r() * 22);
          const w2 = 3 + Math.floor(r() * 5);
          g.fillTriangle(x, 0, x + w2, 0, x + w2 / 2, len);
        }
        g.fillStyle(soft, 1);
        for (let x = 4; x < W; x += 12 + Math.floor(r() * 18)) {
          const len = 4 + Math.floor(r() * 12);
          g.fillTriangle(x, FLOOR, x + 6, FLOOR, x + 3, FLOOR - len);
        }
      } else if (skyIndex === 4) {
        for (let x = -30; x < W; x += 50 + Math.floor(r() * 40)) {
          const peak = 18 + Math.floor(r() * 26);
          const half = 30 + Math.floor(r() * 20);
          g.fillStyle(r() < 0.5 ? soft : dark, 1);
          g.fillTriangle(x - half, FLOOR, x + half, FLOOR, x, peak);
          g.fillStyle(0xf8f8f8, 1);
          g.fillTriangle(x - 7, peak + 10, x + 7, peak + 10, x, peak);
        }
      } else {
        hills(soft, 12, 16);
        hills(dark, 22, 14);
        g.fillStyle(dark, 1);
        for (let x = 40; x < W; x += 140 + Math.floor(r() * 60)) {
          g.fillRect(x - 8, FLOOR - 30, 2, 30);
          g.fillRect(x + 6, FLOOR - 30, 2, 30);
          g.fillRect(x - 11, FLOOR - 33, 22, 2);
          g.fillRect(x - 9, FLOOR - 27, 18, 1);
        }
      }
    }

    drawLand() {
      const g = this.landG.clear();
      const W = this.worldW;
      const ground = D.ground[skyIndex];
      g.fillStyle(num(ground), 1);
      g.fillRect(0, FLOOR, W, H - FLOOR);
      g.fillStyle(num(D.terrain[skyIndex]), 1);
      g.fillRect(0, FLOOR, W, 1);
      const r = rng(skyIndex + 5);
      g.fillStyle(mix(ground, D.terrain[skyIndex], 0.45), 1);
      for (let i = 0; i < W / 9; i++) g.fillRect(Math.floor(r() * W), FLOOR + 3 + Math.floor(r() * 8), 2, 1);
      gates.forEach((gt) => this.torii(g, gt));
    }

    torii(g, gt) {
      const x = gt.x;
      const dark = mix(D.torii, '#000000', 0.4);
      g.fillStyle(num(D.torii), 1);
      g.fillRect(x - 12, FLOOR - 42, 2, 42);
      g.fillRect(x + 10, FLOOR - 42, 2, 42);
      g.fillRect(x - 16, FLOOR - 46, 32, 2);
      g.fillRect(x - 18, FLOOR - 47, 3, 1);
      g.fillRect(x + 15, FLOOR - 47, 3, 1);
      g.fillRect(x - 15, FLOOR - 39, 30, 1);
      g.fillStyle(dark, 1);
      g.fillRect(x - 15, FLOOR - 44, 30, 1);
      g.fillRect(x - 13, FLOOR - 3, 4, 3);
      g.fillRect(x + 9, FLOOR - 3, 4, 3);
      g.fillRect(x - 3, FLOOR - 45, 6, 7);
      g.fillStyle(num(scarf(gt.form)), 1);
      g.fillRect(x - 2, FLOOR - 44, 4, 5);
    }

    initWeather() {
      this.weather = [];
      if (reduce) return;
      const r = rng(skyIndex * 31 + 7);
      const w = this.view.w;
      const n = [14, 16, 30, 10, 26, 18, 10, 0][skyIndex];
      for (let i = 0; i < n; i++) {
        this.weather.push({ x: r() * w, y: r() * FLOOR, s: 0.4 + r() * 0.6, p: r() * 6.28 });
      }
    }

    weatherStep() {
      const w = this.view.w;
      for (const q of this.weather) {
        if (skyIndex === 0) {
          q.x += 0.35 + q.s * 0.5;
          q.y += 0.12 + q.s * 0.15 + Math.sin(this.t * 0.05 + q.p) * 0.25;
        } else if (skyIndex === 1) {
          q.y -= 0.2 + q.s * 0.35;
          q.x += Math.sin(this.t * 0.06 + q.p) * 0.3;
        } else if (skyIndex === 2) {
          q.x -= 0.7;
          q.y += 2.6 + q.s;
        } else if (skyIndex === 3) {
          q.y -= 0.2 + q.s * 0.25;
          q.x += Math.sin(this.t * 0.1 + q.p) * 0.2;
        } else if (skyIndex === 4) {
          q.y += 0.15 + q.s * 0.3;
          q.x += Math.sin(this.t * 0.03 + q.p) * 0.3;
        } else if (skyIndex === 5) {
          q.x += 0.5 + q.s * 0.7;
          q.y += Math.sin(this.t * 0.07 + q.p) * 0.2;
        } else {
          q.y -= 0.08 + q.s * 0.1;
          q.x += Math.sin(this.t * 0.02 + q.p) * 0.15;
        }
        if (q.x > w + 2) q.x -= w + 4;
        if (q.x < -2) q.x += w + 4;
        if (q.y > FLOOR) q.y -= FLOOR;
        if (q.y < 0) q.y += FLOOR;
      }
      if (skyIndex === 2 && !reduce && this.t % 540 === 300) this.flash = 6;
    }

    gateAt(wx, wy) {
      return gates.find((q) => Math.abs(q.x - wx) <= 16 && wy >= FLOOR - 52 && wy <= FLOOR);
    }

    pointer(wx, wy) {
      if (this.cap || this.leaving) return;
      const g = this.gateAt(wx, wy);
      if (g) {
        this.travel(g);
        return;
      }
      const h = this.hero;
      if (Math.abs(wx - h.x) < 7 && Math.abs(wy - (h.y - 8)) < 11) {
        pressed.add('fire');
        return;
      }
      h.walkTo = clamp(wx, 6, this.worldW - 6);
    }

    update(time, delta) {
      this.acc = Math.min(this.acc + delta, 120);
      let n = 0;
      while (this.acc >= STEP && n < 6) {
        this.acc -= STEP;
        this.step();
        n++;
      }
      this.draw();
    }

    step() {
      this.t++;
      const h = this.hero;
      if (this.cap) this.capStep();
      else if (h.travel) this.travelStep();
      else if (!this.leaving) this.control();
      pressed.clear();
      this.physics();
      this.fxStep();
      this.weatherStep();
      if (!this.cap && !this.leaving) this.touchGhosts();
      this.camStep();
      if (h.glint > 0) h.glint--;
      if (this.flash > 0) this.flash--;
      if (h.ground && Math.abs(h.vx) > 0.05) h.runT++;
      h.hist.unshift({ x: h.x, y: h.y });
      if (h.hist.length > 8) h.hist.pop();
    }

    control() {
      const h = this.hero;
      let dir = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
      if (dir) h.walkTo = null;
      else if (h.walkTo !== null) {
        const dx = h.walkTo - h.x;
        if (Math.abs(dx) < 1.5) h.walkTo = null;
        else dir = Math.sign(dx);
      }
      if (!h.dash) {
        const lock = h.act && h.act.lock;
        h.vx = lock ? 0 : dir * (h.form === 'demon' ? 1.6 : 1.25);
        if (dir && !lock) h.f = dir;
      }
      h.crouch = keys.down && h.ground && !dir && !h.flip;
      if (pressed.has('up')) this.jump();
      if (h.form === 'angel' && !h.ground && !h.flip && keys.up && h.vy > -0.6) h.fly = true;
      if (pressed.has('down') && h.ground) {
        const g = gates.find((q) => Math.abs(q.x - h.x) < 10);
        if (g) this.capture(g);
      }
      if (pressed.has('fire')) this.power(h.form);
    }

    jump() {
      const h = this.hero;
      const s = h.flip ? -1 : 1;
      if (h.ground) {
        h.vy = -3.3 * s;
        h.ground = false;
        h.on = null;
        h.jumps = 1;
      } else if (h.jumps < 2 && !h.fly) {
        h.vy = -2.9 * s;
        h.jumps = 2;
        this.burst(h.x, h.flip ? h.y + 1 : h.y - 1, '#ffffff', 4);
      }
    }

    physics() {
      const h = this.hero;
      const py = h.y;
      if (h.dash) {
        const d = h.dash;
        h.x += d.v;
        d.left -= Math.abs(d.v);
        this.trail.unshift({ x: h.x, y: h.y, t: 0, k: d.kind });
        if (d.left <= 0 || h.x <= 6 || h.x >= this.worldW - 6) h.dash = null;
      } else {
        h.x += h.vx;
        if (h.fly) {
          if (h.rise > 0) {
            h.vy = -1.1;
            h.rise--;
          } else if (this.cap) h.vy = 0;
          else h.vy = keys.up ? -1.1 : keys.down ? 1.1 : 0;
          if (this.t % 3 === 0) this.parts.push({ x: h.x + (Math.random() * 6 - 3), y: h.y, vx: 0, vy: 0.4, life: 14, c: '#ffffff' });
        } else {
          h.vy = clamp(h.vy + 0.18 * (h.flip ? -1 : 1), -4.5, 4.5);
        }
        h.y += h.vy;
      }
      h.x = clamp(h.x, 6, this.worldW - 6);
      if (h.flip) {
        if (h.y <= CEIL) {
          h.y = CEIL;
          this.land();
        }
        return;
      }
      if (h.fly && h.y < 22) h.y = 22;
      let top = null;
      if (h.y >= FLOOR) top = FLOOR;
      else if (h.vy >= 0) {
        for (const b of this.blocks) {
          const t = b.y - 2;
          if (Math.abs(h.x - b.x) < 6 && py <= t + 0.01 && h.y >= t) {
            top = t;
            h.on = b;
          }
        }
      }
      if (top !== null && h.vy >= 0) {
        h.y = top;
        this.land();
      } else if (h.ground && h.on && Math.abs(h.x - h.on.x) >= 6) {
        h.ground = false;
        h.on = null;
      } else if (top === null && h.ground && !h.on && h.y < FLOOR) {
        h.ground = false;
      }
    }

    land() {
      const h = this.hero;
      if (h.y >= FLOOR) h.on = null;
      h.vy = 0;
      h.ground = true;
      h.jumps = 0;
      h.fly = false;
      h.rise = 0;
    }

    power(form) {
      const h = this.hero;
      if (h.act || h.dash) return;
      if (form === 'wraith') this.flipGravity();
      else if (form === 'poltergeist') this.throwBlock();
      else if (form === 'oni') this.startDash(48, 4, 'oni');
      else if (form === 'raiju') this.startDash(140, 6, 'raiju');
      else if (form === 'demon') this.shoot();
      else if (form === 'yokai') this.bolt();
      else if (form === 'hantu' && h.ground && !h.flip) this.spike();
      else h.act = { kind: 'slash', t: 0, len: 18 };
    }

    pose(frame, len, lock) {
      this.hero.act = { kind: 'pose', frame, t: 0, len, lock };
    }

    flipGravity() {
      const h = this.hero;
      h.flip = !h.flip;
      h.ground = false;
      h.on = null;
      h.fly = false;
      h.vy = h.flip ? -2.5 : 2.5;
      this.burst(h.x, h.y - 8, scarf('wraith'), 12);
    }

    throwBlock() {
      const h = this.hero;
      const b = {
        x: h.x + h.f * 6, y: h.flip ? h.y + 20 : h.y - 20, v: 3 * h.f, stop: 18 + Math.floor(Math.random() * 70), d: 0,
        life: 480,
      };
      this.blocks.push(b);
      if (this.blocks.length > 2) this.dropBlock(this.blocks[0]);
      this.pose('follow', 10, false);
    }

    dropBlock(b) {
      const h = this.hero;
      this.blocks = this.blocks.filter((q) => q !== b);
      if (h.on === b) {
        h.on = null;
        h.ground = false;
      }
      this.burst(b.x, b.y, scarf('poltergeist'), 6);
    }

    startDash(dist, speed, kind) {
      const h = this.hero;
      h.dash = { left: dist, v: speed * h.f, kind };
      h.vy = 0;
      this.trail = [];
    }

    shoot() {
      const h = this.hero;
      this.fxs.push({ type: 'shot', x: h.x + h.f * 5, y: h.flip ? h.y + 20 : h.y - 20, v: 5 * h.f, t: 0 });
      this.pose('follow', 8, false);
    }

    bolt() {
      const h = this.hero;
      let x = h.x + h.f * 36;
      let best = 999;
      for (const g of gates) {
        const d = (g.x - h.x) * h.f;
        if (g.img && !g.current && !g.taken && d > 4 && d < 120 && d < best) {
          best = d;
          x = g.x;
        }
      }
      this.fxs.push({ type: 'bolt', x, t: 0, seed: Math.floor(Math.random() * 1000) });
      if (!reduce) this.flash = 4;
      this.pose('windup', 12, true);
    }

    spike() {
      const h = this.hero;
      this.fxs.push({ type: 'spike', x: h.x + h.f * 9, f: h.f, t: 0 });
      this.pose('crouch', 24, true);
    }

    spikeHeight(q) {
      return q.t < 8 ? q.t * 3 : q.t < 20 ? 24 : Math.max(0, 24 - (q.t - 20) * 3);
    }

    fxStep() {
      const h = this.hero;
      if (h.act) {
        h.act.t++;
        if (h.act.t >= h.act.len) h.act = null;
      }
      const left = this.camX - 12;
      const right = this.camX + this.view.w + 12;
      this.fxs = this.fxs.filter((q) => {
        q.t++;
        if (q.type === 'shot') {
          q.x += q.v;
          if (this.t % 2 === 0) this.parts.push({ x: q.x - q.v, y: q.y, vx: 0, vy: 0, life: 6, c: D.shot[1] });
          return q.x > left && q.x < right;
        }
        if (q.type === 'bolt') return q.t < 18;
        if (q.type === 'spike') return q.t < 28;
        return false;
      });
      for (const b of this.blocks.slice()) {
        if (b.v) {
          b.x += b.v;
          b.d += Math.abs(b.v);
          if (b.d >= b.stop || b.x < 6 || b.x > this.worldW - 6) b.v = 0;
        }
        if (--b.life <= 0) this.dropBlock(b);
      }
      this.parts = this.parts.filter((p) => {
        p.x += p.vx;
        p.y += p.vy;
        p.vy += p.g || 0;
        return --p.life > 0;
      });
      this.trail.forEach((q) => { q.t++; });
      this.trail = this.trail.filter((q) => q.t < 10);
      if (h.travel && Math.abs(h.vx) > 2.6) this.trail.unshift({ x: h.x, y: h.y, t: 0, k: 'run' });
    }

    hitBoxes() {
      const h = this.hero;
      const out = [];
      const s = h.flip ? 1 : -1;
      const span = (y, len) => (s < 0 ? { y: y - len, h: len } : { y, h: len });
      if (h.act && h.act.kind === 'slash' && h.act.t >= 3 && h.act.t < 12) {
        out.push({ x: h.f > 0 ? h.x + 1 : h.x - 25, w: 24, ...span(h.y, 36) });
      }
      if (h.dash) out.push({ x: h.x - 5, w: 10, ...span(h.y, 28) });
      if (h.form === 'banshee') {
        const cy = h.y + s * 8;
        out.push({ x: h.x - 10, y: cy - 10, w: 20, h: 20 });
      }
      for (const q of this.fxs) {
        if (q.type === 'shot') out.push({ x: q.x - 3, y: q.y - 1, w: 6, h: 2 });
        if (q.type === 'bolt' && q.t >= 2 && q.t < 12) out.push({ x: q.x - 5, y: 0, w: 10, h: FLOOR });
        if (q.type === 'spike') {
          const ht = this.spikeHeight(q);
          out.push({ x: q.x - (q.f > 0 ? 3 : 13), y: FLOOR - ht, w: 16, h: ht });
        }
      }
      for (const b of this.blocks) if (b.v) out.push({ x: b.x - 3, y: b.y - 2, w: 6, h: 4 });
      return out;
    }

    touchGhosts() {
      const h = this.hero;
      const boxes = [{ x: h.x - 3, y: h.flip ? h.y : h.y - 15, w: 6, h: 15 }, ...this.hitBoxes()];
      for (const g of gates) {
        if (!g.img || g.current || g.taken) continue;
        const gb = { x: g.x - 7, y: g.y - 7, w: 14, h: 14 };
        if (boxes.some((b) => overlap(b, gb))) {
          this.capture(g);
          return;
        }
      }
    }

    capture(g) {
      if (this.cap || this.leaving) return;
      const h = this.hero;
      h.walkTo = null;
      h.travel = null;
      if (g.current) {
        this.toMain();
        return;
      }
      g.taken = true;
      h.vx = 0;
      this.cap = { g, t: 0, x: g.x, y: g.y };
    }

    capStep() {
      const c = this.cap;
      const h = this.hero;
      c.t++;
      h.vx = 0;
      const img = c.g.img;
      if (c.t < 14) {
        img.setVisible(c.t % 4 < 2);
      } else if (c.t === 14) {
        img.setVisible(false);
        this.ectoImg.setTexture('e_' + c.g.form).setPosition(c.x, c.y).setVisible(true);
      } else if (c.t < 40) {
        c.x += (h.x - c.x) * 0.2;
        c.y += ((h.flip ? h.y + 9 : h.y - 9) - c.y) * 0.2;
        this.ectoImg.setPosition(Math.round(c.x), Math.round(c.y)).setVisible(c.t % 3 !== 0);
      } else if (c.t === 40) {
        this.ectoImg.setVisible(false);
        h.form = c.g.form;
        for (const k of ['--c', '--ci']) stage.style.setProperty(k, c.g.a.style.getPropertyValue(k));
        h.glint = 18;
        if (h.flip && h.form !== 'wraith') {
          h.flip = false;
          h.ground = false;
          h.vy = 2.5;
        }
        if (h.form !== 'angel') h.fly = false;
        this.burst(h.x, h.flip ? h.y + 8 : h.y - 8, scarf(h.form), 20);
      } else if (c.t === 48) {
        if (h.form === 'angel') {
          h.ground = false;
          h.fly = true;
          h.rise = 22;
        } else {
          this.power(h.form);
        }
      } else if (c.t === 64 && h.form === 'angel') {
        this.power(h.form);
      } else if (c.t >= 92) {
        this.leave(c.g);
      }
    }

    leave(g) {
      if (this.leaving) return;
      this.leaving = true;
      const url = new URL(g.a.href, window.location.href);
      const inside = url.origin === window.location.origin;
      try {
        sessionStorage.setItem('aladu-arrive', g.form);
      } catch (e) {
        this.leaving = true;
      }
      const r = host.getBoundingClientRect();
      const x = r.left + (g.x - this.cameras.main.scrollX) * this.view.zoom;
      const y = clamp(r.top + g.y * this.view.zoom, 0, window.innerHeight);
      if (window.aladuWarp && window.aladuWarp(g.a.href, g.form, x, y)) {
        if (inside) {
          this.cap = null;
          this.leaving = false;
          this.ectoImg.setVisible(false);
        }
        return;
      }
      window.location.assign(g.a.href);
    }

    switchPage(form, sky) {
      const nextSky = Number(sky) || 0;
      if (nextSky !== skyIndex && D.sky[nextSky]) {
        skyIndex = nextSky;
        skyBands = D.sky[skyIndex];
        this.cameras.main.setBackgroundColor(skyBands[0]);
        this.drawSky();
        this.drawFar();
        this.drawLand();
        this.initWeather();
      }
      this.cap = null;
      this.leaving = false;
      this.ectoImg.setVisible(false);
      gates.forEach((g) => {
        g.current = g.a.getAttribute('aria-current') === 'page';
        g.taken = false;
        if (g.img) g.img.setVisible(!g.current);
      });
      const h = this.hero;
      const nextForm = form || body.dataset.form || 'sword';
      if (h.form !== nextForm) {
        h.form = nextForm;
        if (h.flip && h.form !== 'wraith') {
          h.flip = false;
          h.ground = false;
          h.vy = 2.5;
        }
        if (h.form !== 'angel') h.fly = false;
        h.glint = 18;
        this.burst(h.x, h.flip ? h.y + 8 : h.y - 8, scarf(h.form), 16);
      }
      for (const k of ['--c', '--ci']) stage.style.removeProperty(k);
    }

    comeBack() {
      const h = this.hero;
      this.cap = null;
      this.leaving = false;
      this.ectoImg.setVisible(false);
      gates.forEach((g) => {
        g.taken = false;
        if (g.img) g.img.setVisible(!g.current);
      });
      Object.assign(h, {
        y: FLOOR, vx: 0, vy: 0, ground: true, form: body.dataset.form || 'sword', act: null, dash: null, flip: false,
        fly: false, rise: 0, walkTo: null, travel: null, on: null,
      });
      for (const k of ['--c', '--ci']) stage.style.removeProperty(k);
      this.arrive();
    }

    toMain() {
      const m = document.getElementById('main');
      if (m) m.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    }

    travel(g) {
      if (this.cap || this.leaving) return;
      const h = this.hero;
      if (h.flip) {
        h.flip = false;
        h.ground = false;
        h.vy = 2.5;
      }
      h.fly = false;
      h.dash = null;
      h.act = null;
      h.walkTo = null;
      h.travel = g;
    }

    travelStep() {
      const h = this.hero;
      const g = h.travel;
      const dx = g.x - h.x;
      if (Math.abs(dx) < 2.5) {
        h.vx = 0;
        if (h.ground) {
          h.x = g.x;
          h.travel = null;
          this.capture(g);
        }
        return;
      }
      h.f = Math.sign(dx);
      h.vx = h.f * Math.min(Math.abs(dx), Math.max(2.5, Math.abs(dx) / 12));
    }

    camStep() {
      const h = this.hero;
      if (h.travel || h.dash || h.walkTo !== null || keys.left || keys.right || this.cap || focusGate) this.look = null;
      const target = this.look !== null ? this.look : (focusGate ? focusGate.x : h.x) - this.view.w / 2;
      const max = Math.max(0, this.worldW - this.view.w);
      const k = this.look !== null ? 0.6 : h.travel || h.dash ? 0.3 : 0.12;
      this.camX += (clamp(target, 0, max) - this.camX) * k;
      this.cameras.main.setScroll(Math.round(this.camX), 0);
    }

    burst(x, y, color, n) {
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2;
        const sp = 0.6 + Math.random() * 1.2;
        this.parts.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 14 + Math.floor(Math.random() * 10), c: color, g: 0.04 });
      }
    }

    heroFrame() {
      const h = this.hero;
      const a = h.act;
      if (a && a.kind === 'slash') return a.t < 3 ? 'windup' : a.t < 12 ? 'slash' : 'follow';
      if (a && a.kind === 'pose') return a.frame;
      if (h.dash || (h.travel && Math.abs(h.vx) > 2.6)) return 'dash';
      if (!h.ground) return h.fly || (h.flip ? -h.vy : h.vy) < 0 ? 'jump' : 'fall';
      if (h.crouch) return 'crouch';
      if (Math.abs(h.vx) > 0.05) return 'run' + D.runPose[h.runT % 16];
      return this.t % 120 < 70 ? 'idle0' : 'idle1';
    }

    draw() {
      const h = this.hero;
      for (const g of gates) {
        if (!g.img || g.current || g.taken) continue;
        g.y = GY + Math.round(Math.sin(this.t * 0.05 + g.i) * 1.5);
        g.img.setPosition(g.x, g.y);
      }
      this.wisps.forEach((w, i) => {
        const x = w.x + Math.sin((this.t + w.p) * 0.01) * 30;
        const y = w.y + Math.sin((this.t + w.p) * 0.03) * 4;
        w.img.setTexture('w_hitodama' + ((this.t >> 4) % 2)).setPosition(Math.round(x), Math.round(y));
        w.img.setVisible(reduce || (this.t + i * 7) % 24 < 18);
      });
      const fr = this.heroFrame();
      const bob = (D.bob[fr] || 0) * (h.flip ? -1 : 1);
      let key = 'h_' + fr;
      if (h.dash && h.dash.kind === 'raiju') key = this.heroTex(fr, this.t % 4 < 2 ? '#ffffff' : scarf('raiju'), 'hr_');
      const hx = Math.round(h.x);
      const hy = Math.round(h.y + bob);
      this.heroImg.setTexture(key).setOrigin(0.5, h.flip ? 0 : 1).setPosition(hx, hy).setFlipX(h.f < 0).setFlipY(h.flip);
      this.heroImg.setAlpha(h.form !== 'phantom' ? 1 : reduce ? 0.6 : this.t % 6 < 3 ? 0.5 : 0.78);
      this.echo.forEach((img, i) => {
        const p = h.hist[3 + i * 3];
        if (h.form !== 'phantom' || !p || reduce) {
          img.setVisible(false);
          return;
        }
        img.setTexture(this.heroTex(fr, scarf('phantom'), 'hp_')).setOrigin(0.5, h.flip ? 0 : 1)
          .setPosition(Math.round(p.x), Math.round(p.y + bob)).setFlipX(h.f < 0).setFlipY(h.flip)
          .setAlpha(0.35 - i * 0.12).setVisible(Math.abs(p.x - h.x) > 1 || Math.abs(p.y - h.y) > 1);
      });
      const a = h.act;
      const phase = a && a.kind === 'slash' && a.t >= 3 && a.t < 12 ? Math.floor((a.t - 3) / 3) : -1;
      if (phase >= 0) {
        this.slashImg.setTexture('s' + phase).setFlipX(h.f < 0).setFlipY(h.flip)
          .setOrigin(h.f > 0 ? 0 : 1, h.flip ? 0 : 1)
          .setPosition(hx + (h.f > 0 ? 2 : -2), h.flip ? hy + 6 : hy - 6).setVisible(true);
      } else {
        this.slashImg.setVisible(false);
      }
      this.drawScarf();
      this.drawFx();
      this.drawWeather();
      this.drawHud();
      this.flashG.clear();
      if (this.flash > 0) {
        this.flashG.fillStyle(0xffffff, 0.75);
        this.flashG.fillRect(0, 0, this.view.w, FLOOR);
      }
      this.labels();
    }

    drawScarf() {
      const g = this.scarfG.clear();
      const h = this.hero;
      const glint = h.glint > 0 && (h.glint >> 1) % 2 === 0;
      g.fillStyle(glint ? 0xffffff : num(scarf(h.form)), 1);
      const s = h.flip ? -1 : 1;
      const fast = !!(h.dash || (h.travel && Math.abs(h.vx) > 2.6));
      const sp = fast ? 1 : clamp((Math.abs(h.vx) / 1.25) * 0.8 + (h.ground ? 0 : 0.35), 0, 1);
      const len = fast ? 10 : Math.round(5 + sp * 2);
      const nx = h.x + (h.f > 0 ? -2 : 1);
      const ny = h.y - s * 8;
      g.fillRect(Math.round(h.x) - 1, Math.round(ny), 3, 1);
      for (let i = 1; i <= len; i++) {
        const k = i / len;
        const wave = Math.sin(this.t * 0.3 - i * 0.8) * (0.4 + 0.8 * sp) * k * 1.4;
        const px = nx - h.f * i * (0.55 + 0.45 * sp);
        const py = ny + s * (i * (1 - sp) * 0.7 + wave - (h.ground ? 0 : h.vy * 0.2 * k * s));
        g.fillRect(Math.round(px), Math.round(py), 1, 1);
      }
    }

    drawFx() {
      const g = this.fxG.clear();
      const h = this.hero;
      const back = this.backG.clear();
      for (const q of this.trail) {
        const al = 1 - q.t / 10;
        if (q.k === 'raiju') {
          back.fillStyle(q.t % 2 ? num(scarf('raiju')) : 0xffffff, al);
          back.fillRect(Math.round(q.x) - 2, Math.round(q.y) - (h.flip ? -2 : 14), 4, 12);
        } else {
          const c = q.k === 'oni' ? num(scarf('oni')) : 0xffffff;
          back.fillStyle(c, al);
          const y = h.flip ? q.y + (q.t % 2 ? 4 : 10) : q.y - (q.t % 2 ? 4 : 10);
          back.fillRect(Math.round(q.x) - 3, Math.round(y), 4, 1);
        }
      }
      if (h.flip) {
        back.fillStyle(num(D.terrain[skyIndex]), 1);
        back.fillRect(Math.floor(this.camX) - 2, 0, this.view.w + 4, CEIL);
      }
      for (const b of this.blocks) {
        back.fillStyle(num(scarf('poltergeist')), 1);
        back.fillRect(Math.round(b.x) - 3, Math.round(b.y) - 2, 6, 4);
        back.fillStyle(0xffffff, 0.5);
        back.fillRect(Math.round(b.x) - 3, Math.round(b.y) - 2, 6, 1);
      }
      for (const gt of gates) {
        if (gt.current) {
          const on = this.t % 40 < 30;
          g.fillStyle(0x000000, 0.75);
          g.fillRect(gt.x, FLOOR - 38, 1, 1);
          g.fillRect(gt.x - 2, FLOOR - 37, 5, 6);
          g.fillStyle(num(scarf(gt.form)), on ? 1 : 0.65);
          g.fillRect(gt.x - 1, FLOOR - 36, 3, 4);
        }
      }
      for (const q of this.fxs) {
        if (q.type === 'shot') {
          g.fillStyle(num(D.shot[0]), 1);
          g.fillRect(Math.round(q.x) - 3, Math.round(q.y), 5, 1);
          g.fillStyle(num(D.shot[1]), 1);
          g.fillRect(Math.round(q.x) + (q.v > 0 ? 2 : -3), Math.round(q.y) - 1, 2, 3);
        } else if (q.type === 'bolt' && q.t < 12) {
          const r = rng(q.seed + (q.t >> 1));
          let x = q.x;
          for (let y = 0; y < FLOOR; y += 4) {
            const nx = q.x + Math.round(r() * 6 - 3);
            g.fillStyle(num(D.bolt[1]), 1);
            g.fillRect(Math.min(x, nx) - 1, y, Math.abs(nx - x) + 3, 4);
            g.fillStyle(num(D.bolt[0]), 1);
            g.fillRect(Math.min(x, nx), y, Math.abs(nx - x) + 1, 4);
            x = nx;
          }
          if (q.t < 6) this.burstOnce(q, q.x, FLOOR - 1);
        } else if (q.type === 'spike') {
          const ht = this.spikeHeight(q);
          for (let i = 0; i < ht; i++) {
            const w = Math.max(1, 6 - Math.floor(i / 4));
            const x = Math.round(q.x + q.f * i * 0.35) - (q.f > 0 ? 0 : w - 1);
            g.fillStyle(num(i % 5 === 0 ? D.stoneHi : D.stone), 1);
            g.fillRect(x - 2, FLOOR - 1 - i, w, 1);
          }
        }
      }
      if (h.form === 'banshee') {
        const cy = h.y - (h.flip ? -8 : 8);
        const r = 10 + (reduce || this.t % 16 < 8 ? 0 : 1);
        for (let i = 0; i < 20; i++) {
          const an = (i / 20) * Math.PI * 2;
          g.fillStyle(num(D.aura[(i + (this.t >> 2)) % 2]), 1);
          g.fillRect(Math.round(h.x + Math.cos(an) * r), Math.round(cy + Math.sin(an) * r), 1, 1);
        }
      }
      for (const p of this.parts) {
        g.fillStyle(num(p.c), Math.min(1, p.life / 8));
        g.fillRect(Math.round(p.x), Math.round(p.y), 1, 1);
      }
    }

    burstOnce(q, x, y) {
      if (q.burst) return;
      q.burst = true;
      this.burst(x, y, D.bolt[1], 10);
    }

    drawWeather() {
      const g = this.weatherG.clear();
      for (let i = 0; i < this.weather.length; i++) {
        const q = this.weather[i];
        const x = Math.round(q.x);
        const y = Math.round(q.y);
        if (skyIndex === 0) {
          g.fillStyle(num(D.leaf[i % 2]), 1);
          g.fillRect(x, y, i % 3 ? 2 : 1, 1);
        } else if (skyIndex === 1) {
          g.fillStyle(num(D.ember[(i + (this.t >> 3)) % 2]), 0.9);
          g.fillRect(x, y, 1, 1);
        } else if (skyIndex === 2) {
          g.fillStyle(num(D.rain), 0.85);
          g.fillRect(x, y, 1, 3);
        } else if (skyIndex === 3) {
          g.fillStyle(num(D.bubble), 0.9);
          g.fillRect(x, y, 1, 1);
          if (i % 2) g.fillRect(x + 1, y - 1, 1, 1);
        } else if (skyIndex === 4) {
          g.fillStyle(num(D.snow), 1);
          g.fillRect(x, y, 1, 1);
        } else if (skyIndex === 5) {
          g.fillStyle(num(D.sand[i % 2]), 1);
          g.fillRect(x, y, 1, 1);
        } else {
          g.fillStyle(num(D.sun[0]), (this.t + i * 9) % 50 < 35 ? 0.9 : 0.3);
          g.fillRect(x, y, 1, 1);
        }
      }
    }

    drawHud() {
      const g = this.hudG.clear();
      const h = this.hero;
      const c = num(scarf(h.form));
      for (let i = 0; i < 10; i++) {
        const up = forms[i + 1] === h.form ? 1 : 0;
        g.fillStyle(0x000000, 0.7);
        g.fillRect(4 + i * 4, 3 - up, 4, 4);
        g.fillStyle(c, 1);
        g.fillRect(5 + i * 4, 4 - up, 2, 2);
      }
    }

    labels() {
      const z = this.view.zoom;
      const cx = this.cameras.main.scrollX;
      for (const g of gates) {
        g.a.style.translate = Math.round((g.x - cx) * z) + 'px 0';
      }
    }
  }

  window.addEventListener('keydown', (e) => {
    const k = KEYMAP[e.code];
    if (!k || !active || !scene || typing() || e.altKey || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    if (!keys[k]) pressed.add(k);
    keys[k] = true;
  });
  window.addEventListener('keyup', (e) => {
    const k = KEYMAP[e.code];
    if (k) keys[k] = false;
  });
  window.addEventListener('blur', () => {
    for (const id of Array.from(held.keys())) hold(id, null);
    for (const k of Object.keys(keys)) keys[k] = false;
  });
  window.addEventListener('pageshow', (e) => {
    if (e.persisted && scene) scene.comeBack();
  });

  const pad = stage.querySelector('.pad');
  const held = new Map();
  const hold = (id, b) => {
    const was = held.get(id);
    if (was === b) return;
    if (was) {
      held.delete(id);
      if (!Array.from(held.values()).includes(was)) {
        keys[was.dataset.k] = false;
        was.classList.remove('on');
      }
    }
    if (b) {
      held.set(id, b);
      if (!keys[b.dataset.k]) pressed.add(b.dataset.k);
      keys[b.dataset.k] = true;
      b.classList.add('on');
    }
  };
  pad.addEventListener('pointerdown', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    e.preventDefault();
    if (b.hasPointerCapture(e.pointerId)) b.releasePointerCapture(e.pointerId);
    hold(e.pointerId, b);
  });
  window.addEventListener('pointermove', (e) => {
    if (!held.has(e.pointerId)) return;
    const at = document.elementFromPoint(e.clientX, e.clientY);
    const b = at && at.closest('.pad button');
    if (b) hold(e.pointerId, b);
  });
  for (const type of ['pointerup', 'pointercancel']) window.addEventListener(type, (e) => hold(e.pointerId, null));
  pad.addEventListener('contextmenu', (e) => e.preventDefault());

  host.addEventListener('click', (e) => {
    if (!scene) return;
    const r = host.getBoundingClientRect();
    const z = scene.view.zoom;
    scene.pointer((e.clientX - r.left) / z + scene.cameras.main.scrollX, (e.clientY - r.top) / z);
  });

  const tip = document.createElement('span');
  tip.className = 'tip';
  tip.setAttribute('aria-hidden', 'true');
  stage.append(tip);
  const name = (g) => {
    const show = Boolean(g && g.a.dataset.name && scene && !scene.cap && !scene.leaving);
    tip.classList.toggle('on', show);
    host.style.cursor = g ? 'pointer' : '';
    if (!show) return;
    const z = scene.view.zoom;
    tip.textContent = g.a.dataset.name;
    tip.style.setProperty('--c', scarf(g.form));
    const half = tip.offsetWidth / 2 + 4;
    tip.style.left = clamp((g.x - scene.cameras.main.scrollX) * z, half, Math.max(half, stage.clientWidth - half)) + 'px';
    tip.style.top = (FLOOR - 34) * z + 'px';
  };
  stage.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse' || !scene) return;
    const at = links.indexOf(e.target.closest('.gate'));
    if (at >= 0) {
      name(gates[at]);
      return;
    }
    const r = host.getBoundingClientRect();
    const z = scene.view.zoom;
    name(e.target.closest('#game') && scene.gateAt((e.clientX - r.left) / z + scene.cameras.main.scrollX, (e.clientY - r.top) / z));
  });
  stage.addEventListener('pointerleave', () => name(null));

  let drag = null;
  stage.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' || !scene || e.target.closest('.pad')) return;
    drag = { id: e.pointerId, x: e.clientX, cam: scene.camX, on: false };
  });
  stage.addEventListener('pointermove', (e) => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = drag.x - e.clientX;
    if (!drag.on && Math.abs(dx) < 8) return;
    drag.on = true;
    const max = Math.max(0, scene.worldW - scene.view.w);
    scene.look = clamp(drag.cam + dx / scene.view.zoom, 0, max);
  });
  for (const type of ['pointerup', 'pointercancel']) stage.addEventListener(type, () => { drag = null; });

  links.forEach((a, i) => {
    a.addEventListener('click', (e) => {
      if (!scene || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      scene.travel(gates[i]);
    });
    a.addEventListener('focus', () => {
      focusGate = gates[i];
    });
    a.addEventListener('blur', () => {
      if (focusGate === gates[i]) focusGate = null;
    });
  });

  if (menu) {
    menu.querySelectorAll('nav a').forEach((a, i) => {
      a.addEventListener('click', (e) => {
        if (!scene || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        menu.open = false;
        const r = host.getBoundingClientRect();
        if (r.bottom - menu.getBoundingClientRect().bottom < r.height / 2) return;
        e.preventDefault();
        scene.travel(gates[i]);
      });
    });
  }

  const v = layout();
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent: host,
    width: v.w,
    height: H,
    pixelArt: true,
    preserveDrawingBuffer: true,
    roundPixels: true,
    backgroundColor: skyBands[0],
    banner: false,
    audio: { noAudio: true },
    input: { keyboard: false, gamepad: false, mouse: false, touch: false },
    scale: { mode: Phaser.Scale.NONE, zoom: v.zoom },
    scene: Street,
  });

  let resizeTimer = 0;
  let lastWidth = stage.clientWidth;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      if (!scene || (touch.matches && stage.clientWidth === lastWidth)) return;
      lastWidth = stage.clientWidth;
      scene.relayout(false);
    }, 150);
  });

  window.aladuStage = (form, sky) => {
    if (scene) scene.switchPage(form, sky);
  };

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      const en = entries[entries.length - 1];
      active = en.intersectionRatio >= 0.35;
      if (!game.loop) return;
      if (en.isIntersecting) game.loop.wake();
      else game.loop.sleep();
    }, { threshold: [0, 0.35, 0.7] }).observe(stage);
  }
})();
