import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcsim
import gen_assets

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build', 'test')
FRAME_LINES = 262


def tvc(c):
    return gen_assets.tv_color(c)


class Bot:
    def __init__(self, rom_path, menu='story'):
        self.romfile = rom_path
        self.rom = open(rom_path, 'rb').read()
        self.syms = vcsim.load_symbols(os.path.splitext(rom_path)[0] + '.sym')
        self.sim = vcsim.Sim(self.rom)
        self.sim.set_tv(vcsim.tv_of(self.syms))
        global FRAME_LINES
        FRAME_LINES = vcsim.TV_LINES[self.sim.tv]
        gen_assets.TV = self.sim.tv
        self.held = set()
        self.held2 = set()
        self.n = 0
        if menu == 'story':
            self.start_story()

    def start_story(self):
        self.wait(3)
        self.step(['fire'])
        self.step()
        self.poke('frame', 0)
        self.poke('seed', 0, 1)

    def start_versus(self):
        self.wait(3)
        self.step(['down'])
        self.wait(2)
        self.step(['fire'])
        self.step()

    def ram(self, nm, off=0):
        return self.sim.riot.ram[self.syms[nm] - 0x80 + off]

    def sym(self, nm):
        return self.syms[nm]

    def sram(self, nm):
        v = self.ram(nm)
        return v - 256 if v >= 128 else v

    def poke(self, nm, v, off=0):
        self.sim.riot.ram[self.syms[nm] - 0x80 + off] = v & 0xFF

    def step(self, keys=(), snap=None, keys2=()):
        self.held = set(keys)
        self.held2 = set(keys2)
        vcsim.apply_input(self.sim, [self.held, self.held2])
        self.sim.run_frames(1, render_last=bool(snap))
        self.n += 1
        if snap:
            os.makedirs(OUT, exist_ok=True)
            self.sim.snapshot(os.path.join(OUT, snap + '.png'))
        return self

    def wait(self, n, keys=()):
        for _ in range(n):
            self.step(keys)

    def tap(self, d, times=1, gap=3):
        for i in range(times):
            self.step([d]); self.step([d])
            if i < times - 1:
                self.wait(gap)

    def state(self):
        return dict(hx=self.ram('hx'), hy=self.ram('hy'), hstate=self.ram('hstate'),
                    hflags=self.ram('hflags'), ex=self.ram('ex'), ey=self.ram('ey'),
                    estate=self.ram('estate'), etype=self.ram('etype'), ewave=self.ram('ewave'),
                    meter=self.ram('meter'))


ES = ['NONE', 'SPAWN', 'DYING', 'MOVE', 'WARN', 'ATTACK', 'REST', 'FROZEN']
HS = {0: 'NORMAL', 1: 'DASH', 3: 'DEAD', 4: 'LADDER', 5: 'CHARGE', 0x81: 'BOOST'}
BOOST = 0x81


def grant(b, *forms):
    v = sum(1 << (f - 1) for f in forms)
    b.poke('powers', v & 0xFF)
    b.poke('powers', v >> 8, 1)


def wait_enemy(b, states=(3,), limit=400):
    for _ in range(limit):
        if b.ram('estate') in states:
            return True
        b.step()
    return False


def combat_room(b, wave=4, first_seed=1):
    lad = ladder_tables(b)['LadX']
    n = len(lad) // 2
    b.wait(5)
    room = None
    for seed in range(first_seed, first_seed + 60):
        for pos in (3, 2, 7, 6, 11, 10, 9, 5, 1):
            b.poke('etype', 0)
            b.poke('ewave', 0)
            b.poke('estate', 0)
            b.poke('seed', seed); b.poke('seed', seed * 7 & 0xFF, 1)
            b.poke('zone', 0)
            b.poke('mapPos', pos)
            b.poke('hx', 3)
            b.wait(3)
            r = b.ram('room') & 0x7F
            if r < 18 and b.ram('etype') < 3 and not lad[r] and not lad[r + n]:
                room = r
                break
        if room is not None:
            break
    b.wait(20)
    b.poke('ewave', wave)
    b.poke('etimer', 30)
    return room


