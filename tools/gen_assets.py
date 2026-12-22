import os, sys, math, random, colorsys
import vcsim

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'gen')
TV = 'NTSC'

NECK_ROW = 8
HERO = {
'idle0': """
........
........
........
........
..XXXX..
.XXXXXX.
XXXXX.X.
..XXXX..
...XX...
.XXXXXX.
X.XXXX.X
X.XXXX.X
..XXXX..
..XX.XX.
..X...X.
.XX...XX""",
'idle1': """
........
........
........
........
........
..XXXX..
.XXXXXX.
XXXXX.X.
..XXXX..
.XXXXXX.
X.XXXX.X
X.XXXX.X
..XXXX..
..XX.XX.
..X...X.
.XX...XX""",
'run0': """
........
........
........
........
...XXXX.
..XXXXXX
.XXXXX.X
...XXXX.
....XX..
..XXXXX.
.X.XXX.X
X..XXX..
...XXX..
..XX.XX.
.XX...XX
XX.....X""",
'run1': """
........
........
........
........
...XXXX.
..XXXXXX
.XXXXX.X
...XXXX.
....XX..
..XXXXX.
..XXXXX.
.X.XXX..
...XXX..
..XXXX..
.X...XX.
.....XX.""",
'run2': """
........
........
........
........
...XXXX.
..XXXXXX
.XXXXX.X
...XXXX.
....XX..
..XXXXX.
..XXXX..
..XXXX..
...XXX..
...XXXX.
....XX..
....XX..""",
'run3': """
........
........
........
........
...XXXX.
..XXXXXX
.XXXXX.X
...XXXX.
....XX..
..XXXXX.
..XXXX.X
.X.XXX..
...XXXX.
..XX..X.
.XX..X..
XX......""",
'run4': """
........
........
........
........
...XXXX.
..XXXXXX
.XXXXX.X
...XXXX.
....XX..
..XXXXX.
.X.XXX.X
X..XXX..
...XXX..
..XX.XX.
.X....X.
X......X""",
'run5': """
........
........
........
........
...XXXX.
..XXXXXX
.XXXXX.X
...XXXX.
....XX..
..XXXXX.
.X.XXX.X
X..XXX..
...XXX..
..XX.XX.
.X....X.
.......X""",
'jump': """
........
........
........
........
..XXXX..
.XXXXXX.
XXXXX.X.
..XXXX..
...XX...
.XXXXXXX
X.XXXX..
..XXXX..
..XXXX..
.XX..XX.
.X....X.
........""",
'fall': """
........
........
........
X......X
X.XXXX.X
XXXXXXXX
.XXXX.X.
..XXXX..
...XX...
..XXXX..
..XXXX..
..XXXX..
..XXXX..
..X..X..
.XX..XX.
........""",
'crouch': """
........
........
........
........
........
........
........
..XXXX..
.XXXXXX.
XXXXX.X.
..XXXX..
...XX...
.XXXXXX.
XXXXXXXX
.XX..XX.
XX....XX""",
'slash': """
........
........
........
........
...XXXX.
..XXXXXX
..XXXX.X
...XXXX.
....XX..
..XXXXXX
.XXXXXX.
X.XXXX..
..XXXX..
..XX.XX.
.XX...X.
XX....XX""",
'dash': """
........
........
........
........
........
....XXXX
..XXXXXX
.XXXXX.X
.XXXXXX.
XXXXXXXX
.XXXXX..
..XXXX..
.XXXX...
XXX.XX..
XX...XX.
.....XX.""",
}
HERO['climb'] = """
........
........
........
..X..XX.
..XXXXX.
..XXXX..
..XXXX..
...XX...
.XXXXXX.
X.XXXX..
X.XXXX..
X.XXXX..
..XXXX..
..XX.XX.
..XX.XX.
..XX...."""
HERO['windup'] = """
........
........
........
........
.XXXX...
XXXXXX..
XXXX.X..
.XXXX...
X..XX...
XXXXXXX.
..XXXX.X
..XXXX..
..XXXX..
..XX.XX.
.XX...X.
XX....XX"""
HERO['follow'] = """
........
........
........
........
........
...XXXX.
..XXXXXX
..XXXX.X
...XXXX.
....XX..
.XXXXXXX
X.XXXX.X
..XXXX..
.XX..XX.
XX....X.
X.....XX"""


def hero_head(t):
    return ['.' * t + p + '.' * (8 - t - len(p)) for p in ('XXXX', 'XXXXX', 'XXX.XX', 'XXXX')]


HEAD_AT = {
    'idle0': (4, 2, 4), 'jump': (4, 2, 4), 'slash': (4, 2, 4), 'crouch': (7, 2, 4),
    'follow': (5, 2, 4), 'dash': (5, 2, 3), 'windup': (4, 1, 4),
    'run0': (4, 2, 4), 'run1': (4, 2, 4), 'run2': (4, 2, 4), 'run3': (4, 2, 4),
    'run4': (4, 2, 4), 'run5': (4, 2, 4),
}


def put_head(txt, top, t, n):
    rows = txt.strip('\n').split('\n')
    for i, h in enumerate(hero_head(t)[:n]):
        rows[top + i] = h
    return '\n' + '\n'.join(rows)


for _nm, (_top, _t, _n) in HEAD_AT.items():
    HERO[_nm] = put_head(HERO[_nm], _top, _t, _n)
_f = HERO['fall'].strip('\n').split('\n')
_f[5] = 'X.XXXXXX'
_f[6], _f[7] = hero_head(2)[2], hero_head(2)[3]
HERO['fall'] = '\n' + '\n'.join(_f)


def add_ears(txt):
    rows = [list(r) for r in txt.strip('\n').split('\n')]
    top = next(i for i, r in enumerate(rows) if 'X' in r)
    if top == 0:
        return txt
    cols = [i for i, ch in enumerate(rows[top]) if ch == 'X']
    l, r = cols[0], cols[-1]
    if r - l >= 2:
        rows[top - 1][l] = 'X'
        rows[top - 1][r] = 'X'
    return '\n' + '\n'.join(''.join(r) for r in rows)


for _nm in list(HERO):
    if _nm not in ('fall', 'climb'):
        HERO[_nm] = add_ears(HERO[_nm])

def flip_frame(txt):
    rows = txt.strip('\n').split('\n')
    assert all('X' not in r for r in rows[:3])
    return '\n' + '\n'.join(rows[:3] + rows[3:][::-1])


for _nm in ('run2', 'run0'):
    HERO[_nm + 'F'] = flip_frame(HERO[_nm])
HERO_ORDER = ['idle0', 'run0', 'run1', 'run2', 'run3', 'run4', 'run5', 'jump', 'fall',
              'crouch', 'slash', 'windup', 'follow', 'dash', 'climb', 'run2F', 'run0F']
ZONE_ONLY = ['climb', 'run0F']
HERO_ROWS = 13
ENEMY_ROWS = 14
HERO_BOB = {'run4': -2}
RUN_POSE = [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 4, 4, 4, 5, 5, 5]

SLAB = {
'slab': [0] * 12 + [0xFF] * 4,
'slab_eye': [0] * 12 + [0xFF, 0xF7, 0xFF, 0xFF],
'hang': [0] * 2 + [0x08] * 10 + [0xFF] * 4,
'cata_up': [0] * 6 + [0xFF, 0xFF, 0x24, 0x42, 0x24, 0x42, 0x24, 0x42, 0xFF, 0xFF],
}
SLAB_ORDER = ['slab', 'slab_eye', 'hang', 'cata_up']

