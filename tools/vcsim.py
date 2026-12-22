import sys, os, struct, zlib, argparse

NTSC = [
0x000000,0x404040,0x6c6c6c,0x909090,0xb0b0b0,0xc8c8c8,0xdcdcdc,0xececec,
0x444400,0x646410,0x848424,0xa0a034,0xb8b840,0xd0d050,0xe8e85c,0xfcfc68,
0x702800,0x844414,0x985c28,0xac783c,0xbc8c4c,0xcca05c,0xdcb468,0xecc878,
0x841800,0x983418,0xac5030,0xc06848,0xd0805c,0xe09470,0xeca880,0xfcbc94,
0x880000,0x9c2020,0xb03c3c,0xc05858,0xd07070,0xe08888,0xeca0a0,0xfcb4b4,
0x78005c,0x8c2074,0xa03c88,0xb0589c,0xc070b0,0xd084c0,0xdc9cd0,0xecb0e0,
0x480078,0x602090,0x783ca4,0x8c58b8,0xa070cc,0xb484dc,0xc49cec,0xd4b0fc,
0x140084,0x302098,0x4c3cac,0x6858c0,0x7c70d0,0x9488e0,0xa8a0ec,0xbcb4fc,
0x000088,0x1c209c,0x3840b0,0x505cc0,0x6874d0,0x7c8ce0,0x90a4ec,0xa4b8fc,
0x00187c,0x1c3890,0x3854a8,0x5070bc,0x6888cc,0x7c9cdc,0x90b4ec,0xa4c8fc,
0x002c5c,0x1c4c78,0x386890,0x5084ac,0x689cc0,0x7cb4d4,0x90cce8,0xa4e0fc,
0x003c2c,0x1c5c48,0x387c64,0x509c80,0x68b494,0x7cd0ac,0x90e4c0,0xa4fcd4,
0x003c00,0x205c20,0x407c40,0x5c9c5c,0x74b474,0x8cd08c,0xa4e4a4,0xb8fcb8,
0x143800,0x345c1c,0x507c38,0x6c9850,0x84b468,0x9ccc7c,0xb4e490,0xc8fca4,
0x2c3000,0x4c501c,0x687034,0x848c4c,0x9ca864,0xb4c078,0xccd488,0xe0ec9c,
0x442800,0x644818,0x846830,0xa08444,0xb89c58,0xd0b46c,0xe8cc7c,0xfce08c]

PAL = [
0x0b0b0b,0x333333,0x595959,0x7b7b7b,0x999999,0xb6b6b6,0xcfcfcf,0xe6e6e6,
0x0b0b0b,0x333333,0x595959,0x7b7b7b,0x999999,0xb6b6b6,0xcfcfcf,0xe6e6e6,
0x3b2400,0x664700,0x8b7000,0xac9200,0xc5ae36,0xdec85e,0xf7e27f,0xfff19e,
0x004500,0x006f00,0x3b9200,0x65b009,0x85ca3d,0xa3e364,0xbffc84,0xd5ffa5,
0x590000,0x802700,0xa15700,0xbc7937,0xd6985f,0xeeb381,0xffce9e,0xffdcbd,
0x004900,0x007200,0x169216,0x45af45,0x6bc96b,0x8be38b,0xa9fba9,0xc5ffc5,
0x640012,0x890821,0xa73d4d,0xc26472,0xdc8491,0xf4a3ae,0xffbeca,0xffdae0,
0x003d29,0x006a48,0x048e63,0x3caa84,0x62c5a2,0x83dfbe,0xa1f8d9,0xbeffe9,
0x550046,0x88006e,0xa5318d,0xc159aa,0xda7cc5,0xf39adf,0xffb9f3,0xffd4f6,
0x003651,0x005a7d,0x117e9c,0x429cb8,0x68b7d2,0x88d2eb,0xa6ebff,0xc3ffff,
0x4c007c,0x75009d,0x932eb8,0xaf57d2,0xca7aeb,0xe499ff,0xecb7ff,0xf3d4ff,
0x002d83,0x003ea4,0x2d65bf,0x5685da,0x79a2f2,0x99bfff,0xb7dbff,0xd3f5ff,
0x220096,0x5200b6,0x7538cf,0x945fe8,0xb181ff,0xc5a0ff,0xd6bdff,0xe8daff,
0x00009a,0x241db6,0x504ad0,0x746fe9,0x928eff,0xb1adff,0xcecaff,0xe9e5ff,
0x0b0b0b,0x333333,0x595959,0x7b7b7b,0x999999,0xb6b6b6,0xcfcfcf,0xe6e6e6,
0x0b0b0b,0x333333,0x595959,0x7b7b7b,0x999999,0xb6b6b6,0xcfcfcf,0xe6e6e6]

SECAM = [0x000000, 0x2121ff, 0xf03c79, 0xff50ff, 0x7fff00, 0x7fffff, 0xffff3f, 0xffffff] * 16

PALETTES = {'NTSC': NTSC, 'PAL': PAL, 'PAL60': PAL, 'SECAM': SECAM, 'PALN': NTSC}
TV_LINES = {'NTSC': 262, 'PAL': 312, 'PAL60': 262, 'SECAM': 312, 'PALN': 312}
TV_NAMES = ['NTSC', 'PAL', 'PAL60', 'SECAM', 'PALN']
TV_TOP = {'NTSC': 0, 'PAL': 25, 'PAL60': 0, 'SECAM': 25, 'PALN': 25}
MAX_LINES = 312