def sc_sword(b):
    kills = deaths = 0
    for i in range(3000):
        if i % 600 == 0:
            if kills:
                break
            combat_room(b, first_seed=1 + i // 60)
        s = b.state()
        if s['hstate'] == 3:
            deaths += 1
            b.wait(120)
            continue
        keys = []
        if s['estate'] >= 3:
            dx = s['ex'] - s['hx']
            near = abs(dx) < 18 and s['ey'] > s['hy'] - 30
            if near and b.ram('bttl') == 0 and not (b.ram('btn') & 0x40):
                keys = ['fire']
                if s['estate'] == 4:
                    pass
            elif abs(dx) > 14:
                keys = ['right' if dx > 0 else 'left']
        b.step(keys)
        if b.ram('estate') == 2 and s['estate'] != 2:
            kills += 1
            if kills == 1:
                b.step(snap='sword_kill')
        if s['ewave'] == 0 and b.ram('estate') == 0:
            break
    b.wait(60)
    b.step(snap='sword_end')
    print('sword: kills=%d deaths=%d waves left=%d frames=%d' % (kills, deaths, b.ram('ewave'), b.n))
    return kills > 0


def sc_dash(b):
    kills = 0
    grant(b, 6)
    for i in range(3000):
        if i % 600 == 0:
            combat_room(b, first_seed=1 + i // 60)
            b.poke('meter', 16)
        s = b.state()
        if s['hstate'] == 3:
            print('dash: died (enemy state %s)' % ES[s['estate']])
            b.wait(120)
            continue
        dx = s['ex'] - s['hx']
        if s['estate'] >= 3 and -50 < dx < -10 and abs(s['ey'] - s['hy']) < 20:
            b.tap('left', 2, gap=2)
            b.step(snap='dash_mid')
            b.wait(20)
            if b.ram('estate') == 2:
                kills += 1
                print('dash: killed')
                break
        else:
            b.step(['right'] if s['hx'] < 110 else [])
    print('dash: kills=%d' % kills)
    return kills > 0


def sc_gestures(b0):
    rom = b0.romfile
    ok = True

    def fly(b):
        b.poke('meter', 16)
        y0 = b.ram('hy')
        b.tap('up'); b.wait(6)
        y1 = b.ram('hy')
        b.tap('up'); b.wait(2)
        dj = bool(b.ram('hflags') & 0x08)
        b.tap('up'); b.wait(2)
        return y1 < y0, dj, bool(b.ram('hflags') & 0x10)
    for name, forms, form, want in (('none', (), 0, False), ('all but the Angel', range(2, 11), 5, False),
                                    ('Angel, from sword', (1,), 0, True), ('Angel, from Oni', (1, 6), 6, True)):
        b = Bot(rom)
        b.wait(20)
        grant(b, *forms)
        b.poke('form', form)
        r = fly(b)
        good = r == (True, True, want)
        if want:
            b.wait(20, ['up'])
            b.step(['up'], snap='gest_fly')
            m = b.ram('meter')
            b.tap('down', 2, gap=2)
            b.wait(2)
            off = not (b.ram('hflags') & 0x10)
            b.wait(60)
            good &= off and b.ram('form') == form and m < 16 and b.ram('hy') == 159
        print('flight (%s): jump, double, fly = %s -> %s' % (name, r, 'ok' if good else 'FAILED'))
        ok &= good
    for name, forms, form, meter, want, left in (('none', (), 0, 8, 0, 8), ('Oni, from sword', (6,), 0, 8, 1, 7),
                                                 ('Oni, from Poltergeist', (4, 6), 4, 8, 1, 7), ('Oni, no energy', (6,), 0, 0, 0, 0)):
        for side in ('left', 'right'):
            b = Bot(rom)
            b.wait(20)
            grant(b, *forms)
            b.poke('form', form); b.poke('meter', meter)
            x0 = b.ram('hx')
            b.tap(side, 2, gap=2)
            st, m = b.ram('hstate'), b.ram('meter')
            b.wait(16)
            d = abs(b.ram('hx') - x0)
            good = st == want and m == left and (d > 25) == bool(want) and b.ram('form') == form
            print('dash %-5s (%s): state %s, moved %d px, meter %d -> %d: %s'
                  % (side, name, HS.get(st, st), d, meter, m, 'ok' if good else 'FAILED'))
            ok &= good
    for name, forms, form, want, left in (('none', (), 0, 0, 16), ('only the Oni', (6,), 6, 1, 15),
                                          ('Raiju, from sword', (10,), 0, BOOST, 8), ('Oni and Raiju', (6, 10), 5, BOOST, 7)):
        b = Bot(rom)
        b.wait(20)
        grant(b, *forms)
        b.poke('form', form); b.poke('meter', 16)
        b.tap('left', 3, gap=2)
        st, m = b.ram('hstate'), b.ram('meter')
        good = st == want and m == left
        print('boost (%s): state %s, meter 16 -> %d: %s' % (name, HS.get(st, st), m, 'ok' if good else 'FAILED'))
        ok &= good
    return ok


def boost_room(b, etype, hx, ex, ey=159, meter=8, seed=1):
    combat_room(b, 1, seed)
    grant(b, 10); b.poke('form', 0)
    wait_enemy(b)
    for k, v in (('etype', etype), ('ex', ex), ('ey', ey), ('estate', 3), ('etimer', 200), ('my', 0),
                 ('hx', hx), ('hy', 159), ('hvy', 0), ('hvx', 0), ('hstate', 0), ('htimer', 0),
                 ('meter', meter), ('ehp', 3)):
        b.poke(k, v)


def sc_boost(b0):
    rom = b0.romfile
    ok = True
    for side, hx, ex, want in (('right', 16, 80, 144), ('left', 130, 70, 4)):
        b = Bot(rom)
        boost_room(b, 1, hx, ex)
        b.tap(side, 3, gap=2)
        st = b.ram('hstate')
        kill = None
        xs = [b.ram('hx')]
        for i in range(60):
            b.step(snap='boost_%s%02d' % (side, i) if i < 24 and i % 4 == 0 else None)
            xs.append(b.ram('hx'))
            if kill is None and b.ram('estate') == 2:
                kill = i
            if b.ram('hstate') != BOOST:
                break
        far = max(xs) if side == 'right' else min(xs)
        v = max(abs(p - q) for p, q in zip(xs, xs[1:]))
        good = st == BOOST and kill is not None and far == want and b.ram('hstate') == 0 and b.ram('meter') == 2 and v == 6
        print('boost %-5s: state %s, x %d -> %d in %d frames (%d px/frame), killed on frame %s, meter 8 -> %d: %s'
              % (side, HS.get(st, st), xs[0], xs[-1], i + 1, v, kill, b.ram('meter'), 'ok' if good else 'FAILED'))
        ok &= good
    b = Bot(rom)
    boost_room(b, 1, 16, 140, meter=7)
    b.tap('right', 3, gap=2)
    good = b.ram('hstate') != BOOST and b.ram('meter') == 7
    print('no boost below half meter:', good)
    ok &= good
    n = stuck = dead = longest = 0
    lines = []
    for seed in range(1, 40):
        b = Bot(rom)
        combat_room(b, 0, seed)
        b.poke('ewave', 0); b.poke('estate', 0)
        for side in ('right', 'left'):
            for hy in (159, 111, 71):
                for k, v in (('hx', 12 if side == 'right' else 130), ('hy', hy), ('hvy', 0), ('hvx', 0), ('meter', 16),
                             ('hstate', BOOST), ('htimer', 0x0C),
                             ('hflags', b.ram('hflags') & 0x7F | (0x80 if side == 'left' else 0))):
                    b.poke(k, v)
                for i in range(90):
                    b.step()
                    if b.ram('hstate') != BOOST:
                        break
                longest = max(longest, i + 1)
                n += 1
                stuck += b.ram('hstate') == BOOST
                x0 = b.ram('hx')
                b.wait(20)
                dead += b.ram('hstate') == 3
        lines += b.sim.frame_lines[5:]
    badf = sum(1 for x in lines if x != FRAME_LINES)
    print('boost over %d runs: stuck %d, deaths %d, longest %d frames, bad frames %d' % (n, stuck, dead, longest, badf))
    ok &= not stuck and not dead and not badf
    b = Bot(rom)
    boost_room(b, 6, 16, 80)
    b.poke('etype', 6)
    b.tap('right', 3, gap=2)
    broke = False
    for i in range(40):
        b.step()
        broke |= b.ram('estate') == 2
    print('false wall: broke=%s, passed up to x=%d' % (broke, b.ram('hx')))
    return ok and broke and b.ram('hx') > 100


def sc_ult(b0):
    rom = b0.romfile
    res = []
    for meter, est, allp in ((16, 3, True), (15, 3, True), (16, 0, True), (16, 3, False)):
        b = Bot(rom)
        boost_room(b, 1, 16, 130, meter=meter)
        if allp:
            b.poke('powers', 0xFF); b.poke('powers', 0x83, 1)
        if not est:
            b.poke('estate', 0); b.poke('ewave', 0); b.poke('etimer', 250)
        b.step(['down']); b.step(['down'])
        b.step(['down', 'fire'], snap='ult_%d_%d_%d' % (meter, est, allp))
        b.step(['down', 'fire'])
        fl = b.ram('flash')
        b.wait(3)
        res.append((b.ram('estate'), b.ram('meter'), fl))
    print('ult: full meter -> (state, meter, flash) %s; almost full -> %s; no enemy -> %s; '
          'without every ghost -> %s' % tuple(res))
    return (res[0][:2] == (2, 2) and res[0][2] >= 20 and res[1][:2] == (3, 15) and res[2][1] == 16
            and res[3][1] == 16 and res[3][2] < 20)


def sc_unlock(b0):
    rom = b0.romfile
    ok = True
    for missing, want in ((None, True), (3, False)):
        b = Bot(rom)
        g = guard_room(b)
        forms = [f for f in range(1, 11) if f != missing]
        b.wait(2)
        boss = (b.ram('etype') & 0x0F) + 1
        grant(b, *[f for f in forms if f != boss])
        ecto_kill(b, 60)
        for _ in range(300):
            b.step()
            if b.ram('powers', 1) & 0x80 or (b.ram('powers') | b.ram('powers', 1) << 8) >> (boss - 1) & 1:
                break
        b.wait(5)
        got = bool(b.ram('powers', 1) & 0x80)
        good = got == want
        print('ult unlocked (%s): powers %02X %02X -> %s' % ('missing %s' % FORMS[missing] if missing else 'all',
              b.ram('powers'), b.ram('powers', 1), 'ok' if good else 'FAILED'))
        ok &= good
    return ok


def slash_px(b, snap):
    from PIL import Image
    im = Image.open(os.path.join(OUT, snap + '.png')).convert('RGB')
    w = b.sim.palette[tvc(0x0E) >> 1]
    w = w if isinstance(w, tuple) else ((w >> 16) & 255, (w >> 8) & 255, w & 255)
    k = im.size[0] // 160
    px = im.load()
    return {(x, y) for y in range(34, 205) for x in range(9, 160) if px[x * k, y] == w}


def sc_slash(b0):
    rom = b0.romfile
    ok = True
    for side, hx in (('right', 60), ('left', 100)):
        b = Bot(rom)
        b.poke('hx', hx)
        b.wait(2, [side])
        b.wait(6)
        x = b.ram('hx')
        shapes = []
        for i in range(9):
            b.step(['fire'] if i == 0 else [], snap='slash')
            p = slash_px(b, 'slash')
            if p:
                front = all((q[0] >= x + 4) if side == 'right' else (q[0] <= x + 3) for q in p)
                rows = {}
                for qx, qy in p:
                    rows[qy] = rows.get(qy, 0) + 1
                shapes.append((len(p), len(rows), len(set(rows.values())), front))
        good = len(shapes) >= 5 and len({s[0] for s in shapes}) == 3 and all(s[3] for s in shapes) \
            and max(s[1] for s in shapes) >= 24 and max(s[2] for s in shapes) >= 3
        print('slash %-5s: %d white frames, (pixels, lines, widths) %s -> %s'
              % (side, len(shapes), [s[:3] for s in shapes], 'ok' if good else 'FAILED'))
        ok &= good
    for side in ('right', 'left'):
        reach = []
        for d in range(8, 40, 2):
            b = Bot(rom)
            hx = 76
            boost_room(b, 6, hx, hx + d if side == 'right' else hx - d)
            b.poke('hflags', b.ram('hflags') & 0x7F | (0x80 if side == 'left' else 0))
            b.step(); b.step(['fire'])
            for _ in range(12):
                b.step()
                if b.ram('estate') == 2:
                    reach.append(d)
                    break
        print('reach to the %s (false wall, 16 px): %s' % (side, reach))
        ok &= bool(reach) and max(reach) >= 18
    return ok


def sc_survive(b):
    combat_room(b, 1)
    warned = False
    for _ in range(900):
        st = b.ram('estate')
        if st == 4:
            warned = True
            if b.ram('etimer') == 10:
                b.step(snap='warn')
                continue
        if b.ram('hstate') == 3:
            b.step(snap='dead')
            b.wait(30)
            b.step(snap='dead_sand')
            print('survive: died after %d frames; warned before=%s' % (b.n, warned))
            return warned
        b.step()
    print('survive: alive after %d frames; warned=%s' % (b.n, warned))
    return warned


FORMS = ['sword', 'angel', 'wraith', 'phantom', 'poltergeist', 'banshee',
         'oni', 'demon', 'yokai', 'hantu', 'raiju']


def arm(rom, form, meter=16, hx=60, dx=40, left=False, etype=1):
    b = Bot(rom)
    boost_room(b, etype, hx, hx + dx, meter=meter, seed=20)
    grant(b, *range(1, 11))
    b.poke('form', form)
    b.poke('hflags', 0x40 | (0x80 if left else 0))
    return b


def hold(b, ex, ey=159):
    if b.ram('estate') == 3:
        b.poke('ex', ex); b.poke('ey', ey); b.poke('etimer', 200)


def sc_powers(b0):
    rom = b0.romfile
    ok = True
    table = {0: (0, (14, 20), (40,)), 1: (0, (14, 20), (40,)), 3: (0, (14, 20), (40,)),
             5: (0, (14, 20), (40,)),
             4: (2, (30,), ()), 6: (1, (30,), (90,)), 7: (1, (24, 60, 80), ()),
             8: (2, (14, 40, 80), ()), 9: (2, (12, 18), (50,)), 10: (8, (30, 80), ())}
    lines = []
    for f, (cost, hit, miss) in table.items():
        res = []
        for left in (False, True):
            for d in hit + miss:
                hx = 130 if left else 76 if f == 6 and d == 30 else 12
                b = arm(rom, f, hx=hx, dx=-d if left else d, left=left)
                if f == 4:
                    b.poke('rng', 0)
                m0 = b.ram('meter')
                b.step(['fire'])
                m1 = b.ram('meter')
                kill = b.ram('estate') == 2
                for i in range(70):
                    hold(b, hx - d if left else hx + d)
                    b.step(snap='power_%02d_%s' % (f, FORMS[f]) if i == 7 and not left and d == hit[0] else None)
                    kill |= b.ram('estate') == 2
                good = m0 - m1 == cost and kill == (d in hit) and b.ram('hstate') != 3
                res.append((('-' if left else '+') + str(d), kill, m0 - m1, good))
                lines += b.sim.frame_lines[5:]
        good = all(r[3] for r in res)
        print('%-12s cost %d, hit at %s, missed at %s: %s'
              % (FORMS[f], cost, [r[0] for r in res if r[1]], [r[0] for r in res if not r[1]],
                 'ok' if good else 'FAILED %s' % res))
        ok &= good
    for f, need in ((4, 2), (6, 1), (7, 1), (8, 2), (9, 2), (10, 8), (2, 1)):
        b = arm(rom, f, meter=need - 1, hx=60, dx=18)
        b.step(['fire']); b.step(['fire'])
        got = b.ram('form'), b.ram('meter'), b.ram('bttl') & 0xC0
        good = got == (0, need - 1, 0x80)
        print('%-12s with %d energy: form %s, meter %d, sword hit=%s: %s'
              % (FORMS[f], need - 1, FORMS[got[0]], got[1], got[2] == 0x80, 'ok' if good else 'FAILED'))
        ok &= good
    b = arm(rom, 7, meter=5, hx=20, dx=110)
    b.poke('estate', 0); b.poke('ewave', 0); b.poke('etimer', 250)
    seq = []
    for i in range(8):
        b.step(['fire'])
        seq.append((FORMS[b.ram('form')][:3], b.ram('meter')))
        for _ in range(60):
            b.step()
            if b.ram('bttl') == 0:
                break
        b.step()
    print('demon with 5 energy:', seq)
    ok &= [s[0] for s in seq] == ['dem'] * 5 + ['swo'] * 3 and seq[4][1] == 0
    bad = sum(1 for x in lines if x != FRAME_LINES)
    print('bad frames: %d' % bad)
    return ok and not bad


def sc_shield(b0):
    rom = b0.romfile
    ok = True
    lines = []
    for left in (False, True):
        s = -1 if left else 1
        for meter in (8, 0):
            b = arm(rom, 5, meter=meter, hx=76, dx=24 * s, left=not left)
            x0 = b.ram('ex')
            near = 99
            for i in range(50):
                b.poke('estate', 3) if b.ram('estate') == 6 and i < 2 else None
                if b.ram('estate') == 3:
                    b.poke('ex', (b.ram('ex') - 2 * s) & 0xFF)
                near = min(near, abs(b.ram('ex') - 76))
                b.step(snap='aura_%s' % ('left' if left else 'right') if i == 9 and meter else None)
                if b.ram('hstate') == 3:
                    break
            alive = b.ram('hstate') != 3
            good = (alive and b.ram('estate') == 6 and b.ram('ex') != x0 and abs(b.ram('ex') - 76) > 8) if meter \
                else not alive
            print('aura, meter %d, enemy from the %s: got within %d px, hero alive=%s, enemy %s at x=%d: %s'
                  % (meter, 'left' if left else 'right', near, alive,
                     {6: 'stunned', 3: 'walking', 2: 'killed'}.get(b.ram('estate'), b.ram('estate')), b.ram('ex'),
                     'ok' if good else 'FAILED'))
            ok &= good
            lines += b.sim.frame_lines[5:]
        b = arm(rom, 5, meter=8, hx=76, dx=60 * s, left=not left)
        b.poke('my', 147); b.poke('mx', 76 + 4 + 40 * s); b.poke('mvx', (-2 * s) & 0xFF)
        for i in range(40):
            hold(b, 76 + 60 * s)
            b.step()
        alive = b.ram('hstate') != 3
        print('aura, shot from behind: hero alive=%s, shot=%d: %s' % (alive, b.ram('my'), 'ok' if alive else 'FAILED'))
        ok &= alive and b.ram('my') == 0
    b = arm(rom, 5, meter=8, hx=76, dx=16)
    b.step(['fire'])
    killed = False
    for i in range(20):
        hold(b, 92)
        b.step()
        killed |= b.ram('estate') == 2
    for k in ('estate', 'ewave', 'etype'):
        b.poke(k, 0)
    b.poke('etimer', 250); b.poke('meter', 8)
    b.wait(128)
    print('aura: the sword killed=%s; meter 8 -> %d in 128 frames' % (killed, b.ram('meter')))
    ok &= b.ram('meter') == 4 and killed
    b = arm(rom, 5, meter=4, hx=76, dx=60)
    for k in ('estate', 'ewave', 'etype'):
        b.poke(k, 0)
    b.wait(10)
    b.wait(30, ['fire'])
    ch = b.ram('hstate') == 5 and not b.ram('boostT') & 0x40
    print('aura while charging chakra: charging=%s aura=%s meter 4 -> %d' % (b.ram('hstate') == 5,
                                                                        bool(b.ram('boostT') & 0x40), b.ram('meter')))
    ok &= ch and b.ram('meter') > 4
    bad = sum(1 for x in lines if x != FRAME_LINES)
    print('bad frames: %d' % bad)
    return ok and not bad


def find_wall(b, room_want=19):
    arena(b, 'arena')
    assert b.ram('room') & 0x7F == room_want, b.ram('room')
    b.poke('hx', 24); b.poke('hy', 159); b.poke('hflags', 0x40)
    b.wait(20)


def sc_wallpass(b0):
    rom = b0.romfile
    ok = True
    for name, form, meter, cut, want in (
            ('sword', 0, 8, None, 'stops'), ('phantom without meter', 3, 0, None, 'stops'),
            ('phantom', 3, 8, None, 'passes'), ('meter runs out inside', 3, 8, 'meter', 'passes'),
            ('scarf swap inside', 3, 8, 'form', 'undone')):
        b = Bot(rom)
        find_wall(b)
        grant(b, *range(1, 11))
        b.poke('form', form); b.poke('meter', meter)
        b.wait(2)
        xs = []
        ys = set()
        for i in range(95):
            if cut and 46 <= b.ram('hx') <= 50:
                b.poke('meter', 0) if cut == 'meter' else b.poke('form', 0)
                cut = cut + ' done'
            b.step(['right'], snap='wall_%s' % form if i == 22 and meter else None)
            xs.append(b.ram('hx'))
            ys.add(b.ram('hy'))
        x = b.ram('hx')
        got = 'passes' if x > 60 else 'stops'
        if want == 'undone':
            got = 'undone' if got == 'passes' and b.ram('form') == 3 else got
        good = got == want and b.ram('hstate') != 3 and ys == {159}
        print('wall, %-26s: x 24 -> %d (%s), heights %s: %s' % (name, x, got, sorted(ys), 'ok' if good else 'FAILED'))
        ok &= good
        lines = [l for l in b.sim.frame_lines[5:] if l != FRAME_LINES]
        ok &= not lines
    b = Bot(rom); find_wall(b); grant(b, 3); b.poke('form', 3); b.poke('meter', 8)
    b.wait(128)
    print('phantom: meter 8 -> %d in 128 frames' % b.ram('meter'))
    ok &= b.ram('meter') == 6
    b = arm(rom, 3, meter=8, hx=76, dx=14)
    for i in range(30):
        b.poke('estate', 3); b.poke('etimer', 200); b.poke('ex', 80)
        b.step()
        if b.ram('hstate') == 3:
            break
    print('phantom vs enemy: died=%s' % (b.ram('hstate') == 3))
    ok &= b.ram('hstate') == 3
    return ok


def arena(b, which):
    if which == 'shrine':
        b.wait(40)
    elif which == 'umbral':
        b.wait(5)
        b.poke('zone', 5); b.poke('hx', 76)
        b.poke('roomReq', 0x41)
        b.wait(4)
        assert b.ram('room') == 21 and b.ram('etype') == 0x1A, (b.ram('room'), b.ram('etype'))
    else:
        guard_room(b)
    for k in ('etype', 'ewave', 'estate', 'my'):
        b.poke(k, 0)
    b.wait(40)
    b.poke('hx', 76); b.poke('hy', 159)
    b.poke('hflags', 0x40)
    b.wait(30)


def sc_angel(b0):
    rom = b0.romfile
    ok = True
    b = Bot(rom)
    b.wait(20)
    grant(b, 1, 4)
    b.poke('hx', 30)
    b.poke('form', 1); b.poke('meter', 16)
    b.wait(4)
    fly0 = bool(b.ram('hflags') & 0x10)
    y0 = b.ram('hy')
    b.wait(30, ['up'])
    y1 = b.ram('hy')
    b.wait(30)
    y2 = b.ram('hy')
    m0 = b.ram('meter')
    b.wait(128)
    m1 = b.ram('meter')
    good = fly0 and y1 < y0 - 20 and y2 == y1 and m0 - m1 == 8
    print('angel: flies alone=%s, rises %d -> %d, released stays at %d, meter %d -> %d in 128 frames: %s'
          % (fly0, y0, y1, y2, m0, m1, 'ok' if good else 'FAILED'))
    ok &= good
    b.poke('meter', 1)
    b.wait(90)
    good = not b.ram('hflags') & 0x10 and b.ram('hy') == 159 and b.ram('meter') == 0
    print('angel without meter: flying=%s, y=%d: %s' % (bool(b.ram('hflags') & 0x10), b.ram('hy'), 'ok' if good else 'FAILED'))
    ok &= good
    b.poke('meter', 16)
    b.wait(10)
    b.tap('down', 2, gap=2)
    b.wait(20)
    good = b.ram('form') == 4 and not b.ram('hflags') & 0x10 and b.ram('hy') == 159
    print('angel, down-down on the ground: scarf %s, flying=%s: %s'
          % (FORMS[b.ram('form')], bool(b.ram('hflags') & 0x10), 'ok' if good else 'FAILED'))
    ok &= good
    b.tap('up'); b.wait(6); b.tap('up'); b.wait(2); b.tap('up'); b.wait(2)
    fl = bool(b.ram('hflags') & 0x10)
    b.wait(60, ['down'])
    good = fl and not b.ram('hflags') & 0x10 and b.ram('hy') == 159
    print('poltergeist, up-up-up: flew=%s, landed and stopped flying=%s: %s'
          % (fl, not b.ram('hflags') & 0x10, 'ok' if good else 'FAILED'))
    ok &= good
    return ok


def sc_bubbles(b0):
    rom = b0.romfile
    ok = True
    for name, hy, want in (('on the bottom', 159, True), ('out of the water', 100, False)):
        b = Bot(rom)
        b.wait(5)
        b.poke('etype', 0); b.poke('ewave', 0); b.poke('zone', 3); b.poke('mapPos', 4); b.poke('roomReq', 0x41)
        b.wait(6)
        for k in ('etype', 'ewave', 'estate', 'my'):
            b.poke(k, 0)
        b.poke('hx', 60); b.poke('hy', hy); b.poke('hvy', 0)
        on, ys = 0, set()
        for i in range(64):
            if hy < 120:
                b.poke('hy', hy); b.poke('hvy', 0)
            b.step(snap='bubbles_%d' % i if want and i in (20, 21, 30, 31) else None)
            if b.ram('envHM'):
                on += 1
        good = (on > 10) == want
        print('bubbles %s: frames with a bubble %d: %s' % (name, on, 'ok' if good else 'FAILED'))
        ok &= good
    return ok


def sc_buttons(b0):
    rom = b0.romfile
    ok = True
    for kind in ('ground', 'crouched', 'air', 'arena', 'shrine', 'umbral'):
        out = []
        for f in range(11):
            if kind in ('arena', 'shrine', 'umbral'):
                b = Bot(rom)
                arena(b, kind)
            else:
                b = arm(rom, 0, hx=76, dx=40)
                for k in ('etype', 'ewave', 'estate'):
                    b.poke(k, 0)
                b.poke('etimer', 250)
            grant(b, *range(1, 11))
            b.poke('form', f); b.poke('meter', 15)
            b.wait(2)
            if kind == 'air':
                b.wait(8, ['up'])
            elif kind == 'crouched':
                b.wait(4, ['down'])
            b.step(['fire']); b.step(['fire'])
            t, st = b.ram('bttl'), b.ram('hstate')
            r = ('gravity' if b.ram('mode') & 0x40 else 'boost' if st == BOOST else 'dash' if st == 1 else
                 'sword' if t & 0xC0 == 0x80 else ('spike' if f == 9 else 'shield') if t & 0xC0 == 0xC0 else
                 'nothing' if not t else {3: 'ghost', 4: 'object', 7: 'shot', 8: 'bolt'}.get(f, '?'))
            b.wait(60)
            want = ['sword', 'sword', 'gravity', 'sword', 'object', 'sword', 'dash', 'shot', 'bolt',
                    'sword' if kind == 'air' else 'spike', 'boost'][f]
            bad = [x for x in b.sim.frame_lines[5:] if x != FRAME_LINES]
            good = r == want and not bad and b.ram('hstate') != 3
            ok &= good
            out.append('%s=%s%s' % (FORMS[f], r, '' if good else ' FAILED (was %s, frames %s)' % (want, bad[:3])))
        print('%-10s %s' % (kind, ' '.join(out)), flush=True)
    return ok


def sc_parry(b0):
    rom = b0.romfile
    ok = True
    for left in (False, True):
        s = -1 if left else 1
        for pw in ((), (5,), (4,)):
            pol = pw == (4,)
            b = arm(rom, 0, hx=76, dx=50 * s, left=left)
            grant(b, *pw)
            b.poke('my', 147); b.poke('mx', 76 + 4 + 24 * s); b.poke('mvx', (-2 * s) & 0xFF)
            back = kill = False
            for i in range(60):
                hold(b, 76 + 50 * s)
                near = b.ram('my') and abs(b.ram('mx') - 80) < 20 and b.ram('bttl') == 0
                b.step(['fire'] if near else [])
                back |= bool(b.ram('my')) and b.sram('mvx') * s > 0
                kill |= b.ram('estate') == 2
            good = (b.ram('hstate') != 3) == bool(pw) and back == pol and kill == pol
            print('shot from the %s, beaten %s: returned=%s hurt=%s hero alive=%s: %s'
                  % ('left' if left else 'right', [FORMS[f] for f in pw], back, kill, b.ram('hstate') != 3,
                     'ok' if good else 'FAILED'))
            ok &= good
        b = arm(rom, 0, hx=76, dx=50 * s, left=not left)
        x = b.ram('ex')
        hurt = False
        for i in range(60):
            hold(b, 76 + 50 * s)
            if i % 20 == 0:
                b.poke('my', 147); b.poke('mx', x + 4); b.poke('mvx', (-2 * s) & 0xFF)
            b.poke('hstate', 0)
            b.step()
            hurt |= b.ram('estate') == 2
        print('enemy hit by its own shot: hurt itself=%s: %s' % (hurt, 'FAILED' if hurt else 'ok'))
        ok &= not hurt
    return ok


def sc_spike(b0):
    rom = b0.romfile
    b = arm(rom, 9, hx=60, dx=60)
    b.poke('estate', 0); b.poke('ewave', 0); b.poke('etimer', 250)
    b.step(['fire'])
    xs = set()
    n = 0
    for i in range(22):
        b.step(['right'], snap='spike_%02d' % i)
        if b.ram('bttl'):
            xs.add(b.ram('hx')); n += 1
    rooted = len(xs) == 1
    b.wait(10)
    b.poke('form', 9)
    b.tap('up'); b.wait(6)
    m = b.ram('meter')
    b.step(['fire'])
    air = b.ram('bttl') & 0xC0 == 0x80 and b.ram('meter') == m and b.ram('form') == 9
    print('spike: %d frames, planted=%s, in the air the sword comes out (free)=%s' % (n, rooted, air))
    return rooted and air and 10 <= n <= 20


def sc_still(b):
    combat_room(b, 1)
    grant(b, 3)
    warns = 0
    moved = 0
    for i in range(400):
        x0 = b.ram('ex')
        b.step()
        warns += b.ram('estate') == 4
        moved += b.ram('estate') == 3 and b.ram('ex') != x0
    st = ES[b.ram('estate')]
    print('phantom standing still: warnings=%d enemy steps=%d state=%s' % (warns, moved, st))
    return warns == 0 and st == 'MOVE' and b.ram('hstate') != 3


def stand_on_lintel(b):
    b.wait(10)
    b.poke('hx', 56)
    b.poke('hy', 50)
    b.poke('hvy', 0)
    b.wait(30)
    return b.ram('hy')


def sc_drop(b0):
    ok = True
    for name, forms, form, how, want in (
            ('without it, holding', (1,), 0, 'hold', 'stay'), ('with it, one tap', (1, 3), 0, 'tap', 'stay'),
            ('with it, holding', (1, 3), 0, 'hold', 'drop'), ('with it, two taps', (2, 3), 0, 'two', 'swap'),
            ('its scarf, holding', (1, 3), 3, 'hold', 'drop')):
        b = Bot(b0.romfile)
        y0 = stand_on_lintel(b)
        grant(b, *forms)
        b.poke('form', form); b.poke('meter', 8)
        if how == 'hold':
            b.wait(16, ['down'])
        elif how == 'tap':
            b.wait(5, ['down'])
        elif how == 'two':
            b.tap('down', 2, gap=2)
        else:
            b.step(['fire'])
        for i in range(40):
            b.step(snap='drop_%d' % i if want == 'drop' and i in (2, 8) else None)
        y, m, fm = b.ram('hy'), b.ram('meter'), b.ram('form')
        good = {'stay': y == y0 and m == 8 and fm == form, 'drop': y == 159 and m in (6, 7) and fm == form,
                'swap': y == y0 and m == 8 and fm == 2}[want]
        print('drop (%s): y %d -> %d, meter 8 -> %d, form %s: %s'
              % (name, y0, y, m, FORMS[fm], 'ok' if good else 'FAILED'))
        ok &= good
    return ok


def sc_orb(b):
    b.wait(10)
    grant(b, 4)
    b.poke('form', 4)
    b.poke('meter', 16)
    dist = set()
    for i in range(12):
        b.poke('hx', 20)
        b.wait(3, ['right'])
        b.wait(4 + i)
        hx = b.ram('hx')
        b.poke('bttl', 0); b.poke('oy', 0); b.poke('meter', 16)
        b.step(['fire'])
        for _ in range(60):
            b.step()
            if 0 < (b.ram('bttl') & 0x3F) < 50:
                break
        dist.add(b.ram('bx') - hx)
    print('object: drawn distances %s' % sorted(dist))
    b.poke('bttl', 0); b.poke('oy', 0); b.poke('meter', 16)
    b.poke('hx', 40)
    b.wait(5, ['right'])
    b.wait(3)
    b.step(['fire'])
    b.wait(36)
    bx1, by1 = b.ram('bx'), b.ram('by')
    b.step(['up', 'fire'])
    b.wait(50)
    two = b.ram('oy') != 0
    cost = 16 - b.ram('meter')
    b.step(snap='orb_two')
    if b.ram('by') == by1:
        ox, oy = b.ram('bx'), b.ram('by')
    else:
        ox, oy = b.ram('ox'), b.ram('oy')
    b.poke('hx', ox)
    b.poke('hy', oy - 30)
    b.poke('hvy', 0)
    b.wait(25)
    on = b.ram('hy')
    gnd = bool(b.ram('hflags') & 0x40)
    b.step(snap='orb_ride')
    b.wait(20)
    stay = b.ram('hy') == on
    print('object: 1st at (%d,%d)  two in the air=%s (cost %d)  hero y=%d (top %d) on the ground=%s still=%s'
          % (bx1, by1, two, cost, on, oy - 3, gnd, stay))
    return two and cost == 4 and on == oy - 3 and gnd and stay and len(dist) >= 4 and max(dist) - min(dist) >= 40


def sc_switch(b):
    b.wait(5)
    b.poke('powers', 0b00100101)
    b.poke('powers', 0, 1)
    seq = [b.ram('form')]
    for _ in range(5):
        b.tap('down', 2, gap=2)
        b.wait(25)
        seq.append(b.ram('form'))
    print('form swap:', [FORMS[x] for x in seq])
    return seq == [0, 1, 3, 6, 0, 1]


BOSS_VER = [0xC4, 0x4C, 0xCC, 0xC4, 0x44, 0xC1, 0x41, 0xCC, 0x1C, 0x14, 0x11]


def boss_tune(b, frames, lines=None):
    out = []
    for i in range(frames):
        if b.ram('hstate') == 3:
            b.poke('hstate', 0); b.poke('htimer', 0)
        n = len(b.sim.frame_lines)
        b.step()
        if lines is not None:
            lines += [x for x in b.sim.frame_lines[n:] if x != FRAME_LINES]
        r = b.sim.tia.reg
        out.append((r[0x16] & 15, r[0x18] & 31, r[0x1A] & 15, r[0x19] & 15,
                    b.ram('sfx'), b.ram('mode') & 1, b.ram('ewave'), b.ram('etype')))
    return out


def sc_bossmusic(b0):
    rom = b0.romfile
    ok = True
    lines = []
    for g in range(11):
        b = b0 if g == 0 else Bot(rom)
        if g == 10:
            b.wait(5); b.poke('zone', 5); b.poke('hx', 76); b.poke('roomReq', 0x41); b.wait(4)
        else:
            guard_room(b); b.poke('etype', 0x10 + g); b.poke('ewave', 1)
        s = [x for x in boss_tune(b, 300, lines) if x[6] and x[7] == 0x10 + g]
        bad = [x for x in s if x[0] != (BOSS_VER[g] >> (4 * x[5]) & 15)]
        vols = sorted(set(x[2] for x in s))
        mute = [x for x in s if x[4] == 0 and x[3]]
        notes = sorted(set(x[1] for x in s if x[2]))
        chg = sum(1 for p, q in zip(s, s[1:]) if p[1] != q[1] or (q[2] > p[2]))
        par = sorted(set(x[5] for x in s))
        good = len(s) > 250 and not bad and vols == [0, 2, 4, 6] and not mute and \
            set(notes) <= {16 + n for n in (15, 13, 8, 7, 4, 3)} and par == [0, 1]
        print('boss %d: %d frames, AUDC %s, volumes %s, notes %s, taps %d, theme playing without sfx %d'
              % (g, len(s), sorted(set(x[0] for x in s)), vols, notes, chg, len(mute)),
              '' if good else '<- FAILED', bad[:2])
        ok &= good
        if g == 1:
            fast = chg
        if g == 0:
            slow = chg
            b.poke('ewave', 0)
            s = boss_tune(b, 80, lines)
            v1 = [x[2] for x in s[2:]]
            v0 = sum(1 for x in s if x[3])
            good = not any(v1) and v0 > 20
            print('beaten: channel 1 %s, theme playing in %d of 80' % (sorted(set(v1)), v0), '' if good else '<- FAILED')
            ok &= good
    good = fast > slow * 1.6
    print('fast (Wraith) %d taps, slow (Angel) %d' % (fast, slow), '' if good else '<- FAILED')
    ok &= good
    b = Bot(rom, menu=None)
    b.start_versus()
    bad = []
    vs_setup(b, 70, 20, bad)
    b.poke('estate', 1); b.poke('etimer', 250)
    vs_ghost_now(b, bad)
    s = boss_tune(b, 200, lines)
    gh = sum(1 for x in s if 0x10 <= x[7] <= 0x19)
    v1 = sorted(set(x[2] for x in s))
    v0 = sum(1 for x in s if x[3])
    good = gh > 20 and v1 == [0] and v0 > 40
    print('versus: ghost in etype after %d frames, channel 1 %s, theme playing in %d of 200' % (gh, v1, v0),
          '' if good else '<- FAILED')
    ok &= good
    print('bad frames (every room):', len(lines))
    return ok and not lines


def main():
    rom = sys.argv[1]
    names = sys.argv[2:] or ['gestures', 'sword', 'dash', 'survive']
    ok = True
    for nm in names:
        b = Bot(rom)
        r = globals()['sc_' + nm](b)
        fl = b.sim.frame_lines[5:]
        bad = sum(1 for x in fl if x != FRAME_LINES)
        print('   -> %s | bad frames: %d' % ('OK' if r else 'FAILED', bad))
        ok &= bool(r) and bad == 0
    sys.exit(0 if ok else 1)


def fight(b, frames, log=False):
    kills = deaths = 0
    for _ in range(frames):
        s = b.state()
        if s['hstate'] == 3:
            deaths += 1
            return kills, deaths
        keys = []
        if s['estate'] == 4 and b.ram('etimer') == 3 and abs(s['ex'] - s['hx']) < 60:
            b.tap('right', 2, gap=2)
            continue
        if s['estate'] >= 3:
            dx = s['ex'] - s['hx']
            near = abs(dx) < 20 and s['ey'] > s['hy'] - 30
            if near and b.ram('bttl') == 0 and not (b.ram('btn') & 0x40):
                keys = ['fire']
            elif abs(dx) > 14:
                keys = ['right' if dx > 0 else 'left']
        before = s['estate']
        b.step(keys)
        if b.ram('estate') == 2 and before != 2:
            kills += 1
        if s['ewave'] == 0 and b.ram('estate') == 0:
            break
    return kills, deaths


def sc_guardian(b):
    b.wait(5)
    for pos in (3, 2, 1, 11, 10, 9):
        b.poke('etype', 0)
        b.poke('ewave', 0)
        b.poke('zone', 0)
        b.poke('mapPos', pos)
        b.poke('hx', 3)
        b.wait(3)
        if b.ram('etype') >= 0x10:
            break
    g = b.ram('etype')
    hp0 = b.ram('ehp')
    seed = (b.ram('seed'), b.ram('seed', 1))
    b.poke('hx', 40)
    tries = 0
    hits = 0
    last_hp = hp0
    while tries < 6 and b.ram('ewave'):
        k, d = fight(b, 2500)
        if b.ram('ehp') < last_hp:
            hits += last_hp - b.ram('ehp')
            last_hp = b.ram('ehp')
        if d:
            tries += 1
            b.wait(5)
            b.step(snap='guard_death_%d' % tries)
            b.wait(110)
            b.poke('seed', seed[0])
            b.poke('seed', seed[1], 1)
            b.poke('zone', 0)
            b.poke('mapPos', pos)
            b.poke('hx', 3)
            b.wait(3)
            last_hp = b.ram('ehp')
    b.wait(30)
    b.step(snap='guard_end')
    pw = b.ram('powers') | (b.ram('powers', 1) << 8)
    print('guardian $%02X: hp %d, hits %d, hero deaths %d, powers=%s' % (g, hp0, hits, tries, bin(pw)))
    return pw != 0


def trap_room(b, kind, skip=()):
    b.wait(5)
    for seed in range(1, 200):
        for pos in (3, 2, 1, 7, 6, 5, 11, 10, 9):
            b.poke('etype', 0)
            b.poke('ewave', 0)
            b.poke('estate', 0)
            b.poke('seed', seed)
            b.poke('seed', seed * 7 & 0xFF, 1)
            b.poke('zone', 0)
            b.poke('mapPos', pos)
            b.poke('hx', 3)
            b.wait(4)
            if b.ram('etype') == kind and b.ram('estate') >= 3 and (b.ram('room') & 0x7F) < 18 \
                    and b.ram('room') not in skip:
                return True
    return False


def sc_ittan(b):
    assert trap_room(b, 3)
    b.step(snap='ittan_room')
    ex, ey = b.ram('ex'), b.ram('ey')
    b.poke('hx', ex + 12)
    b.poke('hy', ey - 12)
    b.poke('hvy', 0)
    b.wait(6)
    rode = bool(b.ram('hflags') & 0x02)
    st = []
    for i in range(80):
        b.step(snap='ittan_%02d' % i if i in (10, 30, 45) else None)
        st.append(b.ram('estate'))
        if b.ram('hstate') == 3:
            break
    died = b.ram('hstate') == 3
    print('ittan: rode=%s  states=%s  crushed=%s (hy=%d ey=%d)' % (
        rode, sorted(set(st)), died, b.ram('hy'), b.ram('ey')))
    b.wait(5)
    b.step(snap='ittan_dead')
    return rode and 4 in st and 5 in st and died


def sc_tsurube(b):
    assert trap_room(b, 4)
    ex = b.ram('ex')
    b.step(snap='tsurube_room')
    tgt = 90
    warned = False
    for i in range(400):
        hx = b.ram('hx')
        keys = [] if abs(hx - tgt) < 3 else (['left'] if hx > tgt else ['right'])
        b.step(keys, snap='tsurube_%03d' % i if b.ram('estate') == 5 and i % 3 == 0 else None)
        warned |= b.ram('estate') == 4
        if b.ram('hstate') == 3:
            break
    died = b.ram('hstate') == 3
    print('tsurube: warned=%s  crushed=%s  ey=%d' % (warned, died, b.ram('ey')))
    return warned and died


def ladder_tables(b):
    folder, name = os.path.split(os.path.splitext(b.romfile)[0])
    path = os.path.join(folder, name.replace('aladu', 'gen', 1), 'maptab.inc')
    tabs, cur = {}, None
    for ln in open(path):
        ln = ln.strip()
        if ln in ('LadR', 'LadX', 'LadT'):
            cur = ln; tabs[cur] = []
        elif cur and ln.startswith('.byte'):
            tabs[cur] += [int(v.strip()[1:], 16) for v in ln[5:].split(',')]
        else:
            cur = None
            if ln.startswith('LAD_B'):
                base = int(ln.split('$')[1], 16)
    n = 32
    out = {k: [0] * (2 * n) for k in ('LadX', 'LadT', 'LadB')}
    for r, x, t in zip(tabs['LadR'], tabs['LadX'], tabs['LadT']):
        i = r if out['LadX'][r] == 0 else r + n
        out['LadX'][i], out['LadT'][i], out['LadB'][i] = x, t, base
    return out


def ladder_room(b):
    T = ladder_tables(b)
    n = len(T['LadX']) // 2
    b.wait(5)
    for seed in range(1, 300):
        for pos in (3, 2, 1, 7, 6, 5, 11, 10, 9):
            b.poke('etype', 0); b.poke('ewave', 0); b.poke('estate', 0)
            b.poke('seed', seed); b.poke('seed', seed * 7 & 0xFF, 1)
            b.poke('zone', 0); b.poke('mapPos', pos); b.poke('hx', 3)
            b.wait(4)
            room = b.ram('room')
            r = room & 0x7F
            if r < 18 and T['LadX'][r] and b.ram('etype') < 3:
                lx = T['LadX'][r]
                if room & 0x80:
                    lx = 148 - lx
                return lx, T['LadT'][r], T['LadB'][r]
    return None


def sc_ladder(b):
    lad = ladder_room(b)
    if not lad:
        print('ladder: no room with a ladder found')
        return False
    lx, top, bot = lad
    b.poke('ewave', 0); b.poke('estate', 0); b.poke('etype', 0)
    side = 'west' if lx < 80 else 'east'
    b.poke('hx', lx - 10 if side == 'west' else lx + 14)
    b.poke('hy', 150); b.poke('hvy', 0)
    b.wait(30)
    b.poke('hx', lx - 4 if side == 'west' else lx + 8)
    y0 = b.ram('hy')
    states, ys = [], []
    for i in range(140):
        b.step(['up'], snap='ladder_up' if i == 30 else None)
        states.append(b.ram('hstate')); ys.append(b.ram('hy'))
        if b.ram('hstate') == 0 and b.ram('hy') == top:
            break
    climbed = 4 in states
    at_top = b.ram('hy') == top and bool(b.ram('hflags') & 0x40)
    b.wait(20)
    stays = b.ram('hy') == top
    b.step(snap='ladder_top')
    down_states = []
    for i in range(160):
        b.step(['down'], snap='ladder_down' if i == 25 else None)
        down_states.append(b.ram('hstate'))
    b.wait(40)
    back = b.ram('hy')
    b.poke('hx', lx - 4 if side == 'west' else lx + 8)
    for i in range(30):
        b.step(['up'])
    mid = b.ram('hstate')
    b.step(['right' if side == 'east' else 'left'])
    hop = b.ram('hstate') == 0 and b.ram('hvy') >= 128
    b.wait(60)
    print('ladder x=%d top=%d base=%d (%s): ground y=%d, climbed=%s, on top=%s still=%s, came down=%s back y=%d, '
          'midway=%s, hop=%s' % (lx, top, bot, side, y0, climbed, at_top, stays, 4 in down_states,
                                      back, mid == 4, hop))
    return climbed and at_top and stays and 4 in down_states and back == 159 and mid == 4 and hop


def sc_flip(b):
    b.poke('powers', 0xFF)
    b.poke('powers', 0x03, 1)
    room = combat_room(b, wave=0)
    b.poke('form', 2)
    for x0 in (24, 36, 120, 132, 76, 52, 100):
        b.poke('ewave', 0); b.poke('estate', 0); b.poke('etype', 0)
        b.poke('mode', b.ram('mode') & ~0x40)
        b.poke('hx', x0); b.poke('hy', 120); b.poke('hvy', 0); b.poke('hvx', 0)
        b.wait(40)
        y_floor = b.ram('hy')
        b.step(['fire'])
        inv = bool(b.ram('mode') & 0x40)
        for i in range(90):
            b.step(snap='flip_fall' if i == 12 else None)
        y_ceil = b.ram('hy'); g_ceil = bool(b.ram('hflags') & 0x40); fr_ceil = b.ram('hframe')
        if y_ceil == 33:
            break
    xs = b.ram('hx')
    frames = set()
    walk = 'right' if xs < 80 else 'left'
    for i in range(24):
        b.step([walk], snap='flip_walk' if i == 20 else None)
        frames.add(b.ram('hframe'))
    walked = abs(b.ram('hx') - xs)
    y_walk = b.ram('hy')
    b.wait(10)
    b.step(['fire'])
    back = not (b.ram('mode') & 0x40)
    b.wait(80)
    y_back = b.ram('hy')
    g_back = bool(b.ram('hflags') & 0x40) and b.ram('hframe') < 15
    print('polarity: room %d x=%d ground y=%d, flipped=%s, ceiling y=%d ground=%s frame=%d, walked %d px y=%d '
          'frames=%s, back=%s y=%d' % (room, xs, y_floor, inv, y_ceil, g_ceil, fr_ceil, walked, y_walk,
                                          sorted(frames), back, y_back))
    return inv and g_ceil and y_ceil == 33 and walked > 10 and y_walk == y_ceil and back and g_back \
        and y_back > y_ceil and frames <= {15, 16}


def sc_flip2(b0):
    rom = b0.romfile
    ok = True
    for which in ('arena', 'shrine', 'umbral'):
        for air in (False, True):
            b = Bot(rom)
            arena(b, which)
            grant(b, 1, 2)
            b.poke('form', 2); b.poke('meter', 8)
            x0 = next(x for x in (70, 76, 100, 40) if which != 'arena' or 60 <= x <= 90)
            b.poke('hx', x0); b.poke('hy', 159); b.wait(30)
            y0 = b.ram('hy')
            if air:
                b.wait(10, ['up'])
            b.step(['fire'])
            inv = bool(b.ram('mode') & 0x40)
            for i in range(90):
                b.step(snap='flip2_%s%d_%02d' % (which, air, i) if i in (6, 14) else None)
            y1, g1 = b.ram('hy'), bool(b.ram('hflags') & 0x40)
            frames, xs = set(), [b.ram('hx')]
            for i in range(40):
                b.step(['right' if i < 20 else 'left'], snap='flip2_%s%d_walk' % (which, air) if i == 15 else None)
                frames.add(b.ram('hframe')); xs.append(b.ram('hx'))
            b.wait(60)
            b.step(['fire'])
            back = not b.ram('mode') & 0x40
            b.wait(90)
            y2, m = b.ram('hy'), b.ram('meter')
            bad = [x for x in b.sim.frame_lines[5:] if x != FRAME_LINES]
            good = (inv and g1 and y1 < y0 - 20 and frames == {15} and max(xs) - xs[0] > 10 and back
                    and b.ram('hflags') & 0x40 and b.ram('hframe') < 15 and m == 7 and not bad)
            ok &= good
            print('ceiling %-9s %-7s: ground %d, ceiling %d, frames %s, walked %d, back %d, meter %d, bad frames %d: %s'
                  % (which, 'from the air' if air else 'from the ground', y0, y1, sorted(frames), max(xs) - xs[0], y2, m, len(bad),
                     'ok' if good else 'FAILED'))
    for etype, name in ((0x11, 'gravity'), (0x12, 'sword')):
        b = Bot(rom)
        guard_room(b)
        b.poke('etype', etype); b.poke('meter', 4)
        ecto_kill(b, 70)
        for i in range(400):
            b.step()
            if b.ram('form') == etype - 0x10 + 1:
                break
        f = b.ram('form')
        b.wait(40)
        b.step(['fire']); b.step()
        r = 'gravity' if b.ram('mode') & 0x40 else 'ghost' if 0 < b.ram('bttl') < 0x40 else 'sword'
        aura = bool(b.ram('boostT') & 0x80)
        print('arena, right after beating $%02X: scarf %s, button = %s, passes walls = %s'
              % (etype, FORMS[f], r, aura))
        ok &= r == name and aura == (etype == 0x12)
    return ok


def sc_catapult(b):
    skip = [4, 7, 11, 16, 16 | 0x80, 13 | 0x80, 9 | 0x80]
    flews, splats = [], []
    while len(flews) < 8 and not any(splats) and trap_room(b, 5, skip=skip):
        skip.append(b.ram('room'))
        ex = b.ram('ex')
        b.poke('form', 0); b.poke('hstate', 0); b.poke('mode', b.ram('mode') & ~0x30)
        b.poke('hy', 150); b.poke('hvy', 0); b.poke('hvx', 0)
        flew = splat = None
        for i in range(120):
            snap = None
            if i < 12:
                b.poke('hx', ex + 12)
            if flew is not None and i == flew + 4:
                snap = 'cata_fly'
            if splat is not None and i - splat in (1, 4, 8, 14):
                snap = 'cata_boom%d' % (i - splat)
            b.step(snap=snap)
            md = b.ram('mode')
            if md & 0x20 and flew is None:
                flew = i
            if md & 0x10 and splat is None:
                splat = i
        flews.append(flew is not None)
        splats.append(splat is not None)
    print('catapult: %d rooms, threw in %d, exploded in %d' % (len(flews), sum(flews), sum(splats)))
    return bool(flews) and all(flews) and any(splats)


def sc_charge(b):
    b.wait(30)
    b.poke('meter', 2)
    st = []
    for i in range(70):
        b.step(['fire'], snap='charge%02d' % i if 40 <= i < 56 else None)
        st.append(b.ram('hstate'))
    m1 = b.ram('meter')
    charging = 5 in st
    b.step(['fire', 'left'])
    b.step(['fire', 'left'])
    stopped = b.ram('hstate') == 0
    b.wait(10)
    m2 = b.ram('meter')
    print('chakra: charged=%s meter 2 -> %d, stopped on moving=%s, then %d' % (charging, m1, stopped, m2))
    return charging and m1 >= 8 and stopped and m2 == m1


def sc_wall(b):
    b.wait(5)
    ok_room = False
    for seed in range(1, 40):
        b.poke('etype', 0); b.poke('ewave', 0); b.poke('estate', 0)
        b.poke('seed', seed); b.poke('seed', seed * 7 & 0xFF, 1)
        b.poke('zone', 0); b.poke('cleared', 0); b.poke('cleared', 0, 1)
        b.poke('mapPos', 10)
        b.poke('hx', 147)
        b.wait(3)
        if b.ram('mapPos') == 11 and b.ram('etype') == 6:
            ok_room = True
            break
    if not ok_room:
        print('wall: no seed with a plain (3,2)')
        return False
    b.poke('form', 0)
    b.wait(40)
    ex = b.ram('ex')
    b.poke('hx', ex - 14); b.poke('hy', 159); b.poke('hvy', 0)
    for _ in range(60):
        b.step(['right'])
    blocked = b.ram('hx') <= ex - 9 and b.ram('mapPos') == 11
    b.step(snap='wall_0')
    hits = 0
    for i in range(40):
        b.step(['fire'] if i % 12 == 0 else [], snap='wall_hit%02d' % i if i % 4 == 0 else None)
        if b.ram('estate') == 2 and not hits:
            hits = i
    for _ in range(100):
        b.step([])
    gone = b.ram('estate') == 0 and b.ram('ewave') == 0
    for _ in range(120):
        b.step(['right'])
        if b.ram('mapPos') == 14:
            break
    secret = b.ram('mapPos') == 14
    b.wait(10)
    b.step(snap='wall_secret')
    meter = b.ram('meter')
    for _ in range(200):
        b.step(['left'])
        if b.ram('mapPos') != 14:
            break
    back = b.ram('mapPos') == 11
    print('wall x=%d: blocked=%s broke=%s (frame %d) gone=%s hidden shrine=%s meter=%d back=%s' % (
        ex, blocked, bool(hits), hits, gone, secret, meter, back))
    return blocked and bool(hits) and gone and secret and meter == 16 and back


def env_room(b, zone, hx=72, hy=100, seed0=3):
    b.wait(5)
    for seed in range(seed0, seed0 + 77):
        b.poke('etype', 0); b.poke('ewave', 0); b.poke('estate', 0)
        b.poke('seed', seed); b.poke('seed', seed * 7 & 0xFF, 1)
        b.poke('zone', zone); b.poke('mapPos', 6); b.poke('hx', 3)
        b.wait(3)
        if b.ram('room') & 0x7F < 18 and b.ram('etype') < 3:
            break
    b.poke('ewave', 0); b.poke('estate', 0)
    b.wait(10)
    b.poke('hx', hx); b.poke('hy', hy); b.poke('hvx', 0); b.poke('hvy', 0)
    b.poke('hflags', b.ram('hflags') & ~0x40)
    for _ in range(150):
        b.step()
        if b.ram('hflags') & 0x40:
            break
    return b.ram('room') & 0x7F


def until_frame(b, f, mask=0xFF, keys=()):
    while (b.ram('frame') & mask) != f:
        b.step(keys)


def sc_env(b):
    ok = True
    env_room(b, 0)
    until_frame(b, 32, 0x7F)
    b.poke('hx', 72)
    x0 = b.ram('hx'); b.wait(48); x1 = b.ram('hx')
    until_frame(b, 32, 0x7F)
    b.poke('hx', 72)
    x2 = b.ram('hx'); b.wait(48, ['down']); x3 = b.ram('hx')
    print('wind: standing %d -> %d (dragged %d), crouched %d -> %d' % (x0, x1, abs(x1 - x0), x2, x3))
    ok &= abs(x1 - x0) >= 12 and abs(x3 - x2) <= 1
    slides = []
    for z in (1, 4):
        best = (0, 0)
        for s0, hx in [(s, x) for s in (3, 30, 60) for x in (20, 50, 80, 100)]:
            b2 = Bot(b.romfile)
            env_room(b2, z, hx=hx, seed0=s0)
            xa = b2.ram('hx')
            b2.wait(24, ['right'])
            if b2.ram('hx') - xa >= 16 and b2.sram('hvx') >= 18:
                x0 = b2.ram('hx'); n = 0
                solo = True
                while b2.ram('hvx') and n < 200 and b2.ram('hx') < 140:
                    solo &= bool(b2.ram('hflags') & 0x40)
                    b2.step(); n += 1
                if solo:
                    best = max(best, (b2.ram('hx') - x0, n))
        slides.append(best)
    print('slide: normal %s ice %s (px, frames)' % tuple(slides))
    ok &= slides[1][0] >= 3 * max(1, slides[0][0]) and slides[1][1] >= 10
    for hx in (40, 60, 90, 120, 20):
        b3 = Bot(b.romfile)
        env_room(b3, 3, hx=hx, hy=140)
        if b3.ram('hy') >= 150:
            break
    hy0 = b3.ram('hy')
    b3.wait(20)
    stay = b3.ram('hy') == hy0
    for i in range(10):
        b3.step(['up'], snap='swim%02d' % i if i % 3 == 0 else None)
    rose = hy0 - b3.ram('hy')
    sink = []
    for _ in range(80):
        b3.step()
        if b3.ram('hy') >= 130 and not (b3.ram('hflags') & 0x40):
            sink.append(b3.sram('hvy'))
    leap = 255
    for hx in (40, 60, 90, 120, 20, 140):
        b3.poke('hx', hx); b3.poke('hy', 127); b3.poke('hvy', 0)
        b3.poke('hflags', b3.ram('hflags') & ~0x40)
        top = 255
        for _ in range(20):
            b3.step(['up'])
            top = min(top, b3.ram('hy'))
        leap = min(leap, top)
        if top < 114:
            break
    print('water: on the bottom hy=%d still=%s, swimming rose %d in 10 frames, sinking hvy max=%s, jump up to hy=%d'
          % (hy0, stay, rose, max(sink) if sink else None, leap))
    ok &= hy0 >= 150 and stay and rose >= 6 and sink and max(sink) <= 7 and leap < 114
    b4 = Bot(b.romfile)
    env_room(b4, 2)
    hit = False
    for _ in range(5):
        until_frame(b4, 0x81)
        if b4.ram('sfx') == 11:
            hit = True
            b4.step(snap='bolt')
            break
        b4.step()
    print('rain: lightning with thunder=%s' % hit)
    ok &= hit
    return ok


def sc_ending(b):
    b.wait(40)
    b.poke('powers', 0xFF); b.poke('powers', 0x83, 1); b.poke('form', 4)
    b.poke('zone', 5); b.poke('mode', 0x80); b.poke('flash', 60)
    dead_at = title_at = None
    top = 0
    crumble = []
    for i in range(520):
        b.step(snap='end%03d' % i if i % 12 == 0 else None)
        if dead_at is None and b.ram('hstate') == 3:
            dead_at = i
        if dead_at is not None:
            if i - dead_at < 48:
                crumble.append(b.ram('htimer'))
            top = max(top, b.ram('htimer'))
            if top > 100 and b.ram('htimer') == 0:
                title_at = i
                break
    slow = len(crumble) == 48 and max(crumble) <= 24 and max(crumble) >= 22
    em = b.sym('EndM')
    masks0 = [b.sim.riot.ram[em - 0x80 + k] for k in range(6)]
    b.wait(10)
    dark = [b.sim.riot.ram[em - 0x80 + k] for k in range(6)]
    b.step(['fire']); b.step(['fire'])
    b.wait(4)
    early = b.ram('mode') == 0x80
    order = []
    for i in range(190):
        b.step(snap='title%03d' % i if i % 20 == 0 else None)
        for k in range(6):
            if k not in order and b.sim.riot.ram[em - 0x80 + k] == 0xFF:
                order.append(k)
    still = b.ram('mode') == 0x80
    full = [b.sim.riot.ram[em - 0x80 + k] for k in range(6)]
    b.wait(10)
    b.step(['fire']); b.step(['fire'])
    b.wait(30)
    back = b.ram('mode') == 0 and b.ram('zone') == 6 and b.ram('hstate') == 0
    zero = (b.ram('powers'), b.ram('powers', 1), b.ram('form')) == (0, 0, 0)
    wind = None if title_at is None else title_at - dead_at
    print('ending: turned to sand on frame %s, title %s frames later (slow crumble=%s, htimer max %d), '
          'masks at start %s and after 10 frames %s, order %s, full %s, early fire ignored=%s/%s, '
          'fire -> new run=%s, powers cleared=%s'
          % (dead_at, wind, slow, top, masks0, dark, order, full, early, still, back, zero))
    return (dead_at is not None and 55 <= dead_at <= 70 and wind is not None and 215 <= wind <= 230
            and slow and masks0 == [0] * 6 and max(dark) <= 0xC0 and order == [0, 1, 2, 3, 4, 5]
            and full == [0xFF] * 6 and early and still and back and zero)


def sc_death(b):
    pat = {1: 0x23, 2: 0x23, 3: 0x23, 4: 0x8E, 5: 0x8E, 6: 0x8E, 7: 0xC8, 8: 0xC8, 9: 0xC8}
    names = ('lunge', 'leap', 'shot', 'dive')
    b.wait(5)
    b.poke('zone', 5); b.poke('hx', 76)
    b.poke('roomReq', 0x41)
    b.wait(30)
    hp0 = b.ram('ehp')
    hy0, hf0 = b.ram('hy'), b.ram('hflags')
    seen = {}
    bad = []
    revives = [0]

    def revive():
        if b.ram('hstate') == 3:
            b.poke('hstate', 0); b.poke('htimer', 0); b.poke('hitstop', 0)
            b.poke('hx', 140 if b.ram('ex') < 80 else 10); b.poke('hy', hy0)
            b.poke('hvx', 0); b.poke('hvy', 0); b.poke('hflags', hf0); b.poke('my', 0)
            revives[0] += 1

    def watch(keys=()):
        before = b.ram('estate')
        hp, ep = b.ram('ehp'), b.ram('epat')
        b.step(keys)
        if before == 4 and b.ram('estate') != 4 and b.ram('etype') == 0x1A and hp:
            if b.ram('estate') == 5:
                ev, et = b.ram('evx'), b.ram('etimer')
                kind = 1 if b.ram('evy') == 0xEA else 3 if et == 60 else 0
                spd = ev if ev < 128 else 256 - ev
            else:
                kind = 2
                mv = b.ram('mvx')
                spd = (mv if mv < 128 else 256 - mv) if b.ram('my') else None
            want = (pat[hp] >> (2 * ep)) & 3
            seen.setdefault(hp, []).append((names[kind], spd))
            if kind != want:
                bad.append((hp, ep, names[kind], names[want]))
            elif kind == 0 and spd != (6 if hp <= 3 else 5):
                bad.append((hp, ep, 'lunge at %s' % spd))
            elif kind == 2 and spd not in (None, 3):
                bad.append((hp, ep, 'shot at %s' % spd))

    for hp in (9, 5, 2):
        b.poke('ehp', hp)
        for _ in range(900):
            revive()
            watch()
    b.poke('ehp', 9)
    hits = 0
    last = 9
    frames = 0
    while frames < 8000 and b.ram('mode') != 0x80:
        revive()
        keys = []
        if b.ram('estate') in (3, 6) and b.ram('bttl') == 0 and b.ram('hstate') == 0 and frames % 6 == 0:
            ex = b.ram('ex')
            if ex > 40:
                b.poke('hx', ex - 14); b.poke('hflags', hf0 & 0x7F)
            else:
                b.poke('hx', ex + 14); b.poke('hflags', hf0 | 0x80)
            b.poke('hy', min(hy0, b.ram('ey') + 6))
            keys = ['fire']
        watch(keys)
        frames += 1
        if b.ram('ehp') < last:
            hits += last - b.ram('ehp')
            last = b.ram('ehp')
    for hp in sorted(seen, reverse=True):
        print('  hp %d: %s' % (hp, ', '.join('%s %s' % (k, '' if v is None else v) for k, v in seen[hp][:6])))
    won = b.ram('mode') == 0x80
    print('Death: starting hp %d, hits to fall %d, hero revived %d times, fell=%s, errors %s'
          % (hp0, hits, revives[0], won, bad[:6]))
    phases = all(any(h in seen for h in r) for r in ((7, 8, 9), (4, 5, 6), (1, 2, 3)))
    kinds = {k for v in seen.values() for k, _ in v}
    return hp0 == 9 and won and hits == 9 and not bad and phases and kinds == {'lunge', 'shot', 'dive'}

def sc_hud(b):
    b.wait(10)
    b.poke('powers', 0b10110101)
    b.poke('powers', 0b10, 1)
    b.poke('form', 6)
    b.poke('meter', 11)
    b.wait(5)
    b.step(snap='hud')
    from PIL import Image
    im = Image.open(os.path.join(OUT, "hud.png")).convert('RGB')
    k = b.sim.palette[0]
    bk = ((k >> 16) & 255, (k >> 8) & 255, k & 255)
    w, h = im.size
    w = 124 * w // 160
    best = None
    for y in range(h - 60, h):
        line = [im.getpixel((x, y)) != bk for x in range(w)]
        segs = sum(1 for x in range(1, w) if line[x] and not line[x - 1])
        if best is None or segs > best[1]:
            best = (y, segs)
    y = best[0]
    line = [im.getpixel((x, y)) != bk for x in range(w)]
    runs, x = [], 0
    while x < w:
        if line[x]:
            x0 = x
            while x < w and line[x]:
                x += 1
            runs.append((x0, x - x0))
        x += 1
    ab = [im.getpixel((x0 + 1, y - 1)) != bk for x0, _ in runs]
    pat = ''.join('#' if a else '-' for a in ab)
    print('hud: dots %s (expected #-#-##-#-#)' % pat)
    return pat == '#-#-##-#-#'


def sc_explore(b, max_frames=9000, snaps=True):
    b.wait(5)
    seen = []
    last = None
    deaths = kills = 0
    dirn = 'left'
    stuck = 0
    lastx = None
    plan = []
    T = ladder_tables(b)
    nl = len(T['LadX']) // 2
    climb = None
    for _ in range(max_frames):
        s = b.state()
        key = (b.ram('zone'), b.ram('mapPos'), b.ram('room'))
        if key != last and b.ram('roomReq') == 0:
            last = key
            seen.append(key)
            stuck = 0
            if snaps and len(seen) <= 16:
                b.step(snap='ex_%02d_z%d_p%d' % (len(seen), key[0], key[1]))
                continue
        if s['hstate'] == 3:
            deaths += 1
            b.wait(110)
            plan = []
            continue
        if climb and s['estate'] < 3:
            lx, left = climb
            climb = (lx, left - 1) if left > 0 else None
            if s['hstate'] == 4:
                keys = ['up']
                if b.ram('hy') <= T['LadT'][b.ram('room') & 0x7F] + 1:
                    climb = None
                    plan = [[dirn]] * 20
            elif abs(s['hx'] - (lx + 2)) > 3:
                keys = ['right' if lx + 2 > s['hx'] else 'left']
            else:
                keys = ['up']
            lastx = s['hx']
            b.step(keys)
            continue
        if plan:
            keys = plan.pop(0)
        elif s['estate'] >= 3:
            dx = s['ex'] - s['hx']
            if abs(dx) < 18 and s['ey'] > s['hy'] - 30 and not (b.ram('btn') & 0x40) and b.ram('bttl') == 0:
                keys = ['fire']
            elif abs(dx) > 14:
                keys = ['right' if dx > 0 else 'left']
            else:
                keys = []
        elif s['estate'] in (1, 2) or (s['estate'] == 0 and s['ewave'] > 0):
            keys = []
        else:
            keys = [dirn]
            if s['hx'] == lastx:
                stuck += 1
            else:
                stuck = max(0, stuck - 1)
            if stuck == 20:
                room = b.ram('room')
                r = room & 0x7F
                for i in (r, r + nl):
                    lx = T['LadX'][i]
                    if lx and T['LadT'][i] < s['hy'] <= T['LadB'][i] + 16:
                        climb = ((148 - lx) if room & 0x80 else lx, 300)
                        break
            if stuck in (6, 40):
                plan = [[dirn, 'up']] * 2 + [[dirn]] * 6 + ([[dirn, 'up']] * 2 if stuck == 40 else []) + [[dirn]] * 20
            edge = (s['hx'] <= 5 and dirn == 'left') or (s['hx'] >= 144 and dirn == 'right')
            if stuck > 90 or (edge and stuck > 12):
                dirn = 'right' if dirn == 'left' else 'left'
                stuck = 0
        lastx = s['hx']
        before = b.ram('estate')
        b.step(keys)
        if before != 2 and b.ram('estate') == 2:
            kills += 1
    print('explore: %d rooms, kills=%d deaths=%d' % (len(seen), kills, deaths))
    for k in seen[:40]:
        print('   zone %d  pos %2d (col %d row %d)  layout %2d%s' % (k[0], k[1], k[1] & 3, k[1] >> 2,
              k[2] & 0x7F, ' mirrored' if k[2] & 0x80 else ''))
    return len(seen) > 3


def sc_edges(b):
    t = b.sim.tia
    seen = {}

    def note(tag):
        for (o, l), pos in t.wraps.items():
            if o == 'BL' and b.ram('envHM'):
                continue
            seen.setdefault((tag, o), []).append((l, pos, b.ram('hx')))
        t.wraps.clear()

    b.wait(5)
    n = 0
    for form in range(11):
        for x in (4, 5, 8, 13, 20, 127, 134, 138, 143, 145):
            for side in ('left', 'right'):
                for what in ('still', 'run', 'hit', 'dash', 'boost'):
                    for k, v in (('etype', 0), ('ewave', 0), ('estate', 0), ('hstate', 0), ('mode', 0),
                                 ('hvx', 0), ('hvy', 0), ('hy', 159), ('zone', 6), ('form', form), ('bttl', 0),
                                 ('roomReq', 0), ('mapPos', 1), ('hx', x), ('meter', 16), ('my', 0),
                                 ('hflags', (0x80 if side == 'left' else 0) | 0x40), ('hitstop', 0)):
                        b.poke(k, v)
                    if what == 'dash':
                        b.poke('hstate', 1); b.poke('htimer', 10)
                        b.poke('hvx', 256 - 44 if side == 'left' else 44)
                    if what == 'boost':
                        b.poke('hstate', 0x81); b.poke('htimer', 30)
                    t.wraps.clear()
                    for i in range({'hit': 22, 'boost': 8}.get(what, 5)):
                        b.step(['fire'] if what == 'hit' and i == 0 else [side] if what == 'run' else [])
                        n += 1
                        if abs(b.ram('hx') - x) > 80:
                            break
                        note((what, form, side, x))
    print('%d frames in story mode, wrapped: %d' % (n, len(seen)))
    for k, v in sorted(seen.items(), key=str)[:12]:
        print('   ', k, v[0], 'x', len(v))
    return not seen


def sc_vsedges(b):
    b = Bot(b.romfile, menu=None)
    t = b.sim.tia
    b.start_versus()
    bad, seen, n = [], {}, 0
    for form in [0] + VS_POOL:
        assert b.ram('mode') & 8
        for x1, x2 in ((6, 144), (144, 6), (14, 6), (136, 144), (6, 20), (144, 128)):
            vs_setup(b, x1, x2, bad)
            vs_give(b, 0, *VS_POOL, on=form)
            vs_give(b, 1, *VS_POOL, on=form)
            b.poke('boostT', 0xC0)
            t.wraps.clear()
            for i in range(60):
                k = ['fire'] if i in (2, 30) else ['left' if x1 < 80 else 'right'] if 50 < i < 56 else []
                k2 = ['fire'] if i in (8, 36) else ['left' if x2 < 80 else 'right'] if 50 < i < 56 else []
                vs_lines(b, 1, k, k2, bad)
                n += 1
                for (o, l), pos in t.wraps.items():
                    seen.setdefault((form, x1, x2, o), []).append((i, l, pos))
                t.wraps.clear()
    print('%d frames in versus, wrapped: %d, bad frames: %d' % (n, len(seen), len(bad)))
    for k, v in sorted(seen.items())[:12]:
        print('   ', k, v[0], 'x', len(v))
    return not seen and not bad and n > 0


def sc_roof(b):
    b.wait(5)
    ok = True

    def cell(zone, pos, seed, **kv):
        for k, v in (('etype', 0), ('ewave', 0), ('estate', 0), ('hstate', 0), ('mode', 0),
                     ('hflags', 0), ('form', 0), ('hvx', 0), ('hvy', 0), ('hx', 76), ('zone', zone),
                     ('mapPos', pos), ('roomReq', 0x42), ('hitstop', 2)):
            b.poke(k, v)
        b.poke('seed', seed)
        b.poke('seed', seed * 7 & 255, 1)
        b.poke('cleared', 0xFF)
        b.poke('cleared', 0xFF, 1)
        for _ in range(3):
            b.step()
        for k, v in kv.items():
            b.poke(k, v)

    def calm():
        b.poke('etype', 0)
        b.poke('ewave', 0)
        b.poke('estate', 0)
        b.poke('meter', 16)

    seen = {}
    for zone in range(5):
        for seed in (3, 17, 40, 91, 150, 201):
            for pos in range(4, 12):
                cell(zone, pos, seed)
                r = b.ram('room')
                if b.ram('etype') >= 0x10 or (r & 0x7F) >= 18:
                    continue
                kind = (r & 0x7F) % 6
                seen.setdefault((zone, kind if kind >= 4 else 0, r >> 7), (pos, seed, r & 0x7F))
    for (zone, kind, mir), (pos, seed, r) in sorted(seen.items()):
        res = []
        cell(zone, pos, seed, form=1, hy=60, hflags=0x10)
        changes = 0
        last = pos
        top = 255
        tries = [('left', 159), ('right', 159), ('left', 150), ('right', 150), ('left', 100), ('right', 100)]
        t = 0
        for i in range(460):
            calm()
            up = b.ram('mapPos') == pos - 4
            t += up
            if not up:
                b.poke('hx', 76)
            side, high = tries[min(t // 70, 5)]
            b.step(['up'] if not up or b.ram('hy') > high else [side])
            if b.ram('mapPos') != last:
                last = b.ram('mapPos')
                changes += 1
            top = min(top, b.ram('hy'))
            if up and not 52 < b.ram('hx') < 100:
                break
        if kind < 4:
            good = changes == 0 and top == 31
            ok &= good
            print('zone %d room %2d%s closed: top y=%d %s' % (zone, r, ' mir' if mir else '', top, 'ok' if good else 'ERROR'))
            continue
        b.poke('hflags', b.ram('hflags') & ~0x10)
        b.poke('form', 0)
        for _ in range(70):
            calm()
            b.step()
            s = b.state()
            if s['hflags'] & 0x40:
                break
        res.append(changes == 1 and b.ram('mapPos') == pos - 4 and s['hstate'] == 0 and bool(s['hflags'] & 0x40))
        cell(zone, pos - 4, seed, form=1, hy=168, hflags=0x10)
        changes, last = 0, pos - 4
        for i in range(60):
            calm()
            b.poke('hx', 76)
            b.step(['down'])
            if b.ram('mapPos') != last:
                last = b.ram('mapPos')
                changes += 1
        res.append(changes == 1 and last == pos and 50 <= b.ram('hy') <= 70)
        cell(zone, pos, seed, form=0, hy=40, hvy=256 - 52)
        changes, last = 0, pos
        for i in range(50):
            calm()
            b.step()
            if b.ram('mapPos') != last:
                last = b.ram('mapPos')
                changes += 1
        res.append(changes in (1, 2) and b.ram('hstate') == 0 and last in (pos, pos - 4))
        cell(zone, pos, seed, form=2, hy=60, mode=0x40)
        changes, last = 0, pos
        for i in range(60):
            calm()
            b.poke('hx', 76)
            b.step()
            if b.ram('mapPos') != last:
                last = b.ram('mapPos')
                changes += 1
                if last == pos - 4:
                    break
        res.append(changes == 1 and last == pos - 4 and b.ram('hstate') == 0)
        ok &= all(res)
        print('zone %d room %2d%s cell %2d: fly %s, drop %s, jump %s, flipped %s' % (
            (zone, r, ' mir' if mir else '    ', pos) + tuple('ok' if x else 'ERROR' for x in res)))
    for (zone, kind, mir), (pos, seed, r) in sorted(seen.items()):
        if zone or kind != 4:
            continue
        wins = {'left': [], 'right': []}
        for phase, out in ((0, 'left'), (0, 'right'), (60, 'left'), (60, 'right')):
            cell(zone, pos, seed, form=1, hy=159, hx=70, hflags=0x40, meter=16)
            b.poke('powers', b.ram('powers') | 1)
            b.wait(12 + phase)
            keys = [['up']] * 3 + [[]] * 3 + [['up']] * 3 + [[]] * 3
            drift = None
            for i in range(260):
                for k in ('etype', 'ewave', 'estate'):
                    b.poke(k, 0)
                x = b.ram('hx')
                if x > 79:
                    drift = 'left'
                elif x < 73:
                    drift = 'right'
                elif drift and abs(x - 76) < 2:
                    drift = None
                b.step(keys[i] if i < len(keys) else ['up'] + ([drift] if drift else []))
                if b.ram('mapPos') == pos - 4:
                    break
            left = b.ram('meter')
            for i in range(90):
                for k in ('etype', 'ewave', 'estate'):
                    b.poke(k, 0)
                b.step(['up', out] if b.ram('hy') > 157 and i < 8 else [out])
                if b.ram('hflags') & 0x40 or b.ram('mapPos') != pos - 4:
                    break
            s = b.state()
            wins[out].append(left if s['hflags'] & 0x40 and b.ram('mapPos') == pos - 4 and s['hstate'] == 0 else None)
        ok &= any(None not in w for w in wins.values())
        print('zone 1 room %d%s from the ground, controls only and with wind: meter left on leaving by the %s' % (
            r, ' mir' if mir else '', wins))
    kinds = set((r, m) for (z, k, m), (p, sd, r) in seen.items() if k >= 4)
    print('rooms with an open ceiling seen:', sorted(kinds))
    return ok and len(set(r for r, m in kinds)) == 6


def sc_east(b):
    b.wait(30)
    path = [(b.ram('zone'), b.ram('mapPos'), b.ram('room'))]
    foes = []
    def cross(key, edge, times):
        for _ in range(times):
            st0 = (b.ram('zone'), b.ram('mapPos'))
            for _ in range(40):
                b.poke('estate', 0); b.poke('etimer', 200)
                b.poke('hx', edge); b.poke('hy', 120); b.poke('hvy', 0)
                b.step([key])
                st = (b.ram('zone'), b.ram('mapPos'), b.ram('room'))
                if st != path[-1]:
                    path.append(st)
                if (st[0], st[1]) != st0:
                    break
            b.wait(6)
            st = (b.ram('zone'), b.ram('mapPos'), b.ram('room'))
            if st != path[-1]:
                path.append(st)
            foes.append(b.ram('ewave'))
    cross('right', 141, 4)
    far = b.ram('mapPos')
    b.wait(40)
    b.poke('hvx', 0)
    cross('left', 3, 4)
    print('path (zone, cell, room):', path)
    print('enemies on entry:', foes)
    cells = []
    for z, c, r in path:
        if z == 6 and (not cells or cells[-1] != c):
            cells.append(c)
    east_rooms = set(r for z, c, r in path if z == 6 and c > 0) - {20}
    return cells == [0, 1, 2, 3, 2, 1, 0] and far == 3 and path[-1][0] == 0 and \
        path[-1][1] == 3 and len(east_rooms) >= 1 and max(foes[:2]) >= 1


VS_POOL = [1, 4, 5, 6, 7, 8, 9, 10]


def vs_give(b, who, *forms, on=None):
    b.poke('caps', sum(1 << VS_POOL.index(f) for f in forms), who)
    b.poke('mapPos' if who else 'form', forms[-1] if on is None and forms else on or 0)


def vs_lines(b, n, keys=(), keys2=(), bad=None):
    for _ in range(n):
        b.step(keys, keys2=keys2)
        if bad is not None and b.sim.tia.lines_last_frame != FRAME_LINES:
            bad.append(b.sim.tia.lines_last_frame)


def vs_ghost_pos(f):
    gx = 12 + (f if f < 128 else f ^ 0xFF)
    a = (f << 1) & 0xFF
    if a & 0x80:
        a ^= 0xFF
    return gx, 84 + (a >> 1)


def vs_sand(b):
    return sum(bin(b.ram('sand', i)).count('1') for i in range(16))


def vs_p2(b, nm):
    if b.ram('seed', 1) & 0x40:
        return {'ex': lambda: b.ram('ox'), 'ey': lambda: b.ram('oy'),
                'etype': lambda: b.ram('cleared', 1)}[nm]()
    return b.ram(nm)


def vs_poke_p2(b, ex, ey):
    if b.ram('seed', 1) & 0x40:
        b.poke('ox', ex)
        b.poke('oy', ey)
    else:
        b.poke('ex', ex)
        b.poke('ey', ey)


def vs_cam(b):
    return b.ram('roomReq') >> 1


def vs_layout(b):
    lo = b.syms['TowerBase'] & 0xFF
    return [lo + k + 4 * vs_cam(b) - b.ram('bp0', 2 * k) for k in range(4)]


def vs_plats(b):
    import gen_assets
    out = []
    for a, row in enumerate(gen_assets.tower_grid(vs_layout(b))):
        c = 0
        while c < 32:
            d = c
            while d < 32 and row[d]:
                d += 1
            if d > c:
                out.append((a, 16 + 4 * c, 16 + 4 * d))
            c = d + 1
    return out


def vs_height(b, who):
    return 8 * vs_cam(b) + 159 - (b.ram('hy') if who == 0 else vs_p2(b, 'ey'))


class Climber:
    def __init__(self, b, who):
        self.b, self.who = b, who
        self.plats = vs_plats(b)
        self.t = 0
        self.goal = None
        self.prev_up = False
        self.stand = 0
        self.tabu = {}

    def keys(self, mode='up'):
        b = self.b
        self.t += 1
        x = b.ram('hx') if self.who == 0 else vs_p2(b, 'ex')
        h = vs_height(b, self.who)
        vy = b.sram('hvy' if self.who == 0 else 'evy')
        ground = bool(b.ram('hflags') & 0x40) if self.who == 0 else bool(b.ram('ewave') & 0x80)
        if mode == 'down':
            return ['down']
        out = []
        self.stand = self.stand + 1 if ground else 0
        if ground and (self.goal is None or self.stand == 2):
            c = [(abs((p[1] + p[2]) // 2 - 4 - x) + 40 * self.tabu.get(p, 0), -p[0], p)
                 for p in self.plats if 8 <= 8 * p[0] - h <= 42]
            self.goal = min(c)[2] if c else None
            if self.goal:
                self.tabu[self.goal] = self.tabu.get(self.goal, 0) + 1
        if self.goal is None:
            return out
        a, x0, x1 = self.goal
        dx = (x0 + x1) // 2 - 4 - x
        if abs(dx) > 2:
            out.append('right' if dx > 0 else 'left')
        up = False
        if ground and self.stand >= 3:
            up = abs(dx) < 52 or not any(8 * p[0] == h and p[1] - 4 < x + (8 if dx > 0 else -8) < p[2] for p in self.plats)
        elif not ground and vy >= -4 and h < 8 * a + 6:
            up = True
        if up and not self.prev_up:
            out.append('up')
        self.prev_up = 'up' in out
        return out


def vs_setup(b, hx, ex, bad, lives=0x66):
    for i in range(80):
        if b.ram('hstate') != 3 and b.ram('estate') in (1, 3, 7) and b.ram('hitstop') == 0:
            break
        vs_lines(b, 1, bad=bad)
    if b.ram('seed', 1) & 0x40:
        b.poke('ex', b.ram('ox'))
        b.poke('ey', b.ram('oy'))
        b.poke('etype', b.ram('cleared', 1))
    b.poke('seed', 0, 1)
    b.poke('cleared', lives)
    for k in range(4):
        b.poke('bp0', b.ram('bp0', 2 * k) - 4 * vs_cam(b), 2 * k)
    b.poke('roomReq', 0)
    for nm, v in (('mvx', 0), ('estate', 3), ('etimer', 0), ('epat', 0), ('my', 0),
                  ('evx', 0), ('evy', 0), ('hstate', 0), ('bttl', 0), ('hvx', 0),
                  ('hvy', 0), ('htimer', 0), ('hy', 159), ('ey', 159)):
        b.poke(nm, v)
    b.poke('hx', hx)
    b.poke('ex', ex)
    b.poke('hflags', 0x40 | (0x80 if ex < hx else 0))
    b.poke('ewave', (b.ram('ewave') | 0x80) & ~0x40)
    vs_lines(b, 2, bad=bad)


def sc_versus(b0):
    rom = b0.romfile
    b = Bot(rom, menu=None)
    R = b.ram
    bad = []
    b.wait(3)
    b.step(snap='vs_menu')
    b.start_versus()
    print('start: lives %02X hx %d ex %d oy %d estate %d' % (R('cleared'), R('hx'), R('ex'), R('mvx'), R('estate')))
    assert R('mode') & 0x08, 'versus did not start'
    assert R('room') == b.syms['L_VERSUS'], R('room')
    assert R('cleared') == 0x66 and (R('hx'), R('ex')) == (28, 124)
    assert R('mvx') > 0 and R('estate') == 1 and R('form') == 0 and R('mapPos') == 0
    b.step(snap='vs_start')
    b.poke('seed', 0, 1)
    b.poke('ex', R('hx') + 10)
    vs_lines(b, 1, keys2=['fire'], bad=bad)
    vs_lines(b, 20, bad=bad)
    print('protection: P1 hstate %d oy %d, P2 estate %d' % (R('hstate'), R('mvx'), R('estate')))
    assert R('hstate') != 3, 'P1 died while protected'
    assert R('estate') == 3, 'the hit did not end the P2 protection'
    vs_setup(b, 90, 100, bad)
    vs_lines(b, 1, keys2=['fire'], bad=bad)
    for i in range(25):
        vs_lines(b, 1, bad=bad)
        if R('hstate') == 3:
            break
    assert R('hstate') == 3 and R('cleared') == 0x65, ('P2 hit did not kill', R('hstate'), hex(R('cleared')))
    p2pos = (vs_p2(b, 'ex'), vs_p2(b, 'ey'))
    b.step(snap='vs_ko1')
    for i in range(60):
        vs_lines(b, 1, bad=bad)
        if R('hstate') != 3:
            break
    sand1 = vs_sand(b)
    print('P1 back in %d frames: hx %d hy %d oy %d | P2 %s -> %s | sand %d' % (
        i, R('hx'), R('hy'), R('mvx'), p2pos, (vs_p2(b, 'ex'), vs_p2(b, 'ey')), sand1))
    assert R('hstate') == 0 and R('hx') == 28 and R('hy') < 40 and R('mvx') > 0
    assert (vs_p2(b, 'ex'), vs_p2(b, 'ey')) == p2pos, 'P2 restarted too'
    assert sand1 > 0, 'no remains of P1'
    b.step(snap='vs_back1')
    vs_setup(b, 60, 72, bad, lives=0x65)
    vs_lines(b, 1, ['fire'], bad=bad)
    for i in range(25):
        vs_lines(b, 1, bad=bad)
        if R('estate') == 2:
            break
    assert R('estate') == 2 and R('cleared') == 0x55, ('P1 hit did not kill', R('estate'), hex(R('cleared')))
    hx0 = R('hx')
    b.step(snap='vs_ko2')
    for i in range(60):
        vs_lines(b, 1, bad=bad)
        if R('estate') != 2:
            break
    sand2 = vs_sand(b)
    print('P2 back in %d frames: ex %d estate %d etimer %d | P1 hx %d -> %d | sand %d' % (
        i, vs_p2(b, 'ex'), R('estate'), R('etimer'), hx0, R('hx'), sand2))
    assert R('estate') == 1 and vs_p2(b, 'ex') == 124 and vs_p2(b, 'ey') < 40 and R('etimer') > 0
    assert R('hx') == hx0, 'P1 restarted too'
    assert sand2 > sand1, 'no remains of P2'
    vs_lines(b, 150, bad=bad)
    sand3 = vs_sand(b)
    vs_lines(b, 150, bad=bad)
    print('sand after 150 frames: %d, after 300: %d' % (sand3, vs_sand(b)))
    assert vs_sand(b) == sand3 >= sand2, 'the sand vanished'
    b.step(snap='vs_sand')
    vs_setup(b, 140, 60, bad, lives=0x55)
    b.poke('seed', 4 << 3, 1)
    for i in range(70):
        vs_lines(b, 1, bad=bad)
        if R('seed', 1) & 0x80:
            break
    g = R('seed', 1)
    assert g & 0x80, 'the ghost did not appear'
    form = VS_POOL[g & 7]
    for i in range(3):
        vs_lines(b, 1, bad=bad)
        if R('seed', 1) & 0x40:
            break
    b.step(snap='vs_ghost')
    print('ghost %d (form %d), etype %02X estate %d' % (g & 7, form, R('etype'), R('estate')))
    cap = None
    for i in range(300):
        if not R('seed', 1) & 0x80:
            cap = i
            break
        gx, gy = vs_ghost_pos((R('frame') + 1) & 0xFF)
        vs_poke_p2(b, max(8, gx - 8), gy)
        b.poke('evy', 0)
        b.poke('hx', 140)
        vs_lines(b, 1, keys2=['fire'] if i % 20 == 0 else [], bad=bad)
    print('P2 captured at', cap, 'P2 form', R('mapPos'))
    assert cap is not None and R('mapPos') == form, ('P2 capture', cap, R('mapPos'), form)
    vs_setup(b, 30, 110, bad, lives=0x55)
    b.poke('mapPos', form)
    vs_lines(b, 1, bad=bad)
    b.step(snap='vs_p2power')
    assert R('caps', 1) & (1 << (g & 7)) and not R('caps'), 'the ghost was not kept'
    vs_setup(b, 20, 140, bad)
    b.poke('seed', 0x80 | 4, 1)
    cap = None
    for i in range(400):
        if not R('seed', 1) & 0x80:
            cap = i
            break
        gx, gy = vs_ghost_pos((R('frame') + 1) & 0xFF)
        b.poke('hx', max(8, min(135, gx - 8)))
        b.poke('hy', 159)
        b.poke('hflags', 0x40)
        b.poke('ex', 140) if not R('seed', 1) & 0x40 else b.poke('ox', 140)
        vs_lines(b, 1, ['fire'] if i % 10 == 0 else [], bad=bad)
    print('P1 captured at', cap, 'P1 form', R('form'))
    assert cap is not None and R('form') == 7, ('P1 capture', cap, R('form'))
    assert R('caps') == 0x10, hex(R('caps'))
    vs_setup(b, 20, 90, bad)
    b.step(snap='vs_p1power')
    vs_lines(b, 1, ['fire'], bad=bad)
    for i in range(40):
        vs_lines(b, 1, bad=bad)
        if R('estate') == 2:
            break
    print('P1 shot: P2 estate %d in %d frames' % (R('estate'), i))
    assert R('estate') == 2, 'the P1 power did not kill P2'
    vs_setup(b, 90, 100, bad, lives=0x11)
    vs_lines(b, 1, keys2=['fire'], bad=bad)
    vs_lines(b, 100, bad=bad)
    print('end: lives %02X P1 hstate %d' % (R('cleared'), R('hstate')))
    assert R('cleared') == 0x10 and R('hstate') == 3, 'the loser came back'
    b.step(snap='vs_gameover')
    p2c = R('scarfT')
    hud = [y for y, row in enumerate(b.sim.last_frame_pixels) if sum(1 for c in row if c == p2c) >= 6]
    print('GAME OVER in the P2 color ($%02X) on lines' % p2c, hud[:3], '...', hud[-3:])
    assert [y for y in hud if y > len(b.sim.last_frame_pixels) - 60], 'GAME OVER without the P2 color'
    b.step(['fire'])
    b.wait(3)
    print('back at the menu: mode %02X option %d form %d' % (R('mode'), R('mapPos'), R('form')))
    assert R('mode') == 0 and b.sim.cart.bank == 6 and R('form') == 0
    b.wait(5)
    b.step(['fire'])
    b.wait(3)
    print('story after versus: zone', R('zone'), 'room', R('room'), 'mode %02X' % R('mode'))
    assert R('zone') == 6 and not (R('mode') & 0x08)
    print('bad frames in versus:', len(bad), bad[:5])
    assert not bad
    return True


def sc_vstower(b0):
    rom = b0.romfile
    bad = []
    seen = set()
    for w in (0, 3, 9, 14, 17, 33):
        b = Bot(rom, menu=None)
        b.wait(w)
        b.start_versus()
        seen.add(tuple(vs_layout(b)))
        assert all(0 <= t <= 3 for t in vs_layout(b)), vs_layout(b)
    print('6 matches:', len(seen), 'different towers', sorted(seen))
    assert len(seen) >= 4
    R = b.ram
    top = b.syms['TOWER_MAX']

    def run(n, k1=(), k2=()):
        for _ in range(n):
            b.poke('seed', 0, 1)
            vs_lines(b, 1, k1() if callable(k1) else k1, k2() if callable(k2) else k2, bad)
            assert 24 <= R('hy') <= 160 and 24 <= vs_p2(b, 'ey') <= 160, (R('hy'), R('ey'))

    assert vs_cam(b) == 0 and R('hy') == R('ey') == 159
    run(5)
    run(6, ['down'], ['down'])
    assert R('hflags') & 0x20 and R('hy') == 159 and R('ey') == 159, 'fell through the floor'
    c = [Climber(b, 0), Climber(b, 1)]
    n = 0
    while vs_cam(b) < top and n < 1500:
        run(1, c[0].keys, c[1].keys)
        n += 1
        if n == 300:
            b.step(snap='vst_mid')
    print('top in %d frames: camera %d, heights %.1f and %.1f bands' % (
        n, vs_cam(b), vs_height(b, 0) / 8, vs_height(b, 1) / 8))
    assert vs_cam(b) == top
    b.step(snap='vst_top')
    run(60)
    h0 = vs_height(b, 0)
    drag = 0
    for i in range(64):
        run(1, (), ['down'])
        drag += R('hy') <= 25
    h1 = vs_height(b, 0)
    print('P2 dropped to %.1f, camera %d; P1 dragged from %.1f to %.1f (%d frames at the ceiling)' % (
        vs_height(b, 1) / 8, vs_cam(b), h0 / 8, h1 / 8, drag))
    assert vs_cam(b) < top - 8 and h1 < h0 and drag > 0
    run(60)
    cam = vs_cam(b)
    assert cam > 2, cam
    sand0 = vs_sand(b)
    for nm in ('mvx', 'etimer', 'epat', 'evx', 'bttl', 'hstate', 'htimer'):
        b.poke(nm, 0)
    b.poke('estate', 3)
    b.poke('hx', 76)
    b.poke('hy', R('ey'))
    b.poke('ex', 86)
    run(1, (), ['fire'])
    for i in range(25):
        b.poke('hy', min(150, max(30, R('ey'))))
        b.poke('hvy', 0)
        run(1)
        if R('hstate') == 3:
            break
    assert R('hstate') == 3, 'the P2 hit missed up high'
    side = 28 if vs_p2(b, 'ex') >= 72 else 124
    for i in range(60):
        run(1)
        if R('hstate') != 3:
            break
    print('P1 back: x %d y %d (camera %d -> %d)' % (R('hx'), R('hy'), cam, vs_cam(b)))
    assert R('hstate') == 0 and R('hx') == side and R('hy') < 40 and R('mvx') > 0
    b.step(snap='vst_back')
    for i in range(120):
        run(1)
        if R('hflags') & 0x40:
            break
    print('landed on a platform: y %d in %d frames' % (R('hy'), i))
    assert R('hflags') & 0x40 and R('hy') % 8 == 7 and (R('hy') < 159 or vs_cam(b) == 0)
    sand1 = vs_sand(b)
    assert sand1 > sand0, 'no remains'
    n = 0
    while (vs_cam(b) or vs_height(b, 0) > 8 or vs_height(b, 1) > 8) and n < 400:
        run(1, ['down'] if R('hy') < 150 or vs_cam(b) else (), ['down'])
        n += 1
    assert n < 400, 'did not reach the base'
    run(20)
    print('base in %d frames; remains %d -> %d' % (n, sand1, vs_sand(b)))
    assert vs_cam(b) == 0 and vs_sand(b) >= sand1
    b.step(snap='vst_base')
    print('bad frames:', len(bad), bad[:5])
    assert not bad
    return True


def vs_ghost_now(b, bad, wait_tick=True):
    b.poke('seed', 4 << 3, 1)
    for i in range(70):
        vs_lines(b, 1, bad=bad)
        if b.ram('seed', 1) & 0x80:
            return b.ram('seed', 1) & 7
    raise AssertionError('the ghost did not appear')


def vs_on_ghost(b, who, dx=4):
    gx, gy = vs_ghost_pos(b.ram('frame'))
    if who == 0:
        b.poke('hx', gx + dx)
        b.poke('hy', gy)
        b.poke('hvy', 0)
        b.poke('hflags', 0)
    else:
        vs_poke_p2(b, gx + dx, gy)
        b.poke('evy', 0)


def sc_vsghost(b0):
    rom = b0.romfile
    b = Bot(rom, menu=None)
    R = b.ram
    bad = []
    b.start_versus()
    vs_setup(b, 70, 20, bad)
    b.poke('estate', 1)
    b.poke('etimer', 250)
    vs_ghost_now(b, bad)
    drawn = 0
    for i in range(50):
        vs_on_ghost(b, 0)
        vs_lines(b, 1, bad=bad)
        drawn += bool(R('seed', 1) & 0x40)
        assert R('hstate') != 3, 'the ghost killed while materializing (frame %d)' % i
    print('materializing: 50 frames on top of it, alive; drawn at %d' % drawn)
    assert 10 <= drawn <= 14, drawn
    dead = None
    for i in range(40):
        vs_on_ghost(b, 0)
        vs_lines(b, 1, bad=bad)
        if R('hstate') == 3:
            dead = i
            break
    print('P1 touched: fell in %s frames, lives %02X, ghost %02X' % (dead, R('cleared'), R('seed', 1)))
    assert dead is not None and R('cleared') == 0x65 and R('seed', 1) & 0x80
    b.step(snap='vsg_p1dead')
    for i in range(60):
        vs_lines(b, 1, bad=bad)
        if R('hstate') != 3:
            break
    assert R('mvx') > 0
    for i in range(30):
        vs_on_ghost(b, 0)
        vs_lines(b, 1, bad=bad)
        assert R('hstate') != 3, 'the ghost killed the protected P1'
    print('protected P1 on top of the ghost: alive (oy %d)' % R('mvx'))
    b.poke('mvx', 250)
    b.poke('hx', 140)
    b.poke('etimer', 0)
    if not R('seed', 1) & 0x40:
        b.poke('estate', 3)
    dead = None
    for i in range(30):
        b.poke('hx', 140)
        vs_on_ghost(b, 1)
        vs_lines(b, 1, bad=bad)
        if R('estate') == 2:
            dead = i
            break
    print('P2 touched: fell in %s frames, lives %02X' % (dead, R('cleared')))
    assert dead is not None and R('cleared') == 0x55
    for i in range(60):
        vs_lines(b, 1, bad=bad)
        if R('estate') == 1:
            break
    b.poke('etimer', 250)
    for i in range(30):
        b.poke('hx', 140)
        vs_on_ghost(b, 1)
        vs_lines(b, 1, bad=bad)
        assert R('estate') != 2, 'the ghost killed the protected P2'
    print('protected P2 on top of the ghost: alive')
    b.poke('etimer', 0)
    if not R('seed', 1) & 0x40:
        b.poke('estate', 3)
    idx = R('seed', 1) & 7
    cap = None
    for i in range(20):
        b.poke('hx', 140)
        vs_on_ghost(b, 1, dx=-6)
        b.poke('evx', 13)
        vs_lines(b, 1, bad=bad)
        if not R('seed', 1) & 0x80:
            cap = i
            break
    print('P2 dash: captured at %s, form %d, estate %d' % (cap, R('mapPos'), R('estate')))
    assert cap is not None and R('mapPos') == VS_POOL[idx] and R('estate') != 2
    vs_setup(b, 70, 20, bad)
    b.poke('estate', 1)
    b.poke('etimer', 250)
    idx = vs_ghost_now(b, bad)
    vs_lines(b, 70, bad=bad)
    cap = None
    both = 0
    for i in range(120):
        hit = R('bttl') in (0x86, 0x87) and bool(R('seed', 1) & 0x40)
        both += hit
        vs_on_ghost(b, 0, dx=-4 if hit else -9)
        vs_lines(b, 1, ['fire'] if i % 12 == 0 else [], bad=bad)
        if not R('seed', 1) & 0x80 or R('hstate') == 3:
            cap = i
            break
    print('P1 hit with bodies touching: form %d, hstate %d, lives %02X (frames with both: %d)' % (
        R('form'), R('hstate'), R('cleared'), both))
    assert cap is not None and R('form') == VS_POOL[idx] and R('hstate') != 3
    print('bad frames:', len(bad), bad[:5])
    assert not bad
    return True


def sc_top(b0):
    rom = b0.romfile
    bad = []
    for form, keys in ((0, 'fire'), (0, 'dash'), (1, 'fire'), (2, 'fire'), (3, 'fire'),
                       (7, 'fire'), (8, 'fire')):
        for hy in range(2, 40, 4):
            b = Bot(rom)
            b.wait(40)
            b.poke('form', form)
            b.poke('meter', 16)
            for i in range(26):
                b.poke('hy', hy)
                b.poke('hvy', 0)
                k = []
                if keys == 'fire' and i == 4:
                    k = ['fire']
                if keys == 'dash' and i in (4, 6):
                    k = ['left']
                b.step(k)
                if b.sim.tia.lines_last_frame != FRAME_LINES:
                    bad.append((form, keys, hy, i, b.sim.tia.lines_last_frame))
    print('hits at the top of the screen: bad frames:', len(bad), bad[:4])
    return not bad


def guard_room(b):
    b.wait(5)
    for pos in (3, 2, 1, 11, 10, 9):
        b.poke('etype', 0)
        b.poke('ewave', 0)
        b.poke('zone', 0)
        b.poke('mapPos', pos)
        b.poke('hx', 3)
        b.wait(3)
        if b.ram('etype') >= 0x10:
            return pos
    return None


def ecto_kill(b, hx):
    b.poke('hx', hx)
    b.poke('my', 0)
    b.poke('ewave', 1)
    b.poke('estate', 2)
    b.poke('etimer', 0)
    b.poke('evy', 0)


def sc_ecto(b0):
    rom = b0.romfile
    ok = True
    for case in ('near', 'far', 'hits', 'leave'):
        b = Bot(rom)
        pos = guard_room(b)
        g = b.ram('etype')
        form = (g & 0x0F) + 1
        ecto_kill(b, 120 if case == 'far' else 40)
        if case == 'far':
            b.poke('ex', 20)
        seen = pale = 0
        got = None
        for i in range(400):
            keys = ['fire'] if case == 'hits' and i % 12 == 0 else []
            b.step(keys, snap='ecto_%s' % case if i % 3 == 0 else None)
            ecto = b.ram('estate') == 1 and b.ram('ewave') == 0
            seen += ecto
            if ecto and i % 3 == 0:
                pale += any(tvc(0xAE) in row for row in b.sim.last_frame_pixels)
            if case == 'leave' and seen == 10:
                b.poke('mapPos', pos - 1 if pos % 4 else pos + 1)
                b.poke('hx', 3)
                b.wait(5)
                break
            if b.ram('form') == form and got is None:
                got = i
                b.step(snap='ecto_%s_caught' % case)
                break
        pw = b.ram('powers') | (b.ram('powers', 1) << 8)
        unlocked = bool(pw >> (form - 1) & 1)
        if case == 'leave':
            good = unlocked and b.ram('form') == 0 and b.ram('estate') != 1 and seen >= 10
            print('ecto %-6s guardian $%02X: left the room with the ghost there -> form %d, power unlocked=%s'
                  % (case, g, b.ram('form'), unlocked))
        else:
            b.wait(20)
            f1 = b.ram('form')
            b.tap('down', 2)
            b.wait(20)
            f2 = b.ram('form')
            good = (got is not None and unlocked and f1 == form and f2 != form and pale >= 3
                    and b.ram('estate') == 0)
            print('ecto %-6s guardian $%02X: caught on frame %s (seen %d, pale %d) -> form %d; '
                  'down-down -> form %d' % (case, g, got, seen, pale, f1, f2))
        fl = b.sim.frame_lines[5:]
        badf = sum(1 for x in fl if x != FRAME_LINES)
        if badf:
            print('   bad frames:', badf)
        ok &= good and not badf
    return ok


def sc_vscolors(b0):
    rom = b0.romfile
    pal = [b0.rom[(b0.syms["VsColors"] & 0xFFF) + 3 * 4096 + i] for i in range(8)]
    seen, ok = set(), True
    for k in range(8):
        b = Bot(rom, menu=None)
        b.wait(1 + 9 * k)
        b.start_versus()
        b.wait(90)
        c1, c2 = set(), set()
        for f in range(2):
            b.step(snap='vscor_%d' % k)
            px = b.sim.last_frame_pixels
            hx, ex = b.ram('hx'), b.ram('ex')
            c1 |= {px[y][x] for y in range(len(px)) if px[y][hx - 12] for x in range(hx, hx + 9)}
            c2 |= {px[y][x] for y in range(len(px)) if px[y][ex + 12] for x in range(ex, ex + 9)}
        p1, p2 = b.ram('scarfPh'), b.ram('scarfT')
        good = 0 in c1 and p2 in pal and p2 in c2 and p2 not in c1
        print('match %d: P1 black, P2 $%02X: %s' % (k, p2, 'ok' if good else 'FAILED %s %s'
                                                     % (sorted(c1), sorted(c2))))
        ok &= good
        seen.add(p2)
    print('different P2 colors: %d' % len(seen))
    b.poke('cleared', 0x10)
    b.wait(200)
    b.step(['fire'])
    b.wait(5)
    b.step(['fire'])
    b.wait(30)
    b.step(snap='vscor_hist')
    px = b.sim.last_frame_pixels
    hx = b.ram('hx')
    red = {px[y][x] for y in range(len(px)) for x in range(max(0, hx - 12), hx + 12)}
    st = b.ram('mode') & 8 == 0 and tvc(0x42) in red
    print('story after versus: mode %02X, red scarf: %s' % (b.ram('mode'),
                                                                         'ok' if st else 'FAILED'))
    return ok and st and len(seen) >= 4


def sc_p2face(b0):
    rom = b0.romfile
    bad = []
    b = Bot(rom, menu=None)
    b.start_versus()
    vs_setup(b, 30, 110, bad)
    first = []
    t = b.sim.tia
    orig = t.write

    def w(a, v, cc):
        if (a & 0x3F) == 0x0C and not first:
            first.append(v & 8)
        return orig(a, v, cc)
    t.write = w

    def look(n, keys2=()):
        for _ in range(n):
            b.poke('seed', 0, 1)
            first.clear()
            vs_lines(b, 1, (), keys2, bad)
        first.clear()
        b.poke('seed', 0, 1)
        vs_lines(b, 1, (), (), bad)
        return 'left' if first and first[0] else 'right'
    def side(v):
        return 'left' if v else 'right'

    def attack(form, nm):
        b.poke('mapPos', form)
        face, blade, cut = set(), set(), set()
        for i in range(40):
            b.poke('seed', 0, 1)
            first.clear()
            vs_lines(b, 1, (), ['fire'] if i < 2 else (), bad)
            if first:
                face.add(side(first[0]))
            if b.ram('my'):
                blade.add(side(b.ram('mx') < b.ram('ex')))
            if b.ram('btn') & 4:
                cut.add(side(b.ram('btn') & 8))
        b.poke('mapPos', 0)
        one = lambda s: s.pop() if len(s) == 1 else '?' if s else '-'
        return [('%s: sprite' % nm, one(face)), ('%s: blade/shot' % nm, one(blade)),
                ('%s: white slash' % nm, one(cut))]
    res = []
    res.append(('walks left', look(20, ['left']), 'left'))
    res.append(('walks right', look(20, ['right']), 'right'))
    p1 = 'P1 behind' if b.ram('hx') < b.ram('ex') else 'P1 in front'
    for nm, got in attack(0, 'sword (%s)' % p1):
        res.append((nm, got, 'right'))
    look(12, ['left'])
    p1 = 'P1 behind' if b.ram('hx') > b.ram('ex') else 'P1 in front'
    for nm, got in attack(0, 'sword to the left (%s)' % p1):
        res.append((nm, got, 'left'))
    look(12, ['right'])
    for nm, got in attack(9, 'spike (P1 behind)'):
        if 'white' in nm:
            continue
        res.append((nm, got, 'right'))
    look(12, ['right'])
    for nm, got in attack(7, 'shot (P1 behind)'):
        if 'white' in nm:
            continue
        res.append((nm, got, 'right'))
    ok = not bad
    for nm, got, want in res:
        print('P2 %s: faces %s -> %s' % (nm, got, 'ok' if got == want else 'FAILED'))
        ok &= got == want
    return ok


def sc_vspowers(b0):
    rom = b0.romfile
    ok = True
    bad = []

    def fresh(hx, ex):
        b = Bot(rom, menu=None)
        b.start_versus()
        vs_setup(b, hx, ex, bad)
        b.poke('boostT', 0xC0)
        return b

    def run(b, n, keys=(), keys2=()):
        for _ in range(n):
            b.poke('seed', 0, 1)
            vs_lines(b, 1, keys, keys2, bad)

    def taps(b, who, d, n, gap=3):
        for i in range(n):
            run(b, 2, *(([d], ()) if who == 0 else ((), [d])))
            if i < n - 1:
                run(b, gap)

    def say(txt, good):
        nonlocal ok
        print(txt, '->', 'ok' if good else 'FAILED')
        ok &= bool(good)

    for who in (0, 1):
        nm = 'P%d' % (who + 1)

        def side(forms, on=0, x=76, rival=None):
            b = fresh(*((x, 140 if rival is None else rival) if who == 0 else (14 if rival is None else rival, x)))
            vs_give(b, who, *forms, on=on)
            return b

        def flying(b):
            return bool(b.ram('hflags') & 0x10) if who == 0 else bool(b.ram('evx') & 0x40)

        def ypos(b):
            return b.ram('hy') if who == 0 else vs_p2(b, 'ey')

        def xpos(b):
            return b.ram('hx') if who == 0 else vs_p2(b, 'ex')

        def worn(b):
            return b.ram('mapPos' if who else 'form')

        def keys(d):
            return ([d], ()) if who == 0 else ((), [d])

        for forms, want in (((4, 5), False), ((1, 5), True)):
            b = side(forms, on=5)
            run(b, 4)
            taps(b, who, 'up', 3)
            got = flying(b)
            good = got == want
            if want:
                fly, top = 0, 159
                for i in range(160):
                    run(b, 1, *keys('up'))
                    fly += flying(b)
                    top = min(top, ypos(b))
                good &= 80 <= fly <= 112 and top < 120
                got = '%d frames, up to y %d' % (fly, top)
            say('%s flight %s: %s' % (nm, 'with the Angel' if want else 'without the Angel', got), good)
        b = side((1, 5), on=5)
        run(b, 4)
        taps(b, who, 'up', 3)
        run(b, 25, *keys('up'))
        f0 = flying(b)
        taps(b, who, 'down', 2)
        run(b, 2)
        f1 = flying(b)
        say('%s down-down while flying: was flying=%s flies=%s scarf %s' % (nm, f0, f1, FORMS[worn(b)]),
            f0 and not f1 and worn(b) == 5)
        b = side((4, 6, 9), on=0)
        seq = [worn(b)]
        for i in range(5):
            taps(b, who, 'down', 2)
            run(b, 25)
            seq.append(worn(b))
        say('%s scarf swap: %s' % (nm, [FORMS[x] for x in seq]), seq == [0, 4, 6, 9, 0, 4])
        for forms, want in (((5, 10), False), ((5, 6), True)):
            b = side(forms, on=5)
            x0 = xpos(b)
            taps(b, who, 'left', 2)
            run(b, 16)
            d = x0 - xpos(b)
            say('%s dash %s: moved %d' % (nm, 'with the Oni' if want else 'without the Oni', d), (d > 25) == want)
        for forms, want in (((5, 6), False), ((5, 10), True)):
            for d in ('right', 'left'):
                x = 14 if d == 'right' else 140
                b = side(forms, on=5, x=x, rival=76)
                l0 = b.ram('cleared')
                taps(b, who, d, 3, gap=2)
                xs = []
                for i in range(45):
                    vs_lines(b, 1, (), (), bad)
                    xs.append(xpos(b))
                far = max(xs) >= 140 if d == 'right' else min(xs) <= 8
                ko = b.ram('cleared') != l0
                used = not b.ram('boostT') & (0x40 if who else 0x80)
                b.poke('frame', 250)
                run(b, 10)
                back = bool(b.ram('boostT') & (0x40 if who else 0x80))
                say('%s boost %-5s %s: crossed=%s killed=%s cost=%s recharged=%s' % (
                    nm, d, 'with the Raiju' if want else 'without the Raiju', far, ko, used, back),
                    (far and ko and used and back) if want else not (far or used))
        sp = []
        for forms in ((5,), (5, 7)):
            b = side(forms, on=5, x=16, rival=130)
            run(b, 10, *keys('right'))
            x0 = xpos(b)
            run(b, 32, *keys('right'))
            sp.append((xpos(b) - x0) / 32)
        say('%s run: %.2f px/frame, with the Demon %.2f' % (nm, *sp), sp[0] < 1.4 and sp[1] > 1.7)
        b = side((1, 5, 7), on=7, x=76, rival=90)
        if who == 0:
            vs_give(b, 1, on=0)
            run(b, 3, keys2=['fire'])
        else:
            run(b, 3, ['fire'])
        run(b, 25)
        say('%s fell: ghosts %02X, scarf %s' % (nm, b.ram('caps', who), FORMS[worn(b)]),
            b.ram('caps', who) == 0 and worn(b) == 0)
    b = fresh(76, 100)
    vs_give(b, 0, 1)
    run(b, 5)
    run(b, 2, ['down']); run(b, 1, ['down', 'fire']); run(b, 2)
    say('P1 ult in versus: meter %d flash %d' % (b.ram('meter'), b.ram('flash')), b.ram('flash') == 0)
    print('bad frames:', len(bad))
    return ok and not bad


def sc_vsbutton(b0):
    rom = b0.romfile
    ok = True
    bad = []
    table = {0: ((14, 20), (40,)), 1: ((14, 20), (40,)), 4: ((30,), ()), 5: ((), (14, 20, 40)), 6: ((30,), (90,)),
             7: ((24, 60, 90), ()), 8: ((14, 60, 90), ()), 9: ((14, 20), (50,)), 10: ((30, 90), ())}
    for who in (0, 1):
        for f, (hit, miss) in table.items():
            res = []
            for left in (False, True):
                for d in hit + miss:
                    b = Bot(rom, menu=None)
                    b.start_versus()
                    x = 130 if left else 20
                    y = x - d if left else x + d
                    vs_setup(b, *((x, y) if who == 0 else (y, x)), bad)
                    b.poke('boostT', 0xC0)
                    vs_give(b, who, f) if f else vs_give(b, who)
                    b.poke('hflags', 0x40 | (0x80 if left == (who == 0) else 0))
                    if who:
                        b.poke('ewave', (b.ram('ewave') & ~0x20) | (0x20 if left else 0))
                    b.poke('rng', 0x11)
                    l0 = b.ram('cleared')
                    for i in range(80):
                        b.poke('seed', 0, 1)
                        k = ['fire'] if i == 0 else []
                        snap = 'vsb_%d_%02d' % (who + 1, f) if i == (7 if f != 8 else 18) and not left and d == (hit + miss)[0] else None
                        b.step(k if who == 0 else (), keys2=k if who else (), snap=snap)
                        if b.sim.tia.lines_last_frame != FRAME_LINES:
                            bad.append(b.sim.tia.lines_last_frame)
                    ko = b.ram('cleared') != l0
                    res.append((('-' if left else '+') + str(d), ko, ko == (d in hit)))
            good = all(r[2] for r in res)
            print('P%d %-12s killed at %s, not at %s: %s' % (who + 1, FORMS[f], [r[0] for r in res if r[1]],
                                                          [r[0] for r in res if not r[1]], 'ok' if good else 'FAILED'))
            ok &= good
    for who in (0, 1):
        for delay, want in ((10, False), (50, True)):
            b = Bot(rom, menu=None)
            b.start_versus()
            vs_setup(b, 60, 76, bad)
            vs_give(b, who, 5)
            b.poke('hflags', 0x40)
            l0 = b.ram('cleared')
            for i in range(90):
                b.poke('seed', 0, 1)
                a, r = ['fire'] if i == 0 else [], ['fire'] if i == delay else []
                vs_lines(b, 1, a if who == 0 else r, r if who == 0 else a, bad)
            ko = b.ram('cleared') != l0
            print('P%d shield, rival sword %d frames later: fell=%s: %s' % (who + 1, delay, ko, 'ok' if ko == want else 'FAILED'))
            ok &= ko == want
    for who in (0, 1):
        b = Bot(rom, menu=None)
        b.start_versus()
        vs_setup(b, *((60, 140) if who == 0 else (140, 60)), bad)
        vs_give(b, who, 4)
        b.poke('hflags', 0x40)
        b.poke('rng', 0x11)
        k = ['up', 'fire']
        vs_lines(b, 1, k if who == 0 else (), k if who else (), bad)
        for i in range(70):
            b.poke('seed', 0, 1)
            vs_lines(b, 1, bad=bad)
        ox, oy = (b.ram('bx'), b.ram('by')) if who == 0 else (b.ram('mx'), b.ram('my'))
        if who == 0:
            b.poke('hx', ox); b.poke('hy', oy - 24); b.poke('hvy', 0)
        else:
            vs_poke_p2(b, ox, oy - 24); b.poke('evy', 0)
        ys = []
        for i in range(60):
            b.poke('seed', 0, 1)
            b.step(snap='vsb_ride%d' % (who + 1) if i == 40 else None)
            ys.append(b.ram('hy') if who == 0 else vs_p2(b, 'ey'))
        good = ys[-1] == ys[-20] == oy - 3 and oy < 130
        print('P%d on top of its object: y %d (top %d): %s' % (who + 1, ys[-1], oy - 3, 'ok' if good else 'FAILED'))
        ok &= good
    print('bad frames:', len(bad))
    return ok and not bad


DIGITS = {(7, 5, 5, 5, 7): '0', (2, 6, 2, 2, 7): '1', (7, 1, 7, 4, 7): '2', (7, 1, 7, 1, 7): '3',
          (5, 5, 7, 1, 1): '4', (7, 4, 7, 1, 7): '5', (7, 4, 7, 5, 7): '6', (7, 1, 1, 1, 1): '7',
          (7, 5, 7, 5, 7): '8', (7, 5, 7, 1, 7): '9'}


def read_score(b, versus):
    px = b.sim.last_frame_pixels
    xs, ys, w = ((13, 21, 136, 144), (214, 216, 217, 219, 220), 2) if versus else \
                ((129, 133, 137, 141), (216, 217, 218, 219, 221), 1)
    return ''.join(DIGITS.get(tuple(sum((px[y][x + c * w] != 0) << (2 - c) for c in range(3)) for y in ys), '?')
                   for x in xs)


def sc_score(b0):
    rom = b0.romfile
    bad = []

    def pts(b):
        return (b.ram('score') << 8) | b.ram('score', 1)

    def shown(b, versus, keys=(), snap='score'):
        b.step(keys, snap=snap)
        return read_score(b, versus)

    got = []
    for seed in range(1, 60, 9):
        b = Bot(rom)
        combat_room(b, wave=3, first_seed=seed)
        assert pts(b) & 0xFFF0 == 0, hex(pts(b))
        got = []
        for _ in range(700):
            if b.ram('hstate') == 3 or len(got) >= 2:
                break
            p0 = pts(b) & 0xFFF0
            keys = []
            if b.ram('estate') >= 3:
                dx = b.ram('ex') - b.ram('hx')
                if abs(dx) < 18 and b.ram('ey') > b.ram('hy') - 30:
                    if b.ram('bttl') == 0 and not (b.ram('btn') & 0x40):
                        keys = ['fire']
                elif abs(dx) > 14:
                    keys = ['right' if dx > 0 else 'left']
            vs_lines(b, 1, keys, bad=bad)
            if (pts(b) & 0xFFF0) != p0:
                got.append(pts(b))
        if len(got) >= 2:
            break
    print('enemies by sword: score', [hex(g) for g in got])
    assert got == [0x10, 0x20], got
    b = Bot(rom)
    combat_room(b, wave=9)

    def die(etype):
        b.poke('etype', etype); b.poke('ewave', 9); b.poke('estate', 2); b.poke('etimer', 0)
        b.poke('hitstop', 0); b.poke('evy', 0); b.poke('ey', 100)
        for i in range(6):
            vs_lines(b, 1, bad=bad)
        r = pts(b)
        b.poke('estate', 0); b.poke('etype', 0); b.poke('etimer', 250)
        return r
    tot = 0
    for etype, v in ((0, 10), (2, 10), (4, 10), (6, 100), (0x10, 250), (0x19, 250), (0x1A, 1000), (1, 10)):
        tot += v
        r = die(etype)
        assert r == int(str(tot), 16), (hex(etype), hex(r), tot)
    s = shown(b, False, snap='score_story')
    print('by kind: total %d, on screen %s' % (tot, s))
    assert s == '%04d' % tot, s
    b.poke('score', 0x99); b.poke('score', 0x80, 1)
    assert (die(0), die(0), die(0x1A)) == (0x9990,) * 3, hex(pts(b))
    print('stops at', hex(pts(b)))
    b.poke('score', 0x12); b.poke('score', 0x50, 1)
    b.poke('hstate', 3); b.poke('htimer', 0)
    for i in range(300):
        vs_lines(b, 1, bad=bad)
        if b.ram('zone') == 6 and b.ram('hstate') == 0:
            break
    s = shown(b, False, snap='score_last')
    col = max(b.sim.last_frame_pixels[218][129:144])
    print('new run: on screen %s, color %02X, mark %d' % (s, col, pts(b) & 1))
    assert s == '1250' and col == tvc(6) and pts(b) == 0x1251
    b.poke('mapPos', 3); b.poke('zone', 0); b.wait(2)
    assert die(0) == 0x10, hex(pts(b))
    s = shown(b, False)
    assert s == '0010' and max(b.sim.last_frame_pixels[218][129:144]) == tvc(0x0E), s

    b = Bot(rom, menu=None)
    b.start_versus()
    assert pts(b) == 0

    def ko(who):
        if who == 1:
            vs_setup(b, 90, 100, bad, lives=b.ram('cleared'))
            vs_lines(b, 1, keys2=['fire'], bad=bad)
        else:
            vs_setup(b, 60, 72, bad, lives=b.ram('cleared'))
            vs_lines(b, 1, ['fire'], bad=bad)
        p0 = pts(b)
        for i in range(30):
            vs_lines(b, 1, bad=bad)
            if pts(b) != p0:
                return pts(b)
        raise AssertionError('no point')
    seq = [ko(0), ko(0), ko(1), ko(0), ko(1)]
    s = shown(b, True, snap='score_versus')
    print('versus: score', [hex(x) for x in seq], 'on screen', s)
    assert seq == [0x100, 0x200, 0x201, 0x301, 0x302] and s == '0302', s
    vs_setup(b, 130, 20, bad, lives=0x33)
    vs_ghost_now(b, bad)
    vs_lines(b, 70, bad=bad)
    for i in range(80):
        b.poke('hx', 135); b.poke('mvx', 250)
        if not b.ram('seed', 1) & 0x40 and b.ram('estate') == 1:
            b.poke('estate', 3)
        b.poke('etimer', 0)
        vs_on_ghost(b, 1)
        vs_lines(b, 1, bad=bad)
        if b.ram('estate') == 2:
            break
    print('P2 on the ghost: score', hex(pts(b)))
    assert pts(b) == 0x402, hex(pts(b))
    for nm, v in (('seed', 0),):
        b.poke(nm, v, 1)
    vs_setup(b, 60, 72, bad, lives=0x11)
    vs_lines(b, 1, ['fire'], bad=bad)
    vs_lines(b, 60, bad=bad)
    assert pts(b) == 0x502 and b.ram('cleared') == 0x01, (hex(pts(b)), hex(b.ram('cleared')))
    seen = set()
    for i in range(140):
        s = shown(b, True, snap='score_over%d' % (b.ram('frame') >> 6 & 1))
        seen.add(s if s == '0502' else 'text')
        bad += [x for x in b.sim.frame_lines[-1:] if x != FRAME_LINES]
    print('GAME OVER shows', sorted(seen))
    assert seen == {'0502', 'text'}
    vs_lines(b, 1, ['fire'], bad=None)
    b.wait(5)
    b.start_versus()
    b.wait(5)
    print('another match: score', hex(pts(b)), 'lives %02X' % b.ram('cleared'))
    assert pts(b) == 0x502 and b.ram('cleared') == 0x66
    b.poke('cleared', 0x01); b.poke('ehp', 0)
    b.wait(120)
    b.step(['fire'])
    b.wait(5)
    b.step(['fire'])
    b.wait(5)
    print('story after: zone', b.ram('zone'), 'score', hex(pts(b)))
    assert b.ram('zone') == 6 and pts(b) & 0xFFF0 == 0
    print('bad frames:', len(bad), bad[:5])
    assert not bad
    return True


if __name__ == '__main__':
    main()