ENEMY = {
'hitodama0': """
........
........
........
........
........
...X....
...XX...
..XXX...
..XXXX..
.XXXXX..
.XX.XXX.
.XXXXXX.
.XXXXXX.
..XXXX..
...XX...
........""",
'hitodama1': """
........
........
........
........
....X...
...XX...
...XXX..
..XXXX..
.XXXXX..
.XXXX.X.
.XXX.XX.
.XXXXXX.
.XXXXXX.
..XXXX..
...XX...
........""",
'kasa0': """
........
........
...XX...
..XXXX..
.XXXXXX.
XXX..XXX
XXXXXXXX
XXXXXXXX
X..XX..X
...XX...
...XX...
...XX...
...XX...
...XX...
...XXX..
....XX..""",
'kasa1': """
........
........
........
...XX...
..XXXX..
.XXXXXX.
XXX..XXX
XXXXXXXX
XXXXXXXX
X..XX..X
...XX...
...XX...
...XX...
...XX...
..XXX...
..XX....""",
'gaki0': """
........
........
........
........
..XXX...
.XXXXX..
.X.X.X..
.XXXXXX.
..XXX.X.
.XXXXX..
X.XXXX..
X.XXXXX.
..XXXXX.
..XX.XX.
.XX...X.
.X....XX""",
'gaki1': """
........
........
........
........
..XXX...
.XXXXX..
.X.X.X..
.XXXXXX.
..XXX.X.
.XXXXX..
X.XXXX..
..XXXXX.
X.XXXXX.
..XX.XX.
..X...XX
.XX.....""",
}
ENEMY.update({
'onryo0': """
........
........
...XXX..
..XXXXX.
..X.XXX.
..XXXXX.
..XXXXXX
.XXXXXX.
XXXXXXX.
..XXXXXX
.XXXXXX.
.XXXXXXX
XXXXXXX.
.XXXXXX.
.XX.XX..
X..X..X.""",
'onryo1': """
........
........
...XXX..
..XXXXX.
..X.XXX.
..XXXXX.
..XXXXXX
.XXXXXX.
XXXXXXX.
..XXXXXX
.XXXXXX.
XXXXXXX.
.XXXXXXX
.XXXXXX.
..XX.XX.
.X..X..X""",
'chochin0': """
........
........
...XX...
..XXXX..
.X....X.
XXXXXXXX
X..X...X
X.XX...X
XXXXXXXX
XXXXXXXX
X..XX..X
XX.XX.XX
.XXXXXX.
...XX...
...XX...
...X....""",
'chochin1': """
........
........
...XX...
..XXXX..
.X....X.
XXXXXXXX
X..X...X
X.XX...X
XXXXXXXX
X......X
XXXXXXXX
X.XXX..X
XX.X..XX
.XXXXXX.
...XX...
....X...""",
'ittan0': """
........
........
........
XXX.....
XXXX....
.XXXX...
..XXXX..
...XXXXX
....XXXX
....XXX.
...XXX..
..XXX...
.XXX....
.XX.....
.X......
........""",
'ittan1': """
........
........
........
.....XXX
....XXXX
...XXXX.
..XXXX..
XXXXX...
XXXX....
.XXX....
..XXX...
...XXX..
....XXX.
.....XX.
......X.
........""",
})
ENEMY_ORDER = ['hitodama0', 'hitodama1', 'kasa0', 'kasa1', 'gaki0', 'gaki1']
ENEMY_ORDER_B = ['onryo0', 'onryo1', 'chochin0', 'chochin1', 'ittan0', 'ittan1']
ENEMY_ORDER_C = ['onryo0', 'onryo1', 'kasa0', 'kasa1', 'gaki0', 'gaki1']
ENEMY_SETS = [ENEMY_ORDER, ENEMY_ORDER_B, ENEMY_ORDER_C]

BLOB = """
........
........
........
........
...XX...
..XXXX..
.XXXXXX.
.XXXXXX.
XXXXXXXX
XXXXXXXX
.XXXXXX.
.XXXXXX.
..XXXX..
...XX...
........
........"""

GUARD = {
'phantom': """
........
..XXXX..
.XXXXXX.
XXXXXXXX
XX.XX.XX
XX.XX.XX
XXXXXXXX
XXXXXXXX
XXX..XXX
XXXXXXXX
XXXXXXXX
XXXXXXXX
XXXXXXXX
XXXXXXXX
X.XX.XX.
.X..X..X""",
'oni': """
X.....X.
XX...XX.
.XXXXX..
.X.X.XX.
.XXXXXX.
.XX.X.X.
..XXXX.X
.XXXXXXX
XXXXXXXX
X.XXXX.X
X.XXXX..
..XXXX..
..X..X..
.XX..XX.
XXX..XXX
XXX..XXX""",
'demon': """
.X....X.
.XX..XX.
..XXXX..
..X.X.X.
X.XXXX.X
XX.XX.XX
XXXXXXXX
X.XXXX.X
..XXXX..
..XXXX..
..XXXX..
..X..X..
..X..X..
..X..X.X
.XX..XXX
.XX..XX.""",
'yokai': """
........
X.......
XX...X.X
XXX..XXX
.XX..XXX
.XXX.X.X
..XXXXXX
..XXXX.X
.XXXXXXX
XXXXXX..
XXXXXX..
.XXXXX..
.XX.XX..
.X...X..
.X...X..
XX..XX..""",
'angel': """
..XXXX..
........
...XX...
..XXXX..
X..XX..X
XX.XX.XX
XXXXXXXX
XXXXXXXX
.XXXXXX.
..XXXX..
..XXXX..
.XXXXXX.
.XXXXXX.
XXXXXXXX
XXXXXXXX
.X.XX.X.""",
'wraith': """
..XXXX..
.XXXXXX.
.XX.XXX.
.XXXXXX.
XXXXXXX.
XXXXXXXX
.XXXXX.X
.XXXXXX.
.XXXXX..
.XXXXX..
.XXXXXX.
.XXXXXX.
..XXXXX.
..XXXX..
...XXX..
....X...""",
'poltergeist': """
X.......
X..XX...
X.......
XXXX..X.
X..X....
X..X.XX.
........
.XX.....
X..X..X.
.XX....X
....XXX.
.X..X.X.
XXX.XXX.
.X..X.X.
....X.X.
....X.X.""",
'banshee': """
X.X..X.X
.XXXXXX.
XXXXXXXX
XX.XX.XX
XXXXXXXX
.XX..XX.
.X....X.
.XX..XX.
..XXXX..
.XXXXXX.
XXXXXXXX
X.XXXX.X
..XXXX..
.XXXXXX.
XX.XX.XX
X..X..X.""",
'hantu': """
........
...XXX..
..XXXXX.
..X.XXXX
..XXXXX.
...XXX.X
.XXXXXX.
XXXXXXX.
X.XXXX..
..XXXX..
.XXXXX..
.XXXXXX.
XXXXXXX.
XXXXXXXX
X.X.X.X.
........""",
'raiju': """
........
........
........
........
.......X
......X.
X.X..XX.
XXX...X.
XXXX...X
X.XXXXXX
XXXXXXX.
.XXXXXX.
..XXXXX.
..X.X.X.
.XX.XX..
XX..X...""",
'death0': """
....XXX.
...XXXXX
X.XXXXX.
XXX.X.X.
XXXXXXX.
X.XXXXX.
X.X.X.X.
X.XXXXXX
XXXXXXXX
X.XXXXX.
X.XXXXX.
X.XXXXXX
X.XXXXXX
X.XXXXXX
X.XXXXXX
X.X.X.X.""",
'death1': """
...XXX..
..XXXXX.
.XXXXXX.
.X.X.XX.
.XXXXXX.
..XXXXX.
.X.X.X.X
XXXXXXXX
XXXXXXX.
.XXXXXX.
.XXXXX..
XXXXXXX.
XXXXXXX.
XXXXXXXX
XXXXXXXX
X.X.X.X.""",
}
GUARD_ORDER = ['angel', 'wraith', 'phantom', 'poltergeist', 'banshee', 'oni',
               'demon', 'yokai', 'hantu', 'raiju', 'death0', 'death1']


def parse_sprite(txt):
    rows = [r for r in txt.strip('\n').split('\n')]
    assert len(rows) == 16, (len(rows), txt)
    out = []
    for r in rows:
        assert len(r) == 8, r
        v = 0
        for i, ch in enumerate(r):
            if ch != '.':
                v |= 0x80 >> i
        out.append(v)
    return out[::-1]


SLASH = ["""
..###...
#######.
...#####
.....###
......##
.......#
........
........
........
........
........
........
........
........
........
........""", """
###.....
.####...
...###..
....###.
....####
.....###
.....###
.....###
.....###
....####
....###.
...####.
..####..
.###....
#.......
........""", """
........
........
........
........
........
........
.......#
........
.......#
......#.
......#.
.....##.
....##..
..###...
###.....
........"""]


SPIKE = """
.......#
.......#
......##
......##
.....###
.....##.
....###.
....##..
...####.
...##.#.
..####..
..##.#..
.####..#
.##.#.##
####.###
########"""
SPIKE_K = 10