def tv_of(syms):
    return TV_NAMES[syms.get('TV_ID', 0)]

def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)

class Cart:
    def __init__(self, data, start_bank=None):
        self.data = data
        n = len(data)
        if n == 4096:
            self.banks, self.hot = 1, None
        elif n == 8192:
            self.banks, self.hot = 2, 0x1FF8
        elif n == 16384:
            self.banks, self.hot = 4, 0x1FF6
        elif n == 32768:
            self.banks, self.hot = 8, 0x1FF4
        else:
            raise ValueError('unsupported ROM size: %d' % n)
        self.bank = self.banks - 1 if start_bank is None else start_bank
        self.switches = 0

    def access(self, a):
        a &= 0x1FFF
        if self.hot is not None and self.hot <= a < self.hot + self.banks:
            self.bank = a - self.hot
            self.switches += 1

    def read(self, a):
        self.access(a)
        return self.data[self.bank * 4096 + (a & 0xFFF)]

class TIA:
    def __init__(self, sim):
        self.sim = sim
        self.reg = [0] * 64
        self.grp0n = self.grp0o = self.grp1n = self.grp1o = 0
        self.enabln = self.enablo = 0
        self.pos = [0, 0, 0, 0, 0]
        self.hm = [0, 0, 0, 0, 0]
        self.render = False
        self.frame = [[0] * 160 for _ in range(MAX_LINES)]
        self.cc_done = 0
        self.line_hblank = {}
        self._half = {}
        self.wraps = {}
        self.late = None
        self.vsync = False
        self.frame_start_cc = 0
        self.lines_last_frame = 0
        self.frames = 0
        self.warn = []
        self.inpt = [0x80] * 6
        self.cx = [0] * 8

    def _player_pixel(self, which, x):
        nus = self.reg[0x04 + which] & 7
        g = (self.grp0o if self.reg[0x25] & 1 else self.grp0n) if which == 0 else \
            (self.grp1o if self.reg[0x26] & 1 else self.grp1n)
        if not g:
            return False
        refl = self.reg[0x0B + which] & 8
        p = self.pos[which]
        scale = 1
        offs = (0,)
        if nus == 1: offs = (0, 16)
        elif nus == 2: offs = (0, 32)
        elif nus == 3: offs = (0, 16, 32)
        elif nus == 4: offs = (0, 64)
        elif nus == 5: scale = 2
        elif nus == 6: offs = (0, 32, 64)
        elif nus == 7: scale = 4
        if scale > 1: p += 1
        for o in offs:
            dx = (x - p - o) % 160
            if dx < 8 * scale:
                b = dx // scale
                bit = b if refl else 7 - b
                if g >> bit & 1:
                    return True
        return False

    def _missile_pixel(self, which, x):
        if not (self.reg[0x1D + which] & 2) or self.reg[0x28 + which] & 2:
            return False
        nus = self.reg[0x04 + which]
        size = 1 << ((nus >> 4) & 3)
        mode = nus & 7
        offs = (0,)
        if mode == 1: offs = (0, 16)
        elif mode == 2: offs = (0, 32)
        elif mode == 3: offs = (0, 16, 32)
        elif mode == 4: offs = (0, 64)
        elif mode == 6: offs = (0, 32, 64)
        p = self.pos[2 + which]
        for o in offs:
            if (x - p - o) % 160 < size:
                return True
        return False

    def _ball_pixel(self, x):
        en = self.enablo if self.reg[0x27] & 1 else self.enabln
        if not (en & 2):
            return False
        size = 1 << ((self.reg[0x0A] >> 4) & 3)
        return (x - self.pos[4]) % 160 < size

    def _pf_pixel(self, x):
        col = x >> 2
        if col >= 20:
            col = 39 - col if self.reg[0x0A] & 1 else col - 20
        if col < 4:
            return (self.reg[0x0D] >> (4 + col)) & 1
        if col < 12:
            return (self.reg[0x0E] >> (11 - col)) & 1
        return (self.reg[0x0F] >> (col - 12)) & 1

    def _pmask(self, which):
        g = (self.grp0o if self.reg[0x25] & 1 else self.grp0n) if which == 0 else \
            (self.grp1o if self.reg[0x26] & 1 else self.grp1n)
        if not g:
            return 0
        nus = self.reg[0x04 + which] & 7
        refl = self.reg[0x0B + which] & 8
        scale, offs = 1, (0,)
        if nus == 1: offs = (0, 16)
        elif nus == 2: offs = (0, 32)
        elif nus == 3: offs = (0, 16, 32)
        elif nus == 4: offs = (0, 64)
        elif nus == 5: scale = 2
        elif nus == 6: offs = (0, 32, 64)
        elif nus == 7: scale = 4
        m = 0
        p = self.pos[which] + (1 if scale > 1 else 0)
        for o in offs:
            for b in range(8 * scale):
                bit = (b // scale) if refl else 7 - (b // scale)
                if g >> bit & 1:
                    m |= 1 << ((p + o + b) % 160)
        return m

    def _mmask(self, which):
        if not (self.reg[0x1D + which] & 2) or self.reg[0x28 + which] & 2:
            return 0
        nus = self.reg[0x04 + which]
        size = 1 << ((nus >> 4) & 3)
        mode = nus & 7
        offs = (0,)
        if mode == 1: offs = (0, 16)
        elif mode == 2: offs = (0, 32)
        elif mode == 3: offs = (0, 16, 32)
        elif mode == 4: offs = (0, 64)
        elif mode == 6: offs = (0, 32, 64)
        m = 0
        for o in offs:
            for b in range(size):
                m |= 1 << ((self.pos[2 + which] + o + b) % 160)
        return m

    def _blmask(self):
        en = self.enablo if self.reg[0x27] & 1 else self.enabln
        if not (en & 2):
            return 0
        size = 1 << ((self.reg[0x0A] >> 4) & 3)
        m = 0
        for b in range(size):
            m |= 1 << ((self.pos[4] + b) % 160)
        return m

    def _pfmask(self):
        m = 0
        for x in range(0, 160, 4):
            if self._pf_pixel(x):
                m |= 0xF << x
        return m

    def _collide(self, x0, x1):
        p0 = self._pmask(0); p1 = self._pmask(1)
        m0 = self._mmask(0); m1 = self._mmask(1)
        bl = self._blmask()
        if not (p0 or p1 or m0 or m1 or bl):
            return
        rng = ((1 << (x1 - x0)) - 1) << x0
        for n, m in (('P0', p0), ('P1', p1), ('M0', m0), ('M1', m1), ('BL', bl)):
            if m & 0xFF and m >> 152:
                k = n, self.frames, (self.cc_done - self.frame_start_cc) // 228
                d = self._half.get(k, 0) | bool(m & rng & 0xFF) | 2 * bool((m & rng) >> 152)
                self._half = {k: d}
                if d == 3:
                    self.wraps[n, k[2]] = self.pos[:]
        p0 &= rng; p1 &= rng; m0 &= rng; m1 &= rng; bl &= rng
        pf = self._pfmask() & rng
        cx = self.cx
        def t(i, bit, a, b):
            if a & b:
                cx[i] |= bit
        t(0, 0x80, m0, p1); t(0, 0x40, m0, p0)
        t(1, 0x80, m1, p0); t(1, 0x40, m1, p1)
        t(2, 0x80, p0, pf); t(2, 0x40, p0, bl)
        t(3, 0x80, p1, pf); t(3, 0x40, p1, bl)
        t(4, 0x80, m0, pf); t(4, 0x40, m0, bl)
        t(5, 0x80, m1, pf); t(5, 0x40, m1, bl)
        t(6, 0x80, bl, pf)
        t(7, 0x80, p0, p1); t(7, 0x40, m0, m1)

    def advance(self, cc_target):
        cc = self.cc_done
        while cc < cc_target:
            if self.late and cc >= self.late[0]:
                for i, n in enumerate(self.late[1]):
                    self.pos[i] = (self.pos[i] - n) % 160
                self.late = None
            line = (cc - self.frame_start_cc) // 228
            h = (cc - self.frame_start_cc) % 228
            if h < 68:
                step = min(68 - h, cc_target - cc)
                cc += step
                continue
            end = min(228 - h, cc_target - cc)
            x0 = h - 68
            vis = 0 <= line < MAX_LINES and not (self.reg[0x01] & 2)
            if vis:
                xs = x0
                if xs < 8 and self.line_hblank.get(line):
                    xs = min(8, x0 + end)
                if xs < x0 + end:
                    self._collide(xs, x0 + end)
                if self.render:
                    for x in range(x0, x0 + end):
                        self.frame[line][x] = self._pixel(x, line)
            cc += end
        self.cc_done = cc_target

    def _pixel(self, x, line):
        r = self.reg
        if r[0x01] & 2:
            return 0
        if x < 8 and self.line_hblank.get(line):
            return 0
        ctrl = r[0x0A]
        pf = self._pf_pixel(x)
        bl = self._ball_pixel(x)
        p0 = self._player_pixel(0, x)
        m0 = self._missile_pixel(0, x)
        p1 = self._player_pixel(1, x)
        m1 = self._missile_pixel(1, x)
        if ctrl & 2 and pf:
            pfcol = r[0x06] if x < 80 else r[0x07]
        else:
            pfcol = r[0x08]
        if ctrl & 4:
            if pf or bl: return pfcol
            if p0 or m0: return r[0x06]
            if p1 or m1: return r[0x07]
            return r[0x09]
        if p0 or m0: return r[0x06]
        if p1 or m1: return r[0x07]
        if pf or bl: return pfcol
        return r[0x09]

    def hpos(self, cc):
        return (cc - self.frame_start_cc) % 228

    def write(self, a, v, cc):
        a &= 0x3F
        self.advance(cc)
        r = self.reg
        h = self.hpos(cc)
        line = (cc - self.frame_start_cc) // 228
        if a == 0x00:
            on = bool(v & 2)
            if on and not self.vsync:
                pass
            if (not on) and self.vsync:
                lines = (cc - self.frame_start_cc) // 228
                self.lines_last_frame = lines
                self.frames += 1
                self.sim.on_frame_end(lines)
                self.frame_start_cc = cc - h + 228 if h else cc
                self.frame_start_cc = cc - h
                self.line_hblank = {}
                self.frame = [[0] * 160 for _ in range(MAX_LINES)]
                self.cc_done = max(self.cc_done, self.frame_start_cc)
            self.vsync = on
            r[a] = v
            return
        if a == 0x02:
            self.sim.wsync = True
            return
        if a == 0x03:
            return
        if a == 0x10 or a == 0x11 or a == 0x12 or a == 0x13 or a == 0x14:
            idx = a - 0x10
            if h < 68:
                p = 3 if idx < 2 else 2
            else:
                p = (h - 68 + (5 if idx < 2 else 4)) % 160
            self.pos[idx] = p
            return
        if a == 0x1B:
            self.grp0n = v
            self.grp1o = self.grp1n
            return
        if a == 0x1C:
            self.grp1n = v
            self.grp0o = self.grp0n
            self.enablo = self.enabln
            return
        if a == 0x1F:
            self.enabln = v
            r[a] = v
            return
        if 0x20 <= a <= 0x24:
            hv = (v >> 4) & 0xF
            if hv >= 8:
                hv -= 16
            self.hm[a - 0x20] = hv
            r[a] = v
            return
        if a == 0x2A and h in (219, 222):
            self.late = (cc - h + 228, [(n & 15) ^ 8 for n in self.hm])
            return
        if a == 0x2A:
            if h >= 68 - 3 * 4 and not (h < 9):
                self.warn.append('HMOVE outside the start of the line (h=%d, line %d)' % (h, line))
            for i in range(5):
                self.pos[i] = (self.pos[i] - self.hm[i]) % 160
            if h < 68:
                self.line_hblank[line] = True
            return
        if a == 0x2B:
            self.hm = [0, 0, 0, 0, 0]
            for i in range(0x20, 0x25):
                r[i] = 0
            return
        if a == 0x2C:
            self.cx = [0] * 8
            return
        r[a] = v

    def read(self, a):
        a &= 0x0F
        if a < 8:
            self.advance(self.sim.cyc * 3)
            return self.cx[a]
        if 0x08 <= a <= 0x0D:
            return self.inpt[a - 0x08]
        return 0

class RIOT:
    def __init__(self):
        self.ram = [0] * 128
        self.swcha = 0xFF
        self.swchb = 0x0B
        self.timer = 0
        self.interval = 1024
        self.set_cycle = 0
        self.expired = False

    def set_timer(self, val, interval, cyc):
        self.timer = val
        self.interval = interval
        self.set_cycle = cyc


class Sim:
    def __init__(self, rom, start_bank=None):
        self.cart = Cart(rom, start_bank)
        self.set_tv('NTSC')
        self.tia = TIA(self)
        self.riot = RIOT()
        self.cyc = 0
        self.wsync = False
        self.A = self.X = self.Y = 0
        self.S = 0xFD
        self.P = 0x24
        self.frame_lines = []
        self.pc = self.read16(0xFFFC)
        self.ins_count = 0
        self.trap = None

    def on_frame_end(self, lines):
        self.frame_lines.append(lines)

    def read(self, a):
        a &= 0x1FFF
        if a & 0x1000:
            return self.cart.read(a)
        if not (a & 0x80):
            return self.tia.read(a)
        if not (a & 0x200):
            return self.riot.ram[a & 0x7F]
        r = a & 0x7
        if r == 0: return self.riot.swcha
        if r == 2: return self.riot.swchb
        if r == 4 or r == 6:
            return self._intim()
        if r == 5 or r == 7:
            return 0x80 if self._expired() else 0
        return 0

    def _expired(self):
        el = self.cyc - self.riot.set_cycle
        return el > self.riot.timer * self.riot.interval

    def _intim(self):
        el = self.cyc - self.riot.set_cycle
        lim = self.riot.timer * self.riot.interval
        if el <= lim:
            return (self.riot.timer - (el + self.riot.interval - 1) // self.riot.interval) & 0xFF if el else self.riot.timer
        return (-(el - lim)) & 0xFF

    def write(self, a, v, off):
        a &= 0x1FFF
        if a & 0x1000:
            self.cart.access(a)
            return
        if not (a & 0x80):
            self.tia.write(a, v, (self.cyc + off) * 3)
            return
        if not (a & 0x200):
            self.riot.ram[a & 0x7F] = v
            return
        r = a & 0x17
        if a & 0x14 == 0x14:
            iv = {0: 1, 1: 8, 2: 64, 3: 1024}[a & 3]
            self.riot.set_timer(v, iv, self.cyc + off)
            return

    def read16(self, a):
        return self.read(a) | (self.read(a + 1) << 8)

    def setnz(self, v):
        self.P = (self.P & 0x7D) | (v & 0x80) | (0 if v else 2)

    def push(self, v):
        self.riot.ram[self.S & 0x7F] = v & 0xFF
        self.S = (self.S - 1) & 0xFF

    def pull(self):
        self.S = (self.S + 1) & 0xFF
        return self.riot.ram[self.S & 0x7F]

    def step(self):
        pc = self.pc
        op = self.read(pc)
        self.ins_count += 1
        fn = OPS.get(op)
        if fn is None:
            raise RuntimeError('invalid opcode $%02X at $%04X (bank %d)' % (op, pc, self.cart.bank))
        cyc = fn(self, pc)
        self.cyc += cyc
        if self.wsync:
            self.wsync = False
            rem = self.cyc % 76
            if rem:
                self.cyc += 76 - rem
        self.tia.advance(self.cyc * 3)

    def run_frames(self, n, render_last=False, max_cycles_per_frame=200000):
        target = len(self.frame_lines) + n
        start = self.cyc
        while len(self.frame_lines) < target:
            if render_last and len(self.frame_lines) == target - 1:
                self.tia.render = True
            self.step()
            if self.cyc - start > max_cycles_per_frame * n:
                raise RuntimeError('no VSYNC (hung?) PC=$%04X bank %d' % (self.pc, self.cart.bank))
        self.tia.render = False

    def set_tv(self, tv):
        self.tv = tv
        self.palette = PALETTES[tv]
        self.top = TV_TOP[tv]
        self.bottom = TV_LINES[tv] - TV_LINES['NTSC'] - self.top

    def snapshot(self, path, scale=2):
        fr = self.tia.last_rendered if hasattr(self.tia, 'last_rendered') else None
        rows = []
        src = self.last_frame_pixels
        for y in range(len(src)):
            row = []
            for c in src[y]:
                rgb = self.palette[(c >> 1) & 0x7F]
                px = [(rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255]
                row.extend(px * scale)
            rows.append(row)
        write_png(path, 160 * scale, len(src), rows)


OPS = {}

def _zp(s, pc): return s.read(pc + 1)
def _abs(s, pc): return s.read(pc + 1) | (s.read(pc + 2) << 8)

def make_ops():
    def adc(s, v):
        if s.P & 8:
            c = s.P & 1
            lo = (s.A & 0xF) + (v & 0xF) + c
            hi = (s.A >> 4) + (v >> 4)
            if lo > 9:
                lo += 6
                hi += 1
            res_bin = s.A + v + c
            z = (res_bin & 0xFF) == 0
            n = hi & 8
            vflag = (~(s.A ^ v) & (s.A ^ (hi << 4)) & 0x80)
            if hi > 9:
                hi += 6
            cout = hi > 15
            s.A = ((hi << 4) | (lo & 0xF)) & 0xFF
            s.P = (s.P & 0x3C) | (0x80 if n else 0) | (0x40 if vflag else 0) | (2 if z else 0) | (1 if cout else 0)
            return
        r = s.A + v + (s.P & 1)
        vflag = (~(s.A ^ v) & (s.A ^ r) & 0x80)
        s.P = (s.P & 0xBE) | (1 if r > 0xFF else 0) | (0x40 if vflag else 0)
        s.A = r & 0xFF
        s.setnz(s.A)

    def sbc(s, v):
        if s.P & 8:
            c = s.P & 1
            r = s.A - v - (1 - c)
            lo = (s.A & 0xF) - (v & 0xF) - (1 - c)
            hi = (s.A >> 4) - (v >> 4)
            if lo < 0:
                lo -= 6
                hi -= 1
            if hi < 0:
                hi -= 6
            vflag = ((s.A ^ v) & (s.A ^ r) & 0x80)
            s.P = (s.P & 0x3C) | (1 if r >= 0 else 0) | (0x40 if vflag else 0)
            s.A = ((hi << 4) | (lo & 0xF)) & 0xFF
            s.setnz(r & 0xFF)
            return
        adc(s, v ^ 0xFF)

    def cmp(s, reg, v):
        r = reg - v
        s.P = (s.P & 0x7C) | (1 if r >= 0 else 0) | (r & 0x80) | (2 if (r & 0xFF) == 0 else 0)

    def m_imm(s, pc): return s.read(pc + 1), 0, 2
    def m_zp(s, pc): return s.read(s.read(pc + 1)), 0, 2
    def m_zpx(s, pc): return s.read((s.read(pc + 1) + s.X) & 0xFF), 0, 2
    def m_zpy(s, pc): return s.read((s.read(pc + 1) + s.Y) & 0xFF), 0, 2
    def m_abs(s, pc): return s.read(_abs(s, pc)), 0, 3
    def m_absx(s, pc):
        b = _abs(s, pc); a = (b + s.X) & 0xFFFF
        return s.read(a), (1 if (a ^ b) & 0xFF00 else 0), 3
    def m_absy(s, pc):
        b = _abs(s, pc); a = (b + s.Y) & 0xFFFF
        return s.read(a), (1 if (a ^ b) & 0xFF00 else 0), 3
    def m_indx(s, pc):
        z = (s.read(pc + 1) + s.X) & 0xFF
        a = s.read(z) | (s.read((z + 1) & 0xFF) << 8)
        return s.read(a), 0, 2
    def m_indy(s, pc):
        z = s.read(pc + 1)
        b = s.read(z) | (s.read((z + 1) & 0xFF) << 8)
        a = (b + s.Y) & 0xFFFF
        return s.read(a), (1 if (a ^ b) & 0xFF00 else 0), 2

    def a_zp(s, pc): return s.read(pc + 1), 2
    def a_zpx(s, pc): return (s.read(pc + 1) + s.X) & 0xFF, 2
    def a_zpy(s, pc): return (s.read(pc + 1) + s.Y) & 0xFF, 2
    def a_abs(s, pc): return _abs(s, pc), 3
    def a_absx(s, pc): return (_abs(s, pc) + s.X) & 0xFFFF, 3
    def a_absy(s, pc): return (_abs(s, pc) + s.Y) & 0xFFFF, 3
    def a_indx(s, pc):
        z = (s.read(pc + 1) + s.X) & 0xFF
        return s.read(z) | (s.read((z + 1) & 0xFF) << 8), 2
    def a_indy(s, pc):
        z = s.read(pc + 1)
        b = s.read(z) | (s.read((z + 1) & 0xFF) << 8)
        return (b + s.Y) & 0xFFFF, 2

    rmodes = {'imm': (m_imm, 2), 'zp': (m_zp, 3), 'zpx': (m_zpx, 4), 'zpy': (m_zpy, 4),
              'abs': (m_abs, 4), 'absx': (m_absx, 4), 'absy': (m_absy, 4),
              'indx': (m_indx, 6), 'indy': (m_indy, 5)}
    wmodes = {'zp': (a_zp, 3), 'zpx': (a_zpx, 4), 'zpy': (a_zpy, 4), 'abs': (a_abs, 4),
              'absx': (a_absx, 5), 'absy': (a_absy, 5), 'indx': (a_indx, 6), 'indy': (a_indy, 6)}
    rmwmodes = {'zp': (a_zp, 5), 'zpx': (a_zpx, 6), 'abs': (a_abs, 6), 'absx': (a_absx, 7)}

    def reader(opfn, mode):
        mf, base = rmodes[mode]
        def f(s, pc):
            v, extra, ln = mf(s, pc)
            s.pc = (pc + ln) & 0xFFFF
            opfn(s, v)
            return base + extra
        return f

    def writer(getv, mode):
        af, base = wmodes[mode]
        def f(s, pc):
            a, ln = af(s, pc)
            s.pc = (pc + ln) & 0xFFFF
            s.write(a, getv(s), base)
            return base
        return f

    def rmw(opfn, mode):
        af, base = rmwmodes[mode]
        def f(s, pc):
            a, ln = af(s, pc)
            s.pc = (pc + ln) & 0xFFFF
            v = s.read(a)
            nv = opfn(s, v)
            s.write(a, nv, base)
            return base
        return f

    def lda(s, v): s.A = v; s.setnz(v)
    def ldx(s, v): s.X = v; s.setnz(v)
    def ldy(s, v): s.Y = v; s.setnz(v)
    def ora(s, v): s.A |= v; s.setnz(s.A)
    def and_(s, v): s.A &= v; s.setnz(s.A)
    def eor(s, v): s.A ^= v; s.setnz(s.A)
    def cmpa(s, v): cmp(s, s.A, v)
    def cpx(s, v): cmp(s, s.X, v)
    def cpy(s, v): cmp(s, s.Y, v)
    def bit(s, v):
        s.P = (s.P & 0x3D) | (v & 0xC0) | (0 if (s.A & v) else 2)

    def asl(s, v):
        s.P = (s.P & 0xFE) | (v >> 7); v = (v << 1) & 0xFF; s.setnz(v); return v
    def lsr(s, v):
        s.P = (s.P & 0xFE) | (v & 1); v >>= 1; s.setnz(v); return v
    def rol(s, v):
        c = s.P & 1; s.P = (s.P & 0xFE) | (v >> 7); v = ((v << 1) | c) & 0xFF; s.setnz(v); return v
    def ror(s, v):
        c = s.P & 1; s.P = (s.P & 0xFE) | (v & 1); v = (v >> 1) | (c << 7); s.setnz(v); return v
    def inc(s, v): v = (v + 1) & 0xFF; s.setnz(v); return v
    def dec(s, v): v = (v - 1) & 0xFF; s.setnz(v); return v

    table = [
        (lda, {0xA9: 'imm', 0xA5: 'zp', 0xB5: 'zpx', 0xAD: 'abs', 0xBD: 'absx', 0xB9: 'absy', 0xA1: 'indx', 0xB1: 'indy'}),
        (ldx, {0xA2: 'imm', 0xA6: 'zp', 0xB6: 'zpy', 0xAE: 'abs', 0xBE: 'absy'}),
        (ldy, {0xA0: 'imm', 0xA4: 'zp', 0xB4: 'zpx', 0xAC: 'abs', 0xBC: 'absx'}),
        (ora, {0x09: 'imm', 0x05: 'zp', 0x15: 'zpx', 0x0D: 'abs', 0x1D: 'absx', 0x19: 'absy', 0x01: 'indx', 0x11: 'indy'}),
        (and_, {0x29: 'imm', 0x25: 'zp', 0x35: 'zpx', 0x2D: 'abs', 0x3D: 'absx', 0x39: 'absy', 0x21: 'indx', 0x31: 'indy'}),
        (eor, {0x49: 'imm', 0x45: 'zp', 0x55: 'zpx', 0x4D: 'abs', 0x5D: 'absx', 0x59: 'absy', 0x41: 'indx', 0x51: 'indy'}),
        (adc, {0x69: 'imm', 0x65: 'zp', 0x75: 'zpx', 0x6D: 'abs', 0x7D: 'absx', 0x79: 'absy', 0x61: 'indx', 0x71: 'indy'}),
        (sbc, {0xE9: 'imm', 0xE5: 'zp', 0xF5: 'zpx', 0xED: 'abs', 0xFD: 'absx', 0xF9: 'absy', 0xE1: 'indx', 0xF1: 'indy'}),
        (cmpa, {0xC9: 'imm', 0xC5: 'zp', 0xD5: 'zpx', 0xCD: 'abs', 0xDD: 'absx', 0xD9: 'absy', 0xC1: 'indx', 0xD1: 'indy'}),
        (cpx, {0xE0: 'imm', 0xE4: 'zp', 0xEC: 'abs'}),
        (cpy, {0xC0: 'imm', 0xC4: 'zp', 0xCC: 'abs'}),
        (bit, {0x24: 'zp', 0x2C: 'abs'}),
    ]
    for fn, modes in table:
        for opc, md in modes.items():
            OPS[opc] = reader(fn, md)
    for opc, md in {0x85: 'zp', 0x95: 'zpx', 0x8D: 'abs', 0x9D: 'absx', 0x99: 'absy', 0x81: 'indx', 0x91: 'indy'}.items():
        OPS[opc] = writer(lambda s: s.A, md)
    for opc, md in {0x86: 'zp', 0x96: 'zpy', 0x8E: 'abs'}.items():
        OPS[opc] = writer(lambda s: s.X, md)
    for opc, md in {0x84: 'zp', 0x94: 'zpx', 0x8C: 'abs'}.items():
        OPS[opc] = writer(lambda s: s.Y, md)
    for fn, base in ((asl, 0x00), (rol, 0x20), (lsr, 0x40), (ror, 0x60)):
        for off, md in ((0x06, 'zp'), (0x16, 'zpx'), (0x0E, 'abs'), (0x1E, 'absx')):
            OPS[base + off] = rmw(fn, md)
        def acc(s, pc, fn=fn):
            s.A = fn(s, s.A); s.pc = (pc + 1) & 0xFFFF; return 2
        OPS[base + 0x0A] = acc
    for fn, ops in ((inc, {0xE6: 'zp', 0xF6: 'zpx', 0xEE: 'abs', 0xFE: 'absx'}),
                    (dec, {0xC6: 'zp', 0xD6: 'zpx', 0xCE: 'abs', 0xDE: 'absx'})):
        for opc, md in ops.items():
            OPS[opc] = rmw(fn, md)

    def implied(opc, fn):
        def f(s, pc):
            s.pc = (pc + 1) & 0xFFFF
            fn(s)
            return 2
        OPS[opc] = f
    implied(0xEA, lambda s: None)
    implied(0x18, lambda s: setattr(s, 'P', s.P & 0xFE))
    implied(0x38, lambda s: setattr(s, 'P', s.P | 1))
    implied(0x58, lambda s: setattr(s, 'P', s.P & 0xFB))
    implied(0x78, lambda s: setattr(s, 'P', s.P | 4))
    implied(0xB8, lambda s: setattr(s, 'P', s.P & 0xBF))
    implied(0xD8, lambda s: setattr(s, 'P', s.P & 0xF7))
    implied(0xF8, lambda s: setattr(s, 'P', s.P | 8))
    def tx(attr_from, attr_to, flags=True):
        def g(s):
            v = getattr(s, attr_from); setattr(s, attr_to, v)
            if flags: s.setnz(v)
        return g
    implied(0xAA, tx('A', 'X')); implied(0x8A, tx('X', 'A'))
    implied(0xA8, tx('A', 'Y')); implied(0x98, tx('Y', 'A'))
    implied(0xBA, tx('S', 'X')); implied(0x9A, tx('X', 'S', False))
    implied(0xE8, lambda s: (setattr(s, 'X', (s.X + 1) & 0xFF), s.setnz(s.X)))
    implied(0xC8, lambda s: (setattr(s, 'Y', (s.Y + 1) & 0xFF), s.setnz(s.Y)))
    implied(0xCA, lambda s: (setattr(s, 'X', (s.X - 1) & 0xFF), s.setnz(s.X)))
    implied(0x88, lambda s: (setattr(s, 'Y', (s.Y - 1) & 0xFF), s.setnz(s.Y)))

    def pha(s, pc): s.push(s.A); s.pc = pc + 1; return 3
    def php(s, pc): s.push(s.P | 0x30); s.pc = pc + 1; return 3
    def pla(s, pc): s.A = s.pull(); s.setnz(s.A); s.pc = pc + 1; return 4
    def plp(s, pc): s.P = (s.pull() & 0xEF) | 0x20; s.pc = pc + 1; return 4
    OPS[0x48] = pha; OPS[0x08] = php; OPS[0x68] = pla; OPS[0x28] = plp

    def branch(mask, val):
        def f(s, pc):
            off = s.read(pc + 1)
            nxt = (pc + 2) & 0xFFFF
            if (s.P & mask) == val:
                if off >= 0x80: off -= 256
                t = (nxt + off) & 0xFFFF
                s.pc = t
                return 3 + (1 if (t ^ nxt) & 0xFF00 else 0)
            s.pc = nxt
            return 2
        return f
    OPS[0x10] = branch(0x80, 0); OPS[0x30] = branch(0x80, 0x80)
    OPS[0x50] = branch(0x40, 0); OPS[0x70] = branch(0x40, 0x40)
    OPS[0x90] = branch(0x01, 0); OPS[0xB0] = branch(0x01, 0x01)
    OPS[0xD0] = branch(0x02, 0); OPS[0xF0] = branch(0x02, 0x02)

    def jmp(s, pc): s.pc = _abs(s, pc); return 3
    def jmpi(s, pc):
        a = _abs(s, pc)
        lo = s.read(a); hi = s.read((a & 0xFF00) | ((a + 1) & 0xFF))
        s.pc = lo | (hi << 8); return 5
    def jsr(s, pc):
        t = _abs(s, pc); r = (pc + 2) & 0xFFFF
        s.push(r >> 8); s.push(r & 0xFF); s.pc = t; return 6
    def rts(s, pc):
        lo = s.pull(); hi = s.pull(); s.pc = ((hi << 8) | lo) + 1 & 0xFFFF; return 6
    def rti(s, pc):
        s.P = (s.pull() & 0xEF) | 0x20; lo = s.pull(); hi = s.pull(); s.pc = (hi << 8) | lo; return 6
    def brk(s, pc):
        raise RuntimeError('BRK at $%04X (bank %d)' % (pc, s.cart.bank))
    OPS[0x4C] = jmp; OPS[0x6C] = jmpi; OPS[0x20] = jsr; OPS[0x60] = rts; OPS[0x40] = rti; OPS[0x00] = brk

make_ops()

_orig_frame_end = Sim.on_frame_end
def _on_frame_end(self, lines):
    if self.tia.render:
        self.last_frame_pixels = [row[:] for row in self.tia.frame[self.top:max(lines - self.bottom, self.top + 1)]]
    _orig_frame_end(self, lines)
Sim.on_frame_end = _on_frame_end

def load_symbols(path):
    syms = {}
    if not os.path.exists(path):
        return syms
    for ln in open(path, encoding='latin-1'):
        p = ln.split()
        if len(p) >= 2:
            try:
                syms[p[0]] = int(p[1], 16)
            except ValueError:
                pass
    return syms

JOY = {'right': 0x80, 'left': 0x40, 'down': 0x20, 'up': 0x10}

def apply_input(sim, held):
    sw = 0xFF
    for pl in (0, 1):
        for d in held[pl]:
            if d in JOY:
                sw &= ~(JOY[d] >> (4 * pl)) & 0xFF
    sim.riot.swcha = sw
    sim.tia.inpt[4] = 0x00 if 'fire' in held[0] else 0x80
    sim.tia.inpt[5] = 0x00 if 'fire' in held[1] else 0x80


def run_script(sim, lines, outdir, syms, quiet=False):
    held = [set(), set()]
    log = []
    for raw in lines:
        ln = raw.split('#')[0].strip()
        if not ln:
            continue
        p = ln.split()
        cmd = p[0]
        if cmd == 'frames':
            n = int(p[1])
            apply_input(sim, held)
            sim.run_frames(n)
        elif cmd == 'press':
            pl = int(p[1][1]); held[pl] |= set(p[2].split(','))
            apply_input(sim, held)
        elif cmd == 'release':
            pl = int(p[1][1])
            if p[2] == 'all': held[pl] = set()
            else: held[pl] -= set(p[2].split(','))
            apply_input(sim, held)
        elif cmd == 'tap':
            pl = int(p[1][1]); d = p[2]; n = int(p[3]) if len(p) > 3 else 1
            for _ in range(n):
                held[pl].add(d); apply_input(sim, held); sim.run_frames(3)
                held[pl].discard(d); apply_input(sim, held); sim.run_frames(3)
        elif cmd == 'switch':
            bit = {'reset': 1, 'select': 2}[p[1]]
            if p[2] == '1': sim.riot.swchb &= ~bit
            else: sim.riot.swchb |= bit
        elif cmd == 'snap':
            apply_input(sim, held)
            sim.run_frames(1, render_last=True)
            path = os.path.join(outdir, p[1] + '.png')
            sim.snapshot(path)
            log.append('snap %s (lines=%d)' % (path, sim.frame_lines[-1]))
        elif cmd == 'ram':
            names = p[1:] if len(p) > 1 else []
            out = []
            for nm in names:
                if nm in syms:
                    a = syms[nm]
                    out.append('%s=%d($%02X)' % (nm, sim.riot.ram[a & 0x7F], sim.riot.ram[a & 0x7F]))
                else:
                    out.append(nm + '=?')
            log.append('ram ' + ' '.join(out))
        elif cmd == 'lines':
            fl = sim.frame_lines[-30:]
            log.append('lines in the last frames: min=%d max=%d' % (min(fl), max(fl)))
        else:
            raise ValueError('unknown command: ' + cmd)
    return log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rom')
    ap.add_argument('--frames', type=int, default=0)
    ap.add_argument('--snap', default='')
    ap.add_argument('--out', default='.')
    ap.add_argument('--script', default='')
    ap.add_argument('--bank', type=int, default=None)
    a = ap.parse_args()
    rom = open(a.rom, 'rb').read()
    sim = Sim(rom, a.bank)
    syms = load_symbols(os.path.splitext(a.rom)[0] + '.sym')
    sim.set_tv(tv_of(syms))
    os.makedirs(a.out, exist_ok=True)
    if a.script:
        log = run_script(sim, open(a.script, encoding='utf-8').read().splitlines(), a.out, syms)
        for l in log:
            print(l)
    else:
        snaps = sorted(int(x) for x in a.snap.split(',') if x)
        done = 0
        for s in snaps:
            sim.run_frames(s - done - 1)
            sim.run_frames(1, render_last=True)
            done = s
            sim.snapshot(os.path.join(a.out, 'frame%04d.png' % s))
        if a.frames > done:
            sim.run_frames(a.frames - done)
    fl = sim.frame_lines[2:] if len(sim.frame_lines) > 2 else sim.frame_lines
    if fl:
        print('frames=%d lines/frame min=%d max=%d  instructions=%d' % (len(sim.frame_lines), min(fl), max(fl), sim.ins_count))
    for w in sim.tia.warn[:10]:
        print('WARNING:', w)

if __name__ == '__main__':
    main()