def crumble_frames(sprite_rows, seed, keep=(0.75, 0.5, 0.3), steps=(2, 5, 40)):
    rnd = random.Random(seed)
    g = [[(sprite_rows[r] >> (7 - c)) & 1 for c in range(8)] for r in range(16)]
    out = []
    done = 0
    for k, st in zip(keep, steps):
        cells = [(r, c) for r in range(16) for c in range(8) if g[r][c]]
        total = sum(sprite_rows[i] and bin(sprite_rows[i]).count('1') for i in range(16))
        target = int(total * k)
        rnd.shuffle(cells)
        for r, c in cells[:max(0, len(cells) - target)]:
            g[r][c] = 0
        for _ in range(st - done):
            for r in range(14, -1, -1):
                cols = list(range(8)) if rnd.random() < .5 else list(range(7, -1, -1))
                for c in cols:
                    if not g[r][c]:
                        continue
                    if not g[r + 1][c]:
                        g[r][c], g[r + 1][c] = 0, 1
                        continue
                    opts = [d for d in (-1, 1) if 0 <= c + d < 8 and not g[r + 1][c + d]]
                    if opts:
                        d = rnd.choice(opts)
                        g[r][c], g[r + 1][c + d] = 0, 1
        done = st
        rows = []
        for r in range(16):
            v = 0
            for c in range(8):
                if g[r][c]:
                    v |= 0x80 >> c
            rows.append(v)
        out.append(rows[::-1])
    return out


SCARF_RED = 0x42
SCARF_COLORS = [0x42, 0x0E, 0xAA, 0x66, 0xF6, 0x5A, 0x86, 0x36, 0xC6, 0x9E, 0x1E]
SCARF_CLASSES = [
    (1, 1, [2, 2, 3, 3, 2, 1, 1, 1]),
    (1, 1, [7, 7, 6, 1, 1, 6, 7, 7]),
    (1, 1, [4, 4, 3, 1, 1, 3, 4, 4]),
]
SCARF_PH = 8
WIN_TOP = 12
NECK_IDX = 15 - NECK_ROW
SCARF_LO = NECK_IDX - 1
SCARF_W = 8


def hm_byte(v):
    assert 0 <= v <= 15, v
    return v << 4


def scarf_tables():
    c0 = []
    hmt = {}
    offs = {}
    for ci, (up, down, wave) in enumerate(SCARF_CLASSES):
        top, bot = NECK_IDX + up, NECK_IDX - down
        n = 16 + SCARF_PH - 1
        lo, hi = bot, top + SCARF_PH - 1
        for side in (0, 1):
            tail_up = side == 1
            per = [0] * n
            for j in range(lo, hi + 1):
                k = (j - lo) % SCARF_PH
                if tail_up:
                    k = (SCARF_PH - 1 - k)
                per[j] = wave[k]
            hmt[(ci, side)] = per
            neck_x = -3 if side == 0 else 3
            for ph in range(SCARF_PH):
                p = per[ph:ph + 16]
                if not tail_up:
                    s = sum(2 * p[k] for k in range(top + 1, WIN_TOP + 1))
                else:
                    s = sum(2 * p[k] for k in range(bot + 1, WIN_TOP + 1)) + p[bot]
                offs[(ci, side, ph)] = (neck_x + s - 1) % 160
    top, bot = NECK_IDX + 1, NECK_IDX - 1
    for col in map(tv_color, SCARF_COLORS):
        assert col & 2, hex(col)
        t = [0] * 16
        for r in range(bot, top + 1):
            t[r] = col
        c0.append(t)
    return c0, hmt, offs


CHAKRA_C = [0x9A, 0x84, 0x80, 0x86, 0x88, 0x84, 0xAE, 0x80]
CHAKRA_PH = 8


def chakra_table():
    assert len(CHAKRA_C) == CHAKRA_PH
    assert sum(1 for c in CHAKRA_C if c & 2) == 3
    return [tv_color(CHAKRA_C[j % CHAKRA_PH], bit1=True) for j in range(16 + CHAKRA_PH - 1)]


def _half(*rows19):
    assert len(rows19) == 19, len(rows19)
    rows = ['#' * 16] + list(rows19) + ['#' * 16]
    for r in rows:
        assert len(r) == 16, r
    for r in rows[1:20]:
        assert r[:2] == '..', 'edge must stay clear: ' + r
    return rows

E = '.' * 16
HALVES = {
'plain':    _half(*[E] * 19),
'cubes':    _half(*[E] * 18 + ['....##....##....']),
'step':     _half(*[E] * 17 + ['......####......'] * 2),
'float':    _half(*[E] * 13 + ['..........####..'] + [E] * 2 + ['....######......'] * 3),
'tiers':    _half(*[E] * 10 + ['..#####.........'] + [E] * 2 + ['...........####.'] + [E] * 2 +
                  ['......###.......'] * 3),
'pillar':   _half(*[E] * 14 + ['..........##....'] * 2 + ['....###...##....'] * 3),
'shelf':    _half(*[E] * 12 + ['...##########...'] + [E] * 3 + ['......##........'] * 3),
'overhang': _half(*['.....########...'] * 5 + ['.......####.....'] + [E] * 9 +
                  ['........#####...'] + [E] * 3),
'stairs':   _half(*[E] * 10 + ['..###...........'] + [E] * 2 + ['......###.......'] + [E] * 2 +
                  ['...........##...'] * 3),
'wall':     _half(*[E] * 14 + ['...........##...'] * 2 + ['......###..##...'] * 3),
'perch':    _half(*[E] * 8 + ['...#####........'] + [E] * 3 + ['.........####...'] + [E] * 2 +
                  ['....####........'] + [E] * 3),
'ledges':   _half(*[E] * 6 + ['........#####...'] + [E] * 2 + ['...#####........'] + [E] * 2 +
                  ['........######..'] + [E] * 2 + ['...#####........'] + [E] * 3),
'canopy':   _half(*[E] * 5 + ['..############..'] + [E] * 4 + ['......#####.....'] + [E] * 4 +
                  ['..####..........'] + [E] * 3),
'mound':    _half(*[E] * 16 + ['.......##.......', '.....######.....', '...##########...']),
'cliff':    _half(*[E] * 8 + ['.....HHH.#######'] * 8 + ['.........#######'] * 3),
'tower':    _half(*[E] * 5 + ['.....HHH.###....'] * 4 + ['.....HHH.###.###'] +
                  ['.....HHH.###....'] * 3 + ['.....HHH.###.###'] + ['.....HHH.###....'] * 2 +
                  ['.........###....'] * 3),
'blocks':   _half(*[E] * 14 + ['...####.........'] + [E] + ['.........###....'] * 3),
'gate':     _half(*[E] * 8 + ['.......###......'] + [E] * 3 + ['....#########...'] + [E] * 3 +
                  ['....##.....##...'] * 3),
}
HALF_SET = [
    ['cubes', 'step', 'float', 'tiers', 'mound', 'ledges', 'canopy', 'gate', 'cliff', 'tower'],
    ['pillar', 'shelf', 'overhang', 'stairs', 'wall', 'perch', 'blocks', 'ledges', 'canopy',
     'cliff', 'tower'],
]
HALF_SET.append(sorted(set(HALF_SET[0]) | set(HALF_SET[1])))
LADDER_BONUS = 14
KINDS = ['F', 'D', 'U', 'UD']
KIND_QUOTA = {'F': 2, 'D': 2, 'U': 1, 'UD': 1}
PIT_COLS = range(13, 19)


def half_ladders(name):
    H = HALVES[name]
    out = []
    for c in range(16):
        for b in range(21):
            if H[b][c] == 'H' and (c == 0 or H[b][c - 1] != 'H') and (b == 0 or H[b - 1][c] != 'H'):
                bb = b
                while bb + 1 < 21 and H[bb + 1][c] == 'H':
                    bb += 1
                assert H[b][c:c + 3] == 'HHH', name
                assert bb <= 16, 'ladder must hang free: ' + name
                out.append((c, b, bb))
    return out


def room_ladders(lname, rname):
    return ([(c, t, b) for c, t, b in half_ladders(lname)] +
            [(31 - c - 2, t, b) for c, t, b in half_ladders(rname)])


def compose(lname, rname, kind):
    L, R = HALVES[lname], HALVES[rname]
    g = []
    for b in range(21):
        row = [1 if ch == '#' else 0 for ch in L[b] + R[b][::-1]]
        g.append(row)
    for lc, t, bb in room_ladders(lname, rname):
        for b in range(t, bb + 1):
            g[b][lc] = g[b][lc + 2] = 1
            g[b][lc + 1] = 1 if (b - t) % 2 == 0 else 0
    if 'D' in kind:
        for b in (17, 18, 19, 20):
            for c in PIT_COLS:
                g[b][c] = 0
    if 'U' in kind:
        for c in PIT_COLS:
            g[0][c] = 0
    for b in range(21):
        if g[b][15] != g[b][16]:
            g[b][15] = g[b][16] = 1
    return g


def _body_clear(g, c, feet):
    if c < 0 or c > 30:
        return False
    for b in range(feet - 2, feet + 1):
        if b < 0 or b > 20 or g[b][c] or g[b][c + 1]:
            return False
    return True


def _stand(g, c, s):
    return 0 <= c <= 30 and s <= 20 and (g[s][c] or g[s][c + 1]) and _body_clear(g, c, s - 1)


def _fall(g, c, feet):
    for s in range(feet + 1, 21):
        if g[s][c] or g[s][c + 1]:
            return (c, s) if _stand(g, c, s) else None
    return 'PIT'


def reach(g, start, max_up=3, max_dx=9, ladders=()):
    seen = {start}
    todo = [start]
    while todo:
        n = todo.pop()
        if n == 'PIT':
            continue
        c, s = n
        nxt = []
        for dc in (-1, 1):
            c2 = c + dc
            if _body_clear(g, c2, s - 1):
                nxt.append((c2, s) if _stand(g, c2, s) else _fall(g, c2, s - 1))
        top = max(s - 1 - (max_up + 1), 3)
        apex = s - 1
        while apex - 1 >= top and _body_clear(g, c, apex - 1):
            apex -= 1
        for apex in range(apex, s - 1):
            for dc in range(-max_dx, max_dx + 1):
                c2 = c + dc
                if not (0 <= c2 <= 30):
                    continue
                step = 1 if dc > 0 else -1
                if dc and not all(_body_clear(g, x, apex) for x in range(c + step, c2 + step, step)):
                    continue
                r = _fall(g, c2, apex)
                if r is not None:
                    nxt.append(r)
        for m in nxt:
            if m is not None and m not in seen:
                if m != 'PIT' and m[1] < s - max_up:
                    continue
                seen.add(m)
                todo.append(m)
        lad = []
        for lc, t, bb in ladders:
            if lc - 2 <= c <= lc + 3 and t < s <= bb + 8 and _stand(g, lc + 1, t):
                lad.append((lc + 1, t))
            if s == t and lc <= c <= lc + 1:
                lad.append(_fall(g, lc + 1, bb + 3))
        for m in lad:
            if m is not None and m not in seen:
                seen.add(m)
                todo.append(m)
    return seen


def low_gap(g, ladders=()):
    skip = {(b, lc + 1) for lc, t, bb in ladders for b in range(t, bb + 2)}
    for c in range(32):
        for r in range(2, 20):
            if (r, c) in skip:
                continue
            if g[r][c] or not g[r + 1][c]:
                continue
            if g[r - 1][c] or (not g[r - 1][c] and g[r - 2][c]):
                return True
    return False


def dead_tops(g, dj, ladders=()):
    lad = {(b, c) for lc, t, bb in ladders for b in range(t, bb + 1) for c in range(lc, lc + 3)}
    return [(s, c) for s in range(1, 21) for c in range(32)
            if g[s][c] and not g[s - 1][c] and (s, c) not in lad
            and not any((cc, s) in dj for cc in (c - 1, c))]


def dead_room(lname, rname, kind):
    g = compose(lname, rname, kind)
    lad = room_ladders(lname, rname)
    dj = reach(g, (0, 20), max_up=6, ladders=lad) | reach(g, (30, 20), max_up=6, ladders=lad)
    return bool(dead_tops(g, dj, lad))


def validate(g, kind, ladders=()):
    if low_gap(g, ladders):
        return None
    a = reach(g, (0, 20), ladders=ladders)
    b = reach(g, (30, 20), ladders=ladders)
    if (30, 20) not in a or (0, 20) not in b:
        return None
    if 'D' in kind and 'PIT' not in a:
        return None
    if 'D' not in kind and 'PIT' in a:
        return None
    if 'U' in kind:
        if any(g[bb][c] for bb in range(1, 12) for c in PIT_COLS):
            return None
    dj = reach(g, (0, 20), max_up=6, ladders=ladders) | reach(g, (30, 20), max_up=6, ladders=ladders)
    levels = {n[1] for n in dj if n != 'PIT' and n[1] < 19}
    plats = {n for n in dj if n != 'PIT' and n[1] < 19}
    return 4 * len(levels) + len(plats) // 4


def rooms_avoid(group):
    if group != 2:
        return ()
    return pick_rooms(0, fix_dead=False) + pick_rooms(1, fix_dead=False)


def pick_rooms(group, avoid=(), fix_dead=True):
    halves = HALF_SET[GROUP_HALVES[group]]
    chosen = []
    used = {}
    for l, r, _, _ in avoid:
        used[l] = used.get(l, 0) + 1
        used[r] = used.get(r, 0) + 1
    rnd = random.Random(1234 + group)
    allc = {}
    for kind in KINDS:
        cands = []
        for l in halves:
            for r in halves:
                g = compose(l, r, kind)
                lad = room_ladders(l, r)
                sc = validate(g, kind, lad)
                if sc is None:
                    continue
                if lad and validate(g, kind) is None:
                    sc += LADDER_BONUS
                cands.append((l, r, sc))
        rnd.shuffle(cands)
        allc[kind] = cands
        for _ in range(KIND_QUOTA[kind]):
            best = max(cands, key=lambda t: t[2] - 9 * (used.get(t[0], 0) + used.get(t[1], 0))
                       - (20 if t[0] == t[1] else 0)
                       - (50 if {(t[0], t[1]), (t[1], t[0])} & {(x[0], x[1]) for x in list(chosen) + list(avoid)}
                          else 0))
            chosen.append((best[0], best[1], best[2], kind))
            used[best[0]] = used.get(best[0], 0) + 1
            used[best[1]] = used.get(best[1], 0) + 1
    for i, (l, r, _, kind) in enumerate(chosen):
        if not fix_dead or not dead_room(l, r, kind):
            continue
        used[l] -= 1
        used[r] -= 1
        pairs = {(x[0], x[1]) for x in list(chosen) + list(avoid)} | {(x[1], x[0]) for x in list(chosen) + list(avoid)}
        best = max((t for t in allc[kind] if (t[0], t[1]) not in pairs and not dead_room(t[0], t[1], kind)),
                   key=lambda t: t[2] - 9 * (used.get(t[0], 0) + used.get(t[1], 0)) - (20 if t[0] == t[1] else 0))
        chosen[i] = (best[0], best[1], best[2], kind)
        used[best[0]] = used.get(best[0], 0) + 1
        used[best[1]] = used.get(best[1], 0) + 1
    return chosen


ARENAS = {
'arena1': """
################################
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
......#####..........#####......
................................
................................
................................
................................
################################""",
'arena2': """
################################
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
.............######.............
................................
................................
................................
........##............##........
........##............##........
........##............##........
........##............##........
################################""",
'shrine': """
################################
................................
................................
................................
................................
................................
................................
................................
......####################......
................................
.........#............#.........
.........#............#.........
.........#............#.........
.........#............#.........
.........#............#.........
.........#............#.........
................................
................................
................................
................................
################################""",
'umbral': """
################################
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
........#####......#####........
................................
................................
................................
..####....................####..
..####....................####..
..####....................####..
################################""",
}
ARENA_ORDER = ['arena1', 'arena2', 'shrine', 'umbral']

TOWER_BANDS = 52
TOWER_PAGE = 7
TOWER_BASE = 3
TOWER_PIECES = [0x3C, 0x3E, 0x3F, 0x7C, 0x7E, 0x7F]
TOWER_TOP = 47
CLIMB = 5


def tower_strips(seed=2600):
    rnd = random.Random(seed)
    while True:
        alts = []
        for s in range(4):
            a = [4, 5][s & 1] if s < 2 else [7, 8][s & 1]
            lst = []
            while a <= TOWER_TOP:
                lst.append(a)
                a += rnd.choice((6, 7, 7, 8, 8, 9))
            alts.append(lst)
        ok = True
        for e in (0, 1):
            for o in (2, 3):
                m = sorted(set([0] + alts[e] + alts[o]))
                gaps = [b - a for a, b in zip(m, m[1:])]
                ok &= max(gaps) <= CLIMB and m[-1] >= TOWER_TOP - 3
                ok &= gaps.count(1) <= 1
        if ok:
            break
    out = []
    for lst in alts:
        col = [0] * TOWER_BANDS
        col[0] = 0xFF
        last = None
        for a in lst:
            p = rnd.choice([q for q in TOWER_PIECES if q != last])
            col[a] = last = p
        out.append(col)
    return out


def tower_bytes():
    st = tower_strips()
    d = [0] * (4 * TOWER_BANDS)
    for a in range(TOWER_BANDS):
        for s in range(4):
            d[4 * a + 3 - s] = st[s][a]
    return d


def tower_layouts():
    for r in range(256):
        a, b, c, d = [r >> i & 3 for i in (0, 2, 4, 6)]
        yield [a, a ^ (b | 2), c, c ^ (d | 2)]


def tower_grid(layout):
    st = tower_strips()
    g = []
    for a in range(TOWER_BANDS):
        row = []
        for k in range(4):
            v = st[layout[k]][a]
            bits = [v >> (7 - i) & 1 for i in range(8)]
            row += bits if k in (0, 2) else bits[::-1]
        g.append(row)
    return g


def check_tower():
    for lay in sorted(set(map(tuple, tower_layouts()))):
        g = tower_grid(lay)
        plats = []
        for a, row in enumerate(g):
            c = 0
            while c < 32:
                if row[c]:
                    d = c
                    while d < 32 and row[d]:
                        d += 1
                    plats.append((a, c, d))
                    c = d
                else:
                    c += 1
            assert not (row[15] or row[16]) or a == 0, (lay, a)
        seen = {plats[0]}
        todo = [plats[0]]
        while todo:
            a, c, d = todo.pop()
            for q in plats:
                qa, qc, qd = q
                gap = max(qc - d, c - qd, 0)
                if q not in seen and 0 < qa - a <= CLIMB and gap <= 8:
                    seen.add(q)
                    todo.append(q)
        assert max(q[0] for q in seen) >= TOWER_TOP - 3, (lay, 'top')
        low = [q for q in plats if q not in seen]
        assert not low, (lay, low)


def parse_room(txt, name):
    rows = txt.strip('\n').split('\n')
    assert len(rows) == 21, (name, len(rows))
    cells = []
    for b, r in enumerate(rows):
        assert len(r) == 32, (name, b, len(r))
        row = [1 if ch == '#' else 0 for ch in r]
        if row[15] != row[16]:
            row[15] = row[16] = 1
        cells.append(row)
    return cells


def band_regs(row):
    pf1l = pf2l = pf2r = pf1r = 0
    for c in range(32):
        if not row[c]:
            continue
        if c < 8:
            pf1l |= 0x80 >> c
        elif c < 16:
            pf2l |= 1 << (c - 8)
        elif c < 24:
            pf2r |= 1 << (23 - c)
        else:
            pf1r |= 1 << (c - 24)
    return [pf1l, pf2l, pf2r, pf1r]


def room_stream(cells):
    s = [0] * 84
    for b in range(21):
        regs = band_regs(cells[b])
        for k in range(4):
            s[83 - 4 * b - k] = regs[k]
    return s


PALETTES = [
    (0xCC, 0xC4, 0x52),
    (0x2C, 0x24, 0x82),
    (0x9C, 0x94, 0x32),
    (0x6C, 0x64, 0x02),
    (0x0E, 0x84, 0x42),
    (0x3C, 0x34, 0x0E),
    (0xFC, 0xF4, 0x42),
    (0x8C, 0x84, 0x54),
]


class Page:
    def __init__(self, addr, limit=256):
        self.addr = addr
        self.data = [None] * 256
        self.limit = limit

    def free(self, a, n):
        if a < 0 or a + n > self.limit:
            return False
        return all(self.data[i] is None for i in range(a, a + n))

    def fits(self, a, vals):
        if a < 0 or a + len(vals) > self.limit:
            return False
        return all(self.data[a + i] in (None, v) for i, v in enumerate(vals))

    def put(self, a, vals):
        for i, v in enumerate(vals):
            assert self.data[a + i] is None or self.data[a + i] == v, (hex(self.addr), a + i)
            self.data[a + i] = v

    def clone(self):
        p = Page(self.addr, self.limit)
        p.data = list(self.data)
        return p


def win_hi(pg, hi):
    if pg.addr & 0xFF00 == 0xFF00:
        return min(hi, 0xF4 - 80)
    return hi


def place_windowed(pages, vals, starts_extra=0, lo=64, hi=176, share=True, pad=0):
    vals = [0] * pad + list(vals)
    lo -= pad
    n = len(vals)
    best = None
    for pg in pages:
        for a in range(lo, win_hi(pg, hi) - starts_extra - pad + 1):
            if not (pg.fits(a, vals) if share else pg.free(a, n)):
                continue
            reuse = sum(1 for i in range(n) if pg.data[a + i] is not None)
            l = 0
            while a - l - 1 >= lo and pg.data[a - l - 1] is None:
                l += 1
            r = 0
            while a + n + r < hi + 16 and pg.data[a + n + r] is None:
                r += 1
            key = (-reuse, min(l, r), l + r)
            if best is None or key < best[0]:
                best = (key, pg, a)
    if best is None:
        raise RuntimeError('no room for a windowed table (%d bytes)' % n)
    _, pg, a = best
    pg.put(a, vals)
    return pg.addr + a + pad


def place_common_raw(pagesets, vals):
    n = len(vals)
    for pi in range(1, len(pagesets[0])):
        for a in list(range(0, 64 - n + 1)) + list(range(192, 256 - n + 1)):
            if all(ps[pi].fits(a, vals) for ps in pagesets):
                for ps in pagesets:
                    ps[pi].put(a, vals)
                return pagesets[0][pi].addr + a
    raise RuntimeError('no shared room for a table (%d bytes)' % n)


SKY_GRAD = [
    [0xC8, 0xC8, 0xC8, 0xD8, 0xD8, 0xCA, 0xCA, 0xCA, 0xDA, 0xDA],
    [0x58, 0x58, 0x4A, 0x4A, 0x3A, 0x3A, 0x2A, 0x2A, 0x2C, 0x2C],
    [0x98, 0x98, 0x9A, 0x9A, 0x9A, 0x9C, 0x9C, 0x9E, 0x0A, 0x0A],
    [0x68, 0x68, 0x6A, 0x6A, 0x6C, 0x6C, 0x7C, 0x9E, 0x9A, 0x98],
    [0x98, 0x9A, 0x9A, 0x9A, 0x9C, 0x9C, 0x9C, 0x9E, 0x9E, 0x9E],
    [0x48, 0x48, 0x38, 0x3A, 0x3A, 0x3A, 0x3C, 0x3C, 0x2C, 0x2C],
    [0xFA, 0xFA, 0xFC, 0xFC, 0x2E, 0x2E, 0x2E, 0x2C, 0x2C, 0x2C],
    [0x0E] * 10,
]


GROUND_COL = [0xE2, 0x22, 0x92, 0x62, 0x82, 0x32, 0xF2, 0x82]
VS_SKIES = [0, 6, 2, 4]
ASM_COLORS = [0x04, 0x06, 0x0E, 0x18, 0x22, 0x42, 0x44, 0x52, 0x5A, 0x62, 0x64, 0xA2, 0xAE, 0xB2, 0xD2,
              0xAA, 0x66, 0xF6, 0x86, 0x36, 0xC6, 0x9E, 0x1E, 0x24, 0x1C, 0x2C, 0x2A, 0x28]


def _rgb(pal, c):
    v = pal[(c >> 1) & 0x7F]
    return (v >> 16) & 255, (v >> 8) & 255, v & 255


def _dist(a, b):
    m = (a[0] + b[0]) / 2
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return (2 + m / 256) * dr * dr + 4 * dg * dg + (2 + (255 - m) / 256) * db * db


def _hue(rgb):
    return colorsys.rgb_to_hsv(*[x / 255 for x in rgb])


SECAM_HUE = {k: _hue(_rgb(vcsim.SECAM, 2 * k))[0] * 360 for k in range(1, 7)}
PAL_HUES = range(2, 14)


def _angle(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def secam_level(c, avoid=(), bit1=False):
    lum = (c >> 1) & 7
    if lum == 0:
        return 0
    h, s, v = _hue(_rgb(vcsim.NTSC, c))
    if s < 0.15:
        want = 7 if lum >= 5 else 1
        if (not bit1 or want & 1 == lum & 1) and want not in avoid:
            return want
    cands = [k for k in range(1, 8) if not bit1 or k & 1 == lum & 1]
    cands = [k for k in cands if k not in avoid] or cands

    def cost(k):
        if k == 7:
            return 100 * s + 12 * (7 - lum)
        return _angle(h * 360, SECAM_HUE[k]) + 12 * abs(k - lum)
    return min(cands, key=cost)


def tv_color(c, avoid=(), bit1=False):
    if TV in ('NTSC', 'PALN'):
        return c
    if TV == 'SECAM':
        return (c & 0xF1) | (secam_level(c, avoid, bit1 or c in SCARF_COLORS) << 1)
    lum = c & 0x0F
    src = _rgb(vcsim.NTSC, c)
    h, s, v = _hue(src)
    if s < 0.12:
        return lum

    def cost(p):
        rgb = _rgb(vcsim.PAL, (p << 4) | lum)
        return _angle(h * 360, _hue(rgb)[0] * 360) + _dist(src, rgb) / 4000
    return min(PAL_HUES, key=cost) << 4 | lum


def zone_colors():
    sky = [[tv_color(c) for c in g] for g in SKY_GRAD]
    pf, en, ground = [], [], []
    for z, p in enumerate(PALETTES):
        seen = sky[z] if z < 7 else [c for s in VS_SKIES for c in sky[s]]
        lv = {(c >> 1) & 7 for c in seen}
        t = tv_color(p[1], lv)
        e = tv_color(p[2], lv | {(t >> 1) & 7})
        pf.append(t)
        en.append(e)
        ground.append(tv_color(GROUND_COL[z], lv))
    return sky, ground, pf, en


RAIN_P = 16
RAIN_MOTIFS = [[0, 1, 9], [0, 1], [0]]


def place_rain(vsets, score=(0, 1, 3)):
    L = 80 + RAIN_P - 1
    best = None
    for mi, motif in enumerate(RAIN_MOTIFS):
        for pi in range(len(vsets[0])):
            lim = min(ps[pi].limit for ps in vsets)
            for a in range(0, lim - L + 1):
                on1 = [0] * RAIN_P
                off1 = [0] * RAIN_P
                for si in score:
                    d = vsets[si][pi].data
                    for i in range(L):
                        v = d[a + i]
                        if v is None:
                            continue
                        if v & 2:
                            on1[i % RAIN_P] += 1
                        else:
                            off1[i % RAIN_P] += 1
                tot = sum(on1)
                for r in range(RAIN_P):
                    cls = {(r + m) % RAIN_P for m in motif}
                    err = tot - sum(on1[c] for c in cls) + sum(off1[c] for c in cls)
                    key = (err > 8, mi, err)
                    if best is None or key < best[0]:
                        best = (key, pi, a, cls)
    (_, mi, err), pi, a, cls = best
    for ps in vsets:
        d = ps[pi].data
        for i in range(L):
            if d[a + i] is None:
                d[a + i] = 2 if i % RAIN_P in cls else 0
    print('particles: $%04X motif %s errors %d' % (vsets[0][pi].addr + a, RAIN_MOTIFS[mi], err))
    return vsets[0][pi].addr + a


def sky_block():
    d = [0] * 80
    for p, g in enumerate(SKY_GRAD):
        assert len(g) == 10 and all(c & 0x0F >= 8 for c in g), p
    for p, g in enumerate(zone_colors()[0]):
        for t, c in enumerate(g):
            d[p + 8 * (9 - t)] = c
    return d


def place_common(pagesets, vals, lo=64, hi=176, pad=0):
    vals = [0] * pad + list(vals)
    lo -= pad
    n = len(vals)
    best = None
    for pi in range(len(pagesets[0])):
        for a in range(lo, win_hi(pagesets[0][pi], hi) - pad + 1):
            if not all(ps[pi].fits(a, vals) for ps in pagesets):
                continue
            key = (0, 0, 0)
            for ps in pagesets:
                pg = ps[pi]
                reuse = sum(1 for i in range(n) if pg.data[a + i] is not None)
                l = 0
                while a - l - 1 >= lo and pg.data[a - l - 1] is None:
                    l += 1
                r = 0
                while a + n + r < hi + 16 and pg.data[a + n + r] is None:
                    r += 1
                key = (key[0] - reuse, key[1] + min(l, r), key[2] + l + r)
            if best is None or key < best[0]:
                best = (key, pi, a)
    if best is None:
        raise RuntimeError('no shared room for a windowed table (%d bytes)' % n)
    _, pi, a = best
    for ps in pagesets:
        ps[pi].put(a, vals)
    return pagesets[0][pi].addr + a + pad


ROOM_SLOTS = [(3, 172), (4, 172), (5, 172), (6, 172), (7, 3), (3, 3)]
ARENA_BLOCKS = [(3, 172), (3, 3)]
CODE = 0x200
CODE_GAPS = [(4, 0, 61), (5, 0, 61), (6, 0, 61)]
VBANKS = [(0, 0, 0), (1, 1, 6), (2, None, 18), (5, 2, 12)]
GROUP_HALVES = [0, 1, 2]
ZONE_GROUP = [0, 0, 2, 1, 1, 1]


SONG_F = {'E3': 31, 'F3': 29, 'G3': 26, 'A3': 23, 'C4': 19, 'D4': 17, 'E4': 15,
          'F4': 14, 'A4': 11, 'C5': 9, 'D5': 8, 'E5': 7}
SONG_PHRASES = [
    'E4:4 A4:4 C5:6 -:2 A4:4 E4:4 D4:6 -:2',
    'C4:4 D4:4 E4:4 A4:4 F4:6 E4:2 -:8',
    'A4:4 C5:4 D5:4 E5:8 D5:2 C5:2 A4:8',
    'E4:6 D4:2 C4:4 A3:8 -:12',
]
SONG_ORDER = [0, 1, 0, 3, 2, 1, 0, 3]
SONG_ENV = [3, 3, 2, 2, 2, 1]


def song_tables():
    data = []
    for ph in SONG_PHRASES:
        steps = []
        for tok in ph.split():
            nt, ln = tok.split(':')
            ln = int(ln)
            for k in range(ln):
                if nt == '-':
                    steps.append(0)
                else:
                    v = SONG_ENV[k] if k < len(SONG_ENV) else 1
                    if k == ln - 1 and ln >= 4:
                        v = 0
                    steps.append((v << 5) | SONG_F[nt])
        assert len(steps) == 32, (ph, len(steps))
        data += steps
    m = ['SongData']
    for j in range(0, len(data), 16):
        m.append('    .byte ' + ','.join('$%02X' % v for v in data[j:j + 16]))
    m.append('SongOrder')
    m.append('    .byte ' + ','.join('$%02X' % (32 * i) for i in SONG_ORDER))
    return '\n'.join(m) + '\n'

AURA = """
..XXXX..
.X....X.
X......X
X......X
X......X
X......X
X......X
X......X
X......X
X......X
X......X
X......X
X......X
X......X
.X....X.
..XXXX.."""
PACK_ORDER = [28, 38, 8, 32, 12, 34, 10, 18, 39, 6, 4, 2, 9, 23, 25, 20, 19, 33, 5, 35, 36, 21, 14, 26,
              22, 15, 16, 27, 31, 24, 11, 7, 13, 0, 3, 1, 29, 17, 30, 37]
GUARD_PACK = [2, 5, 9, 6, 1, 10, 7, 8, 4, 11, 3, 0]
PAL_PACK = ([28, 38, 8, 32, 12, 34, 10, 18, 39, 6, 4, 2, 23, 25, 20, 19, 33, 5, 35, 36, 21, 14, 26, 22,
             15, 16, 27, 31, 24, 11, 7, 13, 0, 3, 9, 1, 29, 17, 30, 37], GUARD_PACK)
TV_PACK = {'PAL': PAL_PACK, 'PAL60': PAL_PACK}


def pack_orders():
    return TV_PACK.get(TV, (PACK_ORDER, GUARD_PACK))


def main():
    global TV, OUT
    base = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0xF800
    TV = sys.argv[2].upper() if len(sys.argv) > 2 else 'NTSC'
    if TV not in vcsim.TV_NAMES:
        sys.exit('unknown TV standard: %s (use %s)' % (TV, ', '.join(vcsim.TV_NAMES)))
    if TV != 'NTSC':
        OUT = os.path.join(ROOT, 'build', 'gen-' + TV.lower())
    os.makedirs(OUT, exist_ok=True)
    _, zground, zpf, zen = zone_colors()
    npages = 8
    tpl = [Page(base + 256 * i) for i in range(npages)]
    tpl[-1].limit = 0xE0
    RES = 0x100
    for pi, p in sorted(set(ROOM_SLOTS + ARENA_BLOCKS)):
        tpl[pi].put(p, [RES] * 84)
    towpg = tpl[TOWER_PAGE]
    towfree = [i for i in range(towpg.limit) if towpg.data[i] is None]
    for i in towfree:
        towpg.data[i] = RES
    equ = []

    tpl[0].put(0, [0] * 64 + [0xFF] * 16 + [0] * 80 + [0xFF] * 2 + [0] * 82)
    equ.append(('MaskBase', tpl[0].addr + 64))
    equ.append(('Run2Base', tpl[0].addr + 160))
    equ.append(('RunOff', tpl[0].addr + 80))
    for nm in HERO_ORDER:
        assert parse_sprite(HERO[nm])[HERO_ROWS:] == [0] * (16 - HERO_ROWS), nm
    HPAD = 16 - HERO_ROWS
    EPAD = 16 - ENEMY_ROWS
    slab_addr = []
    c0, hmt, offs = scarf_tables()
    tabs = []
    for i, t in enumerate(c0):
        tabs.append((('c0', i), t[:HERO_ROWS], dict(pad=HPAD)))
    for key in sorted(hmt):
        tabs.append((('hm', key), [hm_byte(v) for v in hmt[key][SCARF_LO:WIN_TOP + SCARF_PH]],
                     dict(starts_extra=SCARF_PH - 1, lo=64 + SCARF_LO, hi=176 + SCARF_LO)))
    tabs.append((('chakra', 0), chakra_table(), dict(starts_extra=3 + CHAKRA_PH - 1)))
    for nm in HERO_ORDER:
        if nm not in ZONE_ONLY:
            tabs.append((('hero', nm), parse_sprite(HERO[nm])[:HERO_ROWS], dict(pad=HPAD)))
    for i, fr in enumerate(crumble_frames(parse_sprite(HERO['idle0'])[::-1], 9)):
        tabs.append((('crumble', i), fr, dict(pad=HPAD)) if i != 1 else (('aura', 0), parse_sprite(AURA), dict()))
    for i, t in enumerate(SLASH):
        tabs.append((('slash', i), parse_sprite(t), dict()))
    tabs.append((('spike', 0), parse_sprite(SPIKE) + [0] * SPIKE_K, dict(starts_extra=SPIKE_K)))
    pack_order, guard_pack = pack_orders()
    assert sorted(pack_order) == list(range(len(tabs))), 'PACK_ORDER: %d tables' % len(tabs)
    where = {}
    for i in pack_order:
        nm, vals, kw = tabs[i]
        where[nm] = place_windowed(tpl, vals, **kw)
    c0_addr = [where['c0', i] for i in range(len(c0))]
    hm_addr = {key: where['hm', key] - SCARF_LO for key in hmt}
    equ.append(('ChakraC0', where['chakra', 0] + 3))
    equ.append(('CHAKRA_PH', CHAKRA_PH))
    equ += [('Slash%d' % i, where['slash', i]) for i in range(3)]
    equ += [('Spike', where['spike', 0]), ('SPIKE_K', SPIKE_K)]
    hero_addr = [where['hero', nm] for nm in HERO_ORDER if nm not in ZONE_ONLY]
    crumble_addr = [where['crumble', i] for i in (0, 2, 2)]
    equ.append(('AuraGfx', where['aura', 0]))
    banks = []
    rooms_meta = []
    en_addr = []
    guard_addr = []
    picked = {}
    for grp in (0, 1, 2):
        picked[grp] = pick_rooms(grp, avoid=rooms_avoid(grp))
    nzone = len(picked[0])
    ztpl = [p.clone() for p in tpl]
    for i in towfree:
        ztpl[TOWER_PAGE].data[i] = None
    for pi, p in ROOM_SLOTS[nzone:]:
        for i in range(84):
            ztpl[pi].data[p + i] = None
    for nm in ZONE_ONLY:
        a = place_windowed(ztpl, parse_sprite(HERO[nm])[:HERO_ROWS], pad=HPAD)
        hero_addr.insert(HERO_ORDER.index(nm), a)
    roomk = []
    for kb, (phys, grp, first) in enumerate(VBANKS):
        pages = [p.clone() for p in (tpl if grp is None else ztpl)]
        for pi, p in sorted(set(ROOM_SLOTS + ARENA_BLOCKS)):
            for i in range(84):
                if pages[pi].data[p + i] == RES:
                    pages[pi].data[p + i] = None
        if grp is not None:
            grids = [(compose(l, r, k), '%s+%s/%s' % (l, r, k), k, sc) for l, r, sc, k in picked[grp]]
        else:
            grids = [(parse_room(ARENAS[nm], nm), nm, 'A', 0) for nm in ARENA_ORDER]
            pages[TOWER_PAGE].data = [None] * 256
            pages[TOWER_PAGE].put(0, [0] * TOWER_BASE + tower_bytes())
            equ.append(('TowerBase', pages[TOWER_PAGE].addr + TOWER_BASE))
            equ.append(('TOWER_MAX', TOWER_BANDS - 21))
        for i, (g, nm, k, sc) in enumerate(grids):
            rooms_meta.append((first + i, nm, k, sc))
            if grp is not None:
                pi, p = ROOM_SLOTS[i]
                pages[pi].put(p, room_stream(g))
                continue
            st = room_stream(g)
            pi, p = ARENA_BLOCKS[i >> 1]
            lane = [3, 2, 2, 3] if i & 1 == 0 else [0, 1, 1, 0]
            for b in range(21):
                w = st[80 - 4 * b:84 - 4 * b]
                assert w[0] == w[3] and w[1] == w[2], (nm, b, 'arena is not symmetric')
                for kk in (0, 1):
                    pages[pi].data[p + 80 - 4 * b + lane[kk]] = w[3 - kk]
            for kk in range(4):
                roomk.append(p + lane[kk] - (3 - kk))
        if grp is not None:
            order = ENEMY_SETS[grp]
            for nm in order:
                assert parse_sprite(ENEMY[nm])[14:] == [0, 0], nm
            for nm in SLAB_ORDER:
                assert SLAB[nm][::-1][14:] == [0, 0], nm
            en_addr += [place_windowed(pages, parse_sprite(ENEMY[nm])[:ENEMY_ROWS], pad=EPAD) for nm in order]
            slab_addr += [place_windowed(pages, SLAB[nm][::-1][:ENEMY_ROWS], pad=EPAD) for nm in SLAB_ORDER]
        else:
            guard_addr = [0] * len(GUARD_ORDER)
            for i in guard_pack:
                guard_addr[i] = place_windowed(pages, parse_sprite(GUARD[GUARD_ORDER[i]]))
        banks.append((pages, grids))

    rooms_meta.sort()
    equ.append(('ARENA_PAGE', tpl[ARENA_BLOCKS[0][0]].addr >> 8))
    assert len({pi for pi, _ in ARENA_BLOCKS}) == 1 and all(0 <= v < 256 - 83 + 3 for v in roomk), roomk
    open(os.path.join(OUT, 'arenatab.inc'), 'w').write(
        'RoomK\n    .byte ' +
        ','.join('$%02X' % v for v in roomk) + '\n')

    vsets = [p for p, _ in banks]
    equ.append(('ColMask', place_common_raw(vsets, [0x80 >> i for i in range(8)] +
                                            [0x01 << i for i in range(8)] +
                                            [0x80 >> i for i in range(8)] +
                                            [0x01 << i for i in range(8)])))
    equ.append(('RoomLo', place_common_raw(vsets, [(tpl[pi].addr + p) & 0xFF for pi, p in ROOM_SLOTS])))
    equ.append(('GroundCol', place_common_raw(vsets, zground)))
    equ.append(('RoomHi', place_common_raw(vsets, [(tpl[pi].addr + p) >> 8 for pi, p in ROOM_SLOTS])))
    for n, (pi, a, ln) in enumerate(CODE_GAPS):
        for ps in vsets:
            assert ps[pi].free(a, ln), 'gap %d is taken' % n
            ps[pi].put(a, [CODE + n] * ln)
    equ.append(('RainTab', place_rain(vsets)))

    for kb, (pages, grids) in enumerate(banks):
        lines = []
        for pg in pages:
            vals = [0 if (v is None or v == RES) else v for v in pg.data[:pg.limit]]
            i = 0
            while i < len(vals):
                if vals[i] >= CODE:
                    n = vals[i] - CODE
                    end = pg.addr + CODE_GAPS[n][1] + CODE_GAPS[n][2]
                    lines += ['GAP     SET %d' % n, '        include "bank_gap.asm"',
                              '        IF * > $%04X' % end,
                              '        ECHO "ERROR: gap %d overflowed:", *' % n, '        ERR', '        ENDIF',
                              '        ds $%04X - *, 0' % end]
                    i += CODE_GAPS[n][2]
                    continue
                j = i
                while j < min(len(vals), i + 16) and vals[j] < CODE:
                    j += 1
                lines.append('    .byte ' + ','.join('$%02X' % v for v in vals[i:j]))
                i = j
        open(os.path.join(OUT, 'kdata%d.inc' % kb), 'w').write('\n'.join(lines) + '\n')

    sh = []
    for nm, v in equ:
        sh.append('%s = $%04X' % (nm, v))
    open(os.path.join(OUT, 'kshared.inc'), 'w').write('\n'.join(sh) + '\n')

    r = ['        IF [[* & $FF] < 6] || [[* & $FF] > 176]',
         '        ALIGN 256',
         '        ds 6',
         '        ENDIF',
         'Grad']
    d = sky_block()
    for i in range(0, 80, 16):
        r.append('    .byte ' + ','.join('$%02X' % v for v in d[i:i + 16]))
    open(os.path.join(OUT, 'roomtab.inc'), 'w').write('\n'.join(r) + '\n')

    m = []
    for i, nm in enumerate(HERO_ORDER):
        m.append('FR_%s = %d' % (nm.upper(), i))
    m.append('FR_CRUMBLE = %d' % len(HERO_ORDER))
    for i, nm in enumerate(GUARD_ORDER):
        m.append('GD_%s = %d' % (nm.upper(), i))
    for i, nm in enumerate(ARENA_ORDER):
        m.append('L_%s = %d' % (nm.upper(), 18 + i))

    def tbl(label, vals):
        m.append(label)
        for i in range(0, len(vals), 16):
            m.append('    .byte ' + ','.join('$%02X' % (v & 0xFF) for v in vals[i:i + 16]))
    assert HERO_BOB == {'run4': -2}
    tbl('HeroFrameLo', [a & 0xFF for a in hero_addr])
    tbl('CrumbleLo', [a & 0xFF for a in crumble_addr])
    tbl('HeroFrameHi', [a >> 8 for a in hero_addr])
    tbl('CrumbleHi', [a >> 8 for a in crumble_addr])
    tbl('EnemyFrameLo', [a & 0xFF for a in en_addr])
    tbl('EnemyFrameHi', [a >> 8 for a in en_addr])
    p2 = [hero_addr[HERO_ORDER.index(nm)] for nm in ('idle0', 'run2', 'jump', 'slash')]
    assert len(guard_addr) == 12
    tbl('GuardFrameLo', [a & 0xFF for a in guard_addr + p2])
    tbl('GuardFrameHi', [a >> 8 for a in guard_addr + p2])
    tbl('SlabLo', [a & 0xFF for a in slab_addr])
    tbl('SlabHi', [a >> 8 for a in slab_addr])
    tbl('ScarfC0Lo', [a & 0xFF for a in c0_addr])
    tbl('ScarfC0Hi', [a >> 8 for a in c0_addr])
    hk = [(ci, s) for ci in range(len(SCARF_CLASSES)) for s in (0, 1)]
    tbl('ScarfHMLo', [hm_addr[k] & 0xFF for k in hk])
    tbl('ScarfHMHi', [hm_addr[k] >> 8 for k in hk])
    wid = [max(sum(2 * w[(i + j) % SCARF_PH] for j in range(up + down + 1)) for i in range(SCARF_PH))
           for up, down, w in SCARF_CLASSES]
    tbl('ScarfMinX', [3 + w for w in wid])
    tbl('ScarfMaxX', [148 - w for w in wid])
    tbl('ScarfOffset', [offs[(k[0], k[1], ph)] for k in hk for ph in range(SCARF_PH)])
    tbl('PalPF', zpf)
    tbl('PalEN', zen)
    klist, kstart, kcount = [], [], []
    for grp in (0, 1, 2):
        first = [f for _, g, f in VBANKS if g == grp][0]
        for kind in KINDS:
            ids = [gid for gid, nm, k, sc in rooms_meta if first <= gid < first + 6 and k == kind]
            assert ids, (grp, kind)
            kstart.append(len(klist))
            kcount.append(len(ids))
            klist += ids
    open(os.path.join(OUT, 'dispmisc.inc'), 'w').write('\n'.join(m) + '\n')
    m = []
    tbl('RunPose', [HERO_ORDER.index('run0') + p for p in RUN_POSE])
    open(os.path.join(OUT, 'animtab.inc'), 'w').write('\n'.join(m) + '\n')
    m = []
    tbl('ZoneGroup4', [4 * g for g in ZONE_GROUP])
    tbl('KindStart', kstart)
    tbl('KindCount', kcount)
    tbl('KindList', klist)

    perm = list(range(256))
    random.Random(2600).shuffle(perm)
    m.append('HashT')
    for i in range(0, 64, 16):
        m.append('    .byte ' + ','.join('$%02X' % v for v in perm[i:i + 16]))
    lads = []
    for gid, nm, k, sc in rooms_meta:
        if '+' in nm:
            l, r = nm.split('/')[0].split('+')
            lads += [(gid, 16 + 4 * lc, 8 * t - 1, min(159, 8 * bb + 30)) for lc, t, bb in room_ladders(l, r)]
    assert len(set(q[3] for q in lads)) == 1, lads
    for lbl, c in (('LadR', 0), ('LadX', 1), ('LadT', 2)):
        m.append(lbl)
        m.append('    .byte ' + ','.join('$%02X' % q[c] for q in lads))
    m.append('LAD_B = $%02X' % lads[0][3])
    m.append('NLAD = %d' % len(lads))
    open(os.path.join(OUT, 'maptab.inc'), 'w').write('\n'.join(m) + '\n')
    open(os.path.join(OUT, 'song.inc'), 'w').write(song_tables())
    tv = ['TV_ID = %d' % vcsim.TV_NAMES.index(TV),
          'TV_50HZ = %d' % (vcsim.TV_LINES[TV] == 312),
          'TITLE_INK = $%02X' % (0xFF if TV == 'SECAM' else tv_color(0xFF))]
    tv += ['TVC_%02X = $%02X' % (c, tv_color(c)) for c in sorted(set(ASM_COLORS))]
    open(os.path.join(OUT, 'tv.inc'), 'w').write('\n'.join(tv) + '\n')

    for kb, (pages, grids) in enumerate(banks):
        used = sum(1 for pg in pages for v in pg.data[:pg.limit] if v is not None)
        total = sum(pg.limit for pg in pages)
        print('video bank %d: %d rooms, data %d/%d bytes' % (kb, len(grids), used, total))
    for gid, nm, k, sc in rooms_meta:
        print('  room %2d %-28s kind %-2s platforms %d' % (gid, nm, k, sc))
    check_tower()
    print('versus tower: %d bands, %d draws checked' % (TOWER_BANDS, len(set(map(tuple, tower_layouts())))))
    preview(banks)


def preview(banks):
    try:
        from PIL import Image
    except ImportError:
        return
    pv = os.path.join(OUT, 'preview')
    os.makedirs(pv, exist_ok=True)
    allg = [g for _, grids in banks for g, _, _, _ in grids]
    W, H = 32 * 4, 21 * 4
    im = Image.new('RGB', ((W + 4) * 9, (H + 4) * 3), (30, 30, 30))
    for i, g in enumerate(allg):
        x0 = (i % 9) * (W + 4); y0 = (i // 9) * (H + 4)
        for b in range(21):
            for c in range(32):
                col = (60, 120, 60) if g[b][c] else (170, 220, 170)
                for dy in range(4):
                    for dx in range(4):
                        im.putpixel((x0 + c * 4 + dx, y0 + b * 4 + dy), col)
    im.save(os.path.join(pv, 'rooms.png'))


if __name__ == '__main__':
    main()
