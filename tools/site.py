import argparse
import datetime
import html
import json
import os
import re
import shutil
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import gen_assets as ga
import vcsim
import site_art as art

SRC = os.path.join(ROOT, 'site')
REPO = 'https://github.com/MatheusMFranco/aladu-zero'
API = 'https://api.github.com/repos/MatheusMFranco/aladu-zero'
EMAIL = 'contact@aladu.quest'
HANDLE = 'aladuquest'
AUTHOR = 'Matheus de Franco'
YEAR = 2026
DEFAULT_URL = 'https://matheusmfranco.github.io/aladu-zero/'
PHASER = ('https://cdn.jsdelivr.net/npm/phaser@4.3.0/dist/phaser.min.js',
          'sha256-awJY2+PKrieBNOQ7CNaYIKlyOrGugsSsNl2bg5rTExw=')
THREE = 'https://cdn.jsdelivr.net/npm/three@0.185.1/build/'
THREE_FILES = {'three.module.min.js': 'sha256-hrzuJItk9EvPwjwzGudGGQYZV9WcqwQBcdy2+1kAvrY=',
               'three.core.min.js': 'sha256-BbJgkzjHbNZdr3TzrFFbyaUEXhs7M+3AfYyb1VJQ+pA='}
SOCIAL = [
    ('Instagram', 'https://www.instagram.com/aladuquest/'),
    ('X', 'https://x.com/aladuquest'),
    ('YouTube', 'https://www.youtube.com/@aladuquest'),
    ('TikTok', 'https://www.tiktok.com/@aladuquest'),
]

LANGS = [
    ('en', '', 'en', ['en', 'x-default'], 'en_US'),
    ('ar', 'ar', 'ar', ['ar'], 'ar_AR'),
    ('bg', 'bg', 'bg', ['bg'], 'bg_BG'),
    ('zh-cn', 'zh-cn', 'zh-CN', ['zh-CN'], 'zh_CN'),
    ('zh-tw', 'zh-tw', 'zh-TW', ['zh-TW'], 'zh_TW'),
    ('cs', 'cs', 'cs', ['cs'], 'cs_CZ'),
    ('da', 'da', 'da', ['da'], 'da_DK'),
    ('nl', 'nl', 'nl', ['nl'], 'nl_NL'),
    ('fi', 'fi', 'fi', ['fi'], 'fi_FI'),
    ('fr', 'fr', 'fr', ['fr'], 'fr_FR'),
    ('de', 'de', 'de', ['de'], 'de_DE'),
    ('el', 'el', 'el', ['el'], 'el_GR'),
    ('hu', 'hu', 'hu', ['hu'], 'hu_HU'),
    ('id', 'id', 'id', ['id'], 'id_ID'),
    ('it', 'it', 'it', ['it'], 'it_IT'),
    ('ja', 'ja', 'ja', ['ja'], 'ja_JP'),
    ('ko', 'ko', 'ko', ['ko'], 'ko_KR'),
    ('ms', 'ms', 'ms', ['ms'], 'ms_MY'),
    ('no', 'no', 'nb', ['no'], 'nb_NO'),
    ('pl', 'pl', 'pl', ['pl'], 'pl_PL'),
    ('pt', 'pt', 'pt-PT', ['pt-PT'], 'pt_PT'),
    ('pt-br', 'pt-br', 'pt-BR', ['pt-BR', 'pt'], 'pt_BR'),
    ('ro', 'ro', 'ro', ['ro'], 'ro_RO'),
    ('ru', 'ru', 'ru', ['ru'], 'ru_RU'),
    ('es', 'es', 'es-ES', ['es-ES'], 'es_ES'),
    ('es-419', 'es-419', 'es-419', ['es'], 'es_LA'),
    ('sv', 'sv', 'sv', ['sv'], 'sv_SE'),
    ('th', 'th', 'th', ['th'], 'th_TH'),
    ('tr', 'tr', 'tr', ['tr'], 'tr_TR'),
    ('uk', 'uk', 'uk', ['uk'], 'uk_UA'),
    ('vi', 'vi', 'vi', ['vi'], 'vi_VN'),
]
RTL = {'ar'}

PAGES = {
    'home': ('', 'sword', 6),
    'about': ('about/', 'angel', 0),
    'ghosts': ('ghosts/', 'phantom', 2),
    'download': ('download/', 'raiju', 5),
    'changelog': ('changelog/', 'hantu', 4),
    'faq': ('faq/', 'banshee', 3),
    'troubleshooting': ('troubleshooting/', 'oni', 1),
    'bug': ('report-bug/', 'yokai', 2),
    'contact': ('contact/', 'demon', 6),
}
GATES = ['home', 'about', 'ghosts', 'download', 'changelog', 'faq', 'troubleshooting', 'bug', 'contact',
         'community', 'wiki']
EXTERNAL = {'community': (REPO + '/discussions', 'wraith'), 'wiki': (REPO + '/wiki', 'poltergeist')}
FORMS = ['sword', 'angel', 'wraith', 'phantom', 'poltergeist', 'banshee', 'oni', 'demon', 'yokai', 'hantu', 'raiju']
FORM_COLOR = ['red', 'white', 'cyan', 'purple', 'brown', 'pink', 'blue', 'orange', 'green', 'ice', 'yellow']
GUARDIANS = FORMS[1:]
BUG_ICON = ['..#....#..', '...#..#...', '...####...', '#.######.#', '.###..###.', '..######..', '####..####',
            '..######..', '.###..###.', '#.######.#', '...####...']
SOCIAL_ICON = {
    'Instagram': ['..############..', '.##############.', '###..........###', '##.........##.##', '##....####.##.##',
                  '##...######...##', '##..###..###..##', '##..##....##..##', '##..##....##..##', '##..###..###..##',
                  '##...######...##', '##....####....##', '##............##', '###..........###', '.##############.',
                  '..############..'],
    'X': ['#####.......###', '######.....###.', '.##.###...###..', '.###.##..###...', '..##.######....',
          '..###.####.....', '...##.###......', '...###.###.....', '....###.##.....', '...####.###....',
          '..###.##.##....', '.###..###.##...', '###....##.###..', '##.....######..', '#.......#####..'],
    'YouTube': ['.##############.', '################', '######.#########', '######...#######', '######.....#####',
                '######.......###', '######.....#####', '######...#######', '######.#########', '################',
                '.##############.'],
    'TikTok': ['.......###.....', '.......###.....', '.......####....', '.......######..', '.......########',
               '.......########', '...###.###.####', '..####.###...##', '.#####.###.....', '####...###.....',
               '###....###.....', '###....###.....', '####..####.....', '.########......', '..######.......'],
}
LIVES = dict(zip(GUARDIANS, [3, 3, 3, 3, 3, 4, 4, 3, 4, 4]))
DEATH_LIVES = 9
SPIRITS = [('hitodama', 'chaser', 0), ('kasa', 'hopper', 0), ('gaki', 'keeper', 0),
           ('onryo', 'chaser', 2), ('chochin', 'hopper', 3), ('ittan', 'keeper', 3)]
MOVES = ['walk', 'jump', 'double', 'crouch', 'ladder', 'strike', 'chakra', 'scarf', 'dash', 'boost', 'fly', 'ult']
MOVE_SIZE = (160, 128)
SHOTS = ['guardian', 'powers', 'versus']
TVS = ['NTSC', 'PAL-M', 'PAL', 'PAL60', 'PAL-N', 'SECAM']
HERO_FRAMES = ['idle0', 'idle1', 'run0', 'run1', 'run2', 'run3', 'run4', 'run5', 'jump', 'fall', 'crouch',
               'slash', 'windup', 'follow', 'dash']
ZERO = ['.XXXXXX.', 'XXXXXXXX', 'XX....XX', 'XX....XX', 'XX....XX', 'XX....XX', 'XX....XX', 'XX....XX',
        'XXXXXXXX', '.XXXXXX.']
ICONS = ['favicon-16.png', 'favicon.png', 'favicon-48.png', 'favicon-96.png', 'apple-touch-icon.png', 'icon-192.png',
         'icon-512.png']
MEDIA = ['logo-crt.gif', 'guardian.gif', 'powers.gif', 'versus.gif']
COVER_SIZE = (1200, 630)
MEDIA_SIZE = {'logo-crt.gif': (420, 308), 'shot': (480, 378)}

BOOT = ('(function(d){d.classList.replace("no-js","js");try{var w=JSON.parse(sessionStorage.getItem("aladu-warp"));'
        'if(w&&Date.now()-w.at<8000){d.classList.add("warp-in");'
        'setTimeout(function(){if(!window.aladuWarp)d.classList.remove("warp-in")},2500)}'
        'else{sessionStorage.removeItem("aladu-warp");if(!localStorage.getItem("aladu-seen")){'
        'd.classList.add("first");var o=function(){d.classList.remove("first")};setTimeout(o,7000);'
        '["keydown","pointerdown"].forEach(function(e){addEventListener(e,o,{once:true})})}}'
        'localStorage.setItem("aladu-seen","1")}catch(e){}})(document.documentElement)')
SUN = ['#5a1218', '#7c1a1e', '#a02424', '#c23a26', '#dc5c2a', '#ea8232', '#f2a83e', '#f2c04c']


def rgb(c):
    r, g, b = ga._rgb(vcsim.NTSC, c)
    return '#%02x%02x%02x' % (r, g, b)


def ink(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return '#0d070a' if 0.299 * r + 0.587 * g + 0.114 * b > 140 else '#ffffff'


def pixel_svg(art):
    w, h = len(art[0]), len(art)
    d = ''.join('M%d %dh1v1h-1z' % (x, y) for y, row in enumerate(art) for x, c in enumerate(row) if c == '#')
    return ('<svg class="ico" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges" '
            'aria-hidden="true"><path fill="currentColor" d="%s"/></svg>' % (w, h, w * 2, h * 2, d))


def rows(txt):
    return txt.strip('\n').split('\n')


def esc(s):
    return html.escape(str(s), quote=True)


def dig(data, key):
    for part in key.split('.'):
        if not isinstance(data, dict) or part not in data:
            return None
        data = data[part]
    return data


class Strings:
    missing = {}

    def __init__(self, code, data, base):
        self.code, self.data, self.base = code, data, base

    def __call__(self, key):
        v = dig(self.data, key)
        if v is None:
            Strings.missing.setdefault(self.code, set()).add(key)
            v = dig(self.base, key)
        if v is None:
            raise KeyError(key)
        return v


def fill(text, links=None):
    out = esc(text)
    for k, v in (links or {}).items():
        out = out.replace('{' + k + '}', v)
    return out


def plain(text, words=None):
    for k, v in (words or {}).items():
        text = text.replace('{' + k + '}', v)
    return text


def page_path(lang, key):
    return (lang[1] + '/' if lang[1] else '') + PAGES[key][0]


def write(path, data, binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb' if binary else 'w', **({} if binary else {'encoding': 'utf-8', 'newline': '\n'})) as f:
        f.write(data)


def png(path, w, h, pixels):
    raw = b''.join(b'\x00' + bytes(v for px in row for v in px) for row in pixels)

    def chunk(kind, data):
        body = kind + data
        return struct.pack('>I', len(data)) + body + struct.pack('>I', zlib.crc32(body) & 0xFFFFFFFF)

    data = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
    write(path, data, binary=True)


def hex_rgba(c, a=255):
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), a)


def paint(path, grid):
    png(path, len(grid[0]), len(grid), [[hex_rgba(c) if c else (0, 0, 0, 0) for c in r] for r in grid])


def sprite_png(path, art, color, sx, sy, k, pad=1):
    w, h = len(art[0]) * sx + 2 * pad, len(art) * sy + 2 * pad
    on = hex_rgba(color)
    grid = [[(0, 0, 0, 0)] * (w * k) for _ in range(h * k)]
    for y, r in enumerate(art):
        for x, ch in enumerate(r):
            if ch == '.':
                continue
            for dy in range((pad + y * sy) * k, (pad + y * sy + sy) * k):
                for dx in range((pad + x * sx) * k, (pad + x * sx + sx) * k):
                    grid[dy][dx] = on
    png(path, w * k, h * k, grid)


def game_data():
    sky, ground, pf, en = ga.zone_colors()
    return {
        'forms': FORMS,
        'scarf': [rgb(c) for c in ga.SCARF_COLORS],
        'sky': [[rgb(c) for c in s] for s in sky],
        'ground': [rgb(c) for c in ground],
        'terrain': [rgb(c) for c in pf],
        'torii': rgb(0x34),
        'ecto': rgb(0xAE),
        'stone': rgb(0x08),
        'stoneHi': rgb(0x0C),
        'shot': [rgb(0x36), rgb(0x1E)],
        'bolt': [rgb(0x0E), rgb(0xC6)],
        'aura': [rgb(0x5A), rgb(0x0E)],
        'leaf': [rgb(0xC8), rgb(0xDA)],
        'ember': [rgb(0x36), rgb(0x1E)],
        'rain': rgb(0x9C),
        'snow': rgb(0x0E),
        'bubble': rgb(0xAE),
        'sand': [rgb(0x2C), rgb(0x1C)],
        'sun': [rgb(0x1E), rgb(0x2C)],
        'hero': {k: rows(ga.HERO[k]) for k in HERO_FRAMES},
        'slash': [rows(s) for s in ga.SLASH],
        'guard': {k: rows(ga.GUARD[k]) for k in GUARDIANS},
        'spirits': {k: rows(ga.ENEMY[k]) for k in ('hitodama0', 'hitodama1')},
        'zero': ZERO,
        'runPose': ga.RUN_POSE,
        'bob': ga.HERO_BOB,
    }


def md_inline(s):
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
    return s


def parse_changelog():
    with open(os.path.join(ROOT, 'CHANGELOG.md'), encoding='utf-8') as f:
        text = f.read()
    versions, cur, sec, item = [], None, None, None
    for line in text.split('\n'):
        m = re.match(r'^## \[([^\]]+)\](?: - (\S+))?', line)
        if m:
            cur = {'name': m.group(1), 'date': m.group(2), 'intro': [], 'sections': []}
            versions.append(cur)
            sec = item = None
            continue
        if cur is None:
            continue
        m = re.match(r'^### (.+)', line)
        if m:
            sec = {'title': m.group(1).strip(), 'items': []}
            cur['sections'].append(sec)
            item = None
            continue
        m = re.match(r'^- (.*)', line)
        if m and sec is not None:
            item = [m.group(1)]
            sec['items'].append(item)
            continue
        if line.startswith('  ') and item is not None:
            item.append(line.strip())
            continue
        if not line.strip():
            item = None
            continue
        if sec is None and not line.startswith('['):
            cur['intro'].append(line.strip())
    for v in versions:
        v['intro'] = ' '.join(v['intro'])
        for s in v['sections']:
            s['items'] = [' '.join(i) for i in s['items']]
    return versions


class Site:
    def __init__(self, base, out):
        self.base = base if base.endswith('/') else base + '/'
        self.out = out
        self.langs = []
        en = self.load('en')
        for lang in LANGS:
            data = self.load(lang[0])
            if data is not None:
                self.langs.append((lang, Strings(lang[0], data, en)))
        self.changes = [v for v in parse_changelog() if v['intro'] or v['sections']]
        self.version = next((v['name'] for v in self.changes if v['date']), '')
        self.data = game_data()
        self.today = datetime.date.today().isoformat()

    def load(self, code):
        p = os.path.join(SRC, 'i18n', code + '.json')
        if not os.path.exists(p):
            return None
        with open(p, encoding='utf-8') as f:
            return json.load(f)

    def build(self):
        if os.path.isdir(self.out):
            shutil.rmtree(self.out)
        self.assets()
        for lang, S in self.langs:
            for key in PAGES:
                self.render(lang, S, key)
        self.render(LANGS[0], self.langs[0][1], 'notfound')
        self.sitemap()
        self.meta_files()
        for code, keys in sorted(Strings.missing.items()):
            if code != 'en':
                print('  %-6s %d strings fall back to English' % (code, len(keys)))
        print('site: %d languages, %d pages, %s' % (len(self.langs), len(self.langs) * len(PAGES), self.out))

    def assets(self):
        a = os.path.join(self.out, 'assets')
        for name in ('style.css', 'game.js', 'site.js', 'warp.js'):
            shutil.copy(os.path.join(SRC, name), self.mk(a, name))
        for name in ('hack.woff', 'LICENSE.txt'):
            shutil.copy(os.path.join(SRC, 'fonts', name), self.mk(os.path.join(a, 'fonts'), name))
        shutil.copy(os.path.join(SRC, 'cover.png'), os.path.join(a, 'cover.png'))
        for name in MEDIA:
            shutil.copy(os.path.join(ROOT, 'docs', 'media', name), self.mk(os.path.join(a, 'media'), name))
        for name in MOVES + GUARDIANS:
            shutil.copy(os.path.join(SRC, 'moves', name + '.gif'), self.mk(os.path.join(a, 'moves'), name + '.gif'))
        write(os.path.join(a, 'sprites.js'), 'window.ALADU=' + json.dumps(self.data, separators=(',', ':')) + ';\n')
        d = self.data
        for i, g in enumerate(GUARDIANS):
            sprite_png(os.path.join(a, 'ghosts', g + '.png'), d['guard'][g], d['scarf'][i + 1], 2, 1, 6)
        sprite_png(os.path.join(a, 'ghosts', 'death.png'), rows(ga.GUARD['death0']), rgb(0x52), 2, 1, 6)
        sky, ground, pf, en = ga.zone_colors()
        for name, kind, zone in SPIRITS:
            sprite_png(os.path.join(a, 'ghosts', name + '.png'), rows(ga.ENEMY[name + '0']), rgb(en[zone]), 1, 1, 6)
        for name in ICONS:
            shutil.copy(os.path.join(SRC, 'icons', name), self.mk(a, name))
        shutil.copy(os.path.join(SRC, 'icons', 'favicon.ico'), self.mk(self.out, 'favicon.ico'))
        poses = ['run%d' % p for p in d['runPose']]
        for name, frames in (('aladu', [(p, d['bob'].get(p, 0)) for p in poses]),
                             ('wait', [('idle%d' % (n // 8), 0) for n in range(16)])):
            paint(os.path.join(a, 'run', name + '.png'), art.strip(d['hero'], frames, '#0c0a0e', ['#d0222a', '#8a161c']))
        paint(os.path.join(a, 'run', 'sun.png'), art.sunset(60, 42, SUN))
        paint(os.path.join(a, 'run', 'gate.png'), art.gate(96, 42, '#6e221c', '#3c1214'))

    def mk(self, folder, name):
        os.makedirs(folder, exist_ok=True)
        return os.path.join(folder, name)

    def sitemap(self):
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
               'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
        for key in PAGES:
            alts = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (h, self.base + page_path(l, key))
                           for l, _ in self.langs for h in l[3])
            for lang, _ in self.langs:
                pri = '1.0' if key == 'home' else '0.8' if key in ('about', 'ghosts', 'download') else '0.6'
                out.append('<url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>%s</url>' %
                           (self.base + page_path(lang, key), self.today, pri, alts))
        out.append('</urlset>')
        write(os.path.join(self.out, 'sitemap.xml'), '\n'.join(out) + '\n')

    def meta_files(self):
        bots = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot',
                'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'CCBot', 'Bingbot',
                'Googlebot']
        robots = ''.join('User-agent: %s\nAllow: /\n\n' % b for b in bots)
        robots += 'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % self.base
        write(os.path.join(self.out, 'robots.txt'), robots)
        write(os.path.join(self.out, 'llms.txt'), self.llms(False))
        write(os.path.join(self.out, 'llms-full.txt'), self.llms(True))
        manifest = {
            'name': 'Aladu Zero', 'short_name': 'Aladu Zero', 'start_url': './', 'display': 'browser',
            'background_color': '#0d070a', 'theme_color': '#0d070a',
            'icons': [{'src': 'assets/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                      {'src': 'assets/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}],
        }
        write(os.path.join(self.out, 'site.webmanifest'), json.dumps(manifest, indent=1) + '\n')
        write(os.path.join(self.out, '.nojekyll'), '')

    def llms(self, full):
        S = self.langs[0][1]
        en = LANGS[0]
        words = {'license': 'license', 'email': EMAIL, 'discussions': 'GitHub Discussions', 'github': 'GitHub',
                 'bug': S('links.bug'), 'howto': S('about.howto_title'),
                 'pick': S('download.pick_title'), 'year': str(YEAR)}
        L = ['# Aladu Zero', '', '> ' + S('meta.home_desc'), '']
        L += ['- Platform: Atari 2600, 32K cartridge with standard F4 bankswitching',
              '- Genre: action roguelite platformer, one hit kill; story mode for 1 player, versus for 2',
              '- Average playtime: about 15 minutes for a perfect run, about 1 hour to beat Death',
              '- Price: only the Atari 2600 demo is free (ROMs for NTSC, PAL-M, PAL, PAL60, PAL-N and SECAM)',
              '- Author: %s' % AUTHOR,
              '- Licensing and business contact: %s' % EMAIL,
              '- Community: %s/discussions' % REPO,
              '- Bug reports: %s' % (self.base + page_path(en, 'bug')),
              '- Social networks: @%s' % HANDLE,
              '- Source code: %s' % REPO,
              '- Game design document: %s/wiki' % REPO, '']
        L += ['## Pages', '']
        for key in PAGES:
            L.append('- [%s](%s): %s' % (S('meta.%s_title' % key), self.base + page_path(en, key),
                                         S('meta.%s_desc' % key)))
        L += ['', '## Languages', '', 'The site is available in %d languages:' % len(self.langs), '']
        for lang, Sx in self.langs:
            L.append('- [%s](%s)' % (Sx('lang.name'), self.base + page_path(lang, 'home')))
        if not full:
            L += ['', 'The full text of the site in English is in [llms-full.txt](%sllms-full.txt).' % self.base]
            return '\n'.join(L) + '\n'
        L += ['', '## About', '']
        L += [plain(p, words) for p in S('about.story')] + ['', plain(S('about.zones'), words), '']
        L += ['### ' + S('about.howto_title'), '', S('about.howto_intro'), '']
        L += ['- %s: %s' % (k, v) for k, v in S('about.controls')] + ['']
        L += ['### ' + S('about.rules_title'), ''] + ['- ' + r for r in S('about.rules')] + ['']
        L += ['### ' + S('about.time_title'), ''] + ['- %s %s' % (a, b) for a, b in S('about.time')] + ['']
        L += ['### ' + S('about.versus_title'), '', S('about.versus'), '']
        L += ['## ' + S('ghosts.title'), '', S('ghosts.intro'), '']
        for i, g in enumerate(GUARDIANS):
            L += ['### ' + S('ghosts.list.%s.name' % g), '',
                  '- %s: %s' % (S('ghosts.scarf'), S('ghosts.colors.' + FORM_COLOR[i + 1])),
                  '- %s: %d' % (S('ghosts.lives'), LIVES[g]),
                  '- %s: %s' % (S('ghosts.fights'), S('ghosts.list.%s.fights' % g)),
                  '- %s: %s' % (S('ghosts.power'), S('ghosts.list.%s.power' % g)), '']
        L += ['### ' + S('ghosts.death_title'), '', S('ghosts.death'), '']
        L += ['### ' + S('ghosts.spirits_title'), '', S('ghosts.spirits_intro'), '']
        L += ['- %s (%s): %s' % (S('ghosts.spirits.%s.name' % n), S('ghosts.kinds.' + k), S('ghosts.spirits.%s.d' % n))
              for n, k, _ in SPIRITS] + ['']
        L += ['### ' + S('ghosts.ult_title'), '', S('ghosts.ult'), '']
        L += ['## ' + S('download.title'), '', S('download.intro'), '']
        L += ['- %s: %s' % (tv, S('download.tv.' + tv)) for tv in TVS] + ['']
        L += ['%d. %s' % (i + 1, s) for i, s in enumerate(S('download.steps'))] + ['', '%s/releases' % REPO, '']
        L += ['## ' + S('faq.title'), '']
        for q, a in S('faq.items'):
            L += ['### ' + q, '', plain(a, words), '']
        L += ['## ' + S('troubleshooting.title'), '']
        for q, a in S('troubleshooting.items'):
            L += ['### ' + q, '', plain(a, words), '']
        return '\n'.join(L) + '\n'

    def render(self, lang, S, key):
        notfound = key == 'notfound'
        path = '404.html' if notfound else page_path(lang, key)
        ctx = Page(self, lang, S, key, path, absolute=notfound)
        out = os.path.join(self.out, '404.html') if notfound else os.path.join(self.out, path, 'index.html')
        write(out, ctx.html())


class Page:
    def __init__(self, site, lang, S, key, path, absolute=False):
        self.site, self.lang, self.S, self.key, self.path, self.absolute = site, lang, S, key, path, absolute
        self.page = PAGES.get(key, ('', 'sword', 5))
        self.form = self.page[1]
        self.sky = self.page[2]
        self.color = site.data['scarf'][FORMS.index(self.form)]

    def href(self, key):
        target = page_path(self.lang, key)
        if self.absolute:
            return self.site.base + target
        return ('../' * self.path.count('/') + target) or './'

    def asset(self, name):
        if self.absolute:
            return self.site.base + 'assets/' + name
        return '../' * self.path.count('/') + 'assets/' + name

    def root(self, name):
        if self.absolute:
            return self.site.base + name
        return '../' * self.path.count('/') + name

    def links(self):
        S = self.S
        return {
            'license': '<a href="%s/blob/main/LICENSE">%s</a>' % (REPO, esc(S('links.license'))),
            'email': '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL),
            'discussions': '<a href="%s/discussions">GitHub Discussions</a>' % REPO,
            'github': '<a href="%s">GitHub</a>' % REPO,
            'bug': '<a href="%s">%s</a>' % (self.href('bug'), esc(S('links.bug'))),
            'howto': '<a href="%s#how-to-play">%s</a>' % (self.href('about'), esc(S('about.howto_title'))),
            'pick': '<a href="%s#tv">%s</a>' % (self.href('download'), esc(S('download.pick_title'))),
            'year': str(YEAR),
        }

    def words(self):
        S = self.S
        return {'license': S('links.license'), 'email': EMAIL, 'discussions': 'GitHub Discussions',
                'github': 'GitHub', 'bug': S('links.bug'), 'year': str(YEAR)}

    def f(self, key):
        return fill(self.S(key), self.links())

    def t(self, key):
        return esc(self.S(key))

    def title(self):
        if self.key == 'home':
            return self.S('meta.home_title')
        if self.key == 'notfound':
            return '%s | Aladu Zero' % self.S('notfound.title')
        return '%s | Aladu Zero' % self.S('meta.%s_title' % self.key)

    def desc(self):
        return self.S('meta.%s_desc' % ('home' if self.key == 'notfound' else self.key))

    def html(self):
        S, site, lang = self.S, self.site, self.lang
        url = site.base + self.path if not self.absolute else site.base
        d = 'rtl' if lang[0] in RTL else 'ltr'
        alts = ''
        if self.key != 'notfound':
            alts = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (h, site.base + page_path(l, self.key))
                           for l, _ in site.langs for h in l[3])
        og_alt = ''.join('<meta property="og:locale:alternate" content="%s">\n' % l[4]
                         for l, _ in site.langs if l != lang)
        image = site.base + 'assets/cover.png'
        sky = site.data['sky'][self.sky]
        sky_css = 'linear-gradient(%s)' % ', '.join('%s %d%%, %s %d%%' % (c, i * 10, c, i * 10 + 10)
                                                     for i, c in enumerate(sky))
        robots = '<meta name="robots" content="noindex">\n' if self.key == 'notfound' else ''
        head = (
            '<!doctype html>\n<html lang="%s" dir="%s" class="no-js">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n%s'
            '<link rel="canonical" href="%s">\n%s'
            '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Aladu Zero">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s">\n<meta property="og:image" content="%s">\n'
            '<meta property="og:image:type" content="image/png">\n'
            '<meta property="og:image:width" content="%d">\n<meta property="og:image:height" content="%d">\n'
            '<meta property="og:image:alt" content="%s">\n<meta property="og:locale" content="%s">\n%s'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:site" content="@%s">\n'
            '<meta name="author" content="%s">\n<meta name="theme-color" content="#0d070a">\n'
            '%s'
            '<link rel="apple-touch-icon" href="%s">\n<link rel="manifest" href="%s">\n'
            '<link rel="preload" href="%s" as="font" type="font/woff" crossorigin>\n'
            '<link rel="stylesheet" href="%s">\n<script>%s</script>\n<script type="importmap">%s</script>\n'
            '<script type="application/ld+json">%s</script>\n</head>\n'
        ) % (lang[2], d, esc(self.title()), esc(self.desc()), robots, esc(url), alts,
             esc(self.title()), esc(self.desc()), esc(url), esc(image), *COVER_SIZE, esc(S('ui.og_alt')), lang[4], og_alt,
             HANDLE, AUTHOR, ''.join('<link rel="icon" type="image/png" sizes="%dx%d" href="%s">\n' % (n, n, self.asset(f))
                                     for n, f in ((16, 'favicon-16.png'), (32, 'favicon.png'), (48, 'favicon-48.png'),
                                                  (96, 'favicon-96.png'))), self.asset('apple-touch-icon.png'),
             self.root('site.webmanifest'), self.asset('fonts/hack.woff'), self.asset('style.css'), BOOT,
             json.dumps({'imports': {'three': THREE + 'three.module.min.js'},
                         'integrity': {THREE + k: v for k, v in THREE_FILES.items()}}, separators=(',', ':')),
             json.dumps(self.ld(url), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
        body = (
            '<body data-page="%s" data-form="%s" data-sky="%d" style="--accent:%s;--accent-ink:%s;--sky:%s">\n'
            '<div class="run" id="run" role="status"><div class="run-view"><i class="run-sun"></i><i class="run-gates"></i>'
            '<i class="run-aladu"></i><i class="run-road"></i></div><p>%s</p></div>\n'
            '<a class="skip" href="#main">%s</a>\n%s%s%s%s\n%s%s</body>\n</html>\n'
        ) % (self.key, self.form, self.sky, self.color, ink(self.color), sky_css, self.t('ui.loading'), self.t('ui.skip'),
             self.header(), self.stage(), '<main id="main" class="main">\n%s\n</main>' % self.main(), '',
             self.footer(), self.scripts())
        return head + body

    def ld(self, url):
        S, site = self.S, self.site
        base = site.base
        social = [u for _, u in SOCIAL]
        author = {'@type': 'Person', '@id': base + '#author', 'name': AUTHOR,
                  'contactPoint': {'@type': 'ContactPoint', 'email': EMAIL, 'contactType': 'licensing'}}
        game = {
            '@type': 'VideoGame', '@id': base + '#game', 'name': 'Aladu Zero', 'url': base,
            'description': S('meta.home_desc'), 'image': base + 'assets/cover.png',
            'author': {'@id': base + '#author'}, 'creator': {'@id': base + '#author'},
            'gamePlatform': 'Atari 2600', 'applicationCategory': 'Game',
            'genre': ['Roguelite', 'Action', 'Platformer'], 'playMode': ['SinglePlayer', 'MultiPlayer'],
            'numberOfPlayers': {'@type': 'QuantitativeValue', 'minValue': 1, 'maxValue': 2},
            'timeRequired': 'PT1H', 'copyrightYear': YEAR,
            'copyrightHolder': {'@id': base + '#author'}, 'license': REPO + '/blob/main/LICENSE',
            'softwareVersion': site.version, 'downloadUrl': REPO + '/releases/latest',
            'offers': {'@type': 'Offer', 'name': 'Atari 2600 demo', 'price': '0', 'priceCurrency': 'USD',
                       'availability': 'https://schema.org/InStock', 'url': base + 'download/'},
            'sameAs': [REPO] + social,
        }
        if not site.version:
            del game['softwareVersion']
        website = {'@type': 'WebSite', '@id': base + '#site', 'url': base, 'name': 'Aladu Zero',
                   'inLanguage': [l[2] for l, _ in site.langs], 'publisher': {'@id': base + '#author'}}
        kind = {'about': 'AboutPage', 'contact': 'ContactPage', 'faq': 'FAQPage',
                'ghosts': 'CollectionPage'}.get(self.key, 'WebPage')
        page = {'@type': kind, '@id': url + '#page', 'url': url, 'name': self.title(),
                'description': self.desc(), 'inLanguage': self.lang[2], 'isPartOf': {'@id': base + '#site'},
                'about': {'@id': base + '#game'}}
        graph = [website, author, game, page]
        if self.key not in ('home', 'notfound'):
            page['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Aladu Zero',
                 'item': base + page_path(self.lang, 'home')},
                {'@type': 'ListItem', 'position': 2, 'name': S('nav.' + self.key), 'item': url}]}
        if self.key == 'faq':
            page['mainEntity'] = [{'@type': 'Question', 'name': q,
                                   'acceptedAnswer': {'@type': 'Answer', 'text': plain(a, self.words())}}
                                  for q, a in S('faq.items')]
        if self.key == 'ghosts':
            page['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'name': S('ghosts.list.%s.name' % g),
                 'description': S('ghosts.list.%s.power' % g), 'image': base + 'assets/ghosts/%s.png' % g,
                 'url': url + '#' + g} for i, g in enumerate(GUARDIANS)]}
        return {'@context': 'https://schema.org', '@graph': graph}

    def header(self):
        S = self.S
        opts = ''.join('<option value="%s"%s lang="%s">%s</option>' % (
            esc(self.lang_href(l)), ' selected' if l == self.lang else '', l[2], esc(Sx('lang.name')))
            for l, Sx in self.site.langs)
        menu = ''.join('<a href="%s" data-form="%s" style="--c:%s;--ci:%s"%s><img src="%s" width="32" height="32" '
                       'alt="" loading="lazy"><span>%s</span></a>' % (
                           esc(href), form, c, ink(c), cur,
                           self.asset('favicon-96.png' if form == 'sword' else 'ghosts/%s.png' % form), self.t('nav.' + g))
                       for g, href, form, c, cur in self.gates())
        return (
            '<header class="top">\n<a class="brand" href="%s">'
            '<span class="sr">Aladu Zero</span><span aria-hidden="true">Aladu <b>// Zero</b></span></a>\n<div class="top-r">\n'
            '<label class="lang"><span class="sr">%s</span><select id="lang-select" aria-label="%s">%s</select></label>\n'
            '<a class="btn btn-small btn-bug" href="%s">%s<span>%s</span></a>\n'
            '<details class="menu" id="menu"><summary aria-label="%s"><i></i></summary><nav aria-label="%s">%s</nav>'
            '</details>\n</div>\n</header>\n'
        ) % (self.href('home'), self.t('ui.language'), self.t('ui.language'), opts,
             self.href('bug'), pixel_svg(BUG_ICON), self.t('nav.bug'), self.t('ui.menu'), self.t('ui.menu'), menu)

    def gates(self):
        for g in GATES:
            href, form = EXTERNAL[g] if g in EXTERNAL else (self.href(g), PAGES[g][1])
            yield (g, href, form, self.site.data['scarf'][FORMS.index(form)],
                   ' aria-current="page"' if g == self.key else '')

    def lang_href(self, lang):
        key = 'home' if self.key == 'notfound' else self.key
        if self.absolute:
            return self.site.base + page_path(lang, key)
        return ('../' * self.path.count('/') + page_path(lang, key)) or './'

    def stage(self):
        items = ['<a class="gate" href="%s" data-form="%s" data-name="%s" style="--c:%s;--ci:%s"%s>%s</a>' % (
            esc(href), form, '' if form == 'sword' else self.t('ghosts.list.%s.name' % form), c, ink(c), cur,
            self.t('nav.' + g)) for g, href, form, c, cur in self.gates()]
        keys = re.sub(r'\[(.+?)\]', r'<kbd>\1</kbd>', self.t('ui.hint_keys'))
        pad = ''.join('<button type="button" data-k="%s" aria-label="%s">%s</button>' % (k, k, s)
                      for k, s in (('left', '&#9664;'), ('right', '&#9654;'), ('down', '&#9660;'),
                                   ('up', '&#9650;'), ('fire', '&#10022;')))
        return (
            '<section class="stage" id="stage" aria-label="%s">\n%s<div class="game" id="game" aria-hidden="true"></div>\n'
            '<nav class="gates" id="gates" aria-label="%s">%s</nav>\n'
            '<p class="hint"><span class="hint-keys">%s</span><span class="hint-touch">%s</span></p>\n'
            '<div class="pad" aria-hidden="true">%s</div>\n</section>\n'
        ) % (self.t('ui.game_label'), self.nojs(), self.t('ui.menu'), ''.join(items), keys,
             self.t('ui.hint_touch'), pad)

    def nojs(self):
        ghosts = ['<img src="%s" width="108" height="108" alt="" style="--i:%d">' % (self.asset('ghosts/%s.png' % g), i)
                  for i, g in enumerate(GUARDIANS)]
        return (
            '<noscript><div class="off"><div class="off-view" aria-hidden="true"><i class="off-sun"></i><i class="off-gate"></i>'
            '<span class="off-ghosts">%s</span><span class="off-ghosts">%s</span><i class="off-aladu"></i><i class="off-road"></i>'
            '</div>\n<div class="off-note frame"><p class="off-title">%s</p><p>%s</p><p class="muted">%s</p>'
            '<a class="btn btn-primary" href="">%s</a></div></div></noscript>\n'
        ) % (''.join(ghosts[:5]), ''.join(ghosts[5:]), self.t('nojs.title'), self.t('nojs.text'), self.t('nojs.hint'),
             self.t('nojs.reload'))

    def footer(self):
        langs = ''.join('<li><a href="%s" hreflang="%s" lang="%s">%s</a></li>' % (
            esc(self.lang_href(l)), l[2], l[2], esc(Sx('lang.name'))) for l, Sx in self.site.langs)
        return (
            '<footer class="foot">\n'
            '<noscript><details class="langs"><summary>%s</summary><ul>%s</ul></details></noscript>\n'
            '<p class="fx" id="fx" hidden><span>%s</span><button type="button" data-fx="full">%s</button>'
            '<button type="button" data-fx="calm">%s</button></p>\n'
            '<p class="legal">%s <a href="%s/blob/main/LICENSE">%s</a> · <a href="%s">%s</a></p>\n'
            '<p class="legal small">%s</p>\n</footer>\n'
        ) % (self.t('footer.languages'), langs, self.t('footer.motion'), self.t('footer.motion_full'),
             self.t('footer.motion_calm'), self.f('footer.copyright'), REPO, self.t('footer.license'), REPO,
             self.t('footer.source'), self.t('footer.trademark'))

    def scripts(self):
        S, site = self.S, self.site
        key = 'home' if self.key == 'notfound' else self.key
        alts = [{'h': l[2], 'u': self.lang_href(l), 'r': Sx('ui.read_in')} for l, Sx in site.langs]
        js = {
            'lang': self.lang[2], 'api': API, 'repo': REPO, 'alts': alts, 'version': site.version,
            'dl': {k: S('download.' + k) for k in ('latest', 'released', 'button', 'none', 'error', 'notes')},
            'issues': {k: S('troubleshooting.' + k) for k in ('open', 'closed', 'none', 'error', 'updated')},
            'close': S('ui.close'),
        }
        return (
            '<script type="application/json" id="site-data">%s</script>\n'
            '<script defer src="%s"></script>\n<script type="module" src="%s"></script>\n'
            '<script defer src="%s" integrity="%s" crossorigin="anonymous"></script>\n'
            '<script defer src="%s"></script>\n<script defer src="%s"></script>\n'
        ) % (json.dumps(js, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'), self.asset('sprites.js'),
             self.asset('warp.js'), PHASER[0], PHASER[1], self.asset('game.js'), self.asset('site.js'))

    def main(self):
        return getattr(self, 'main_' + self.key)()

    def h1(self, text, lead=None):
        ghost, name = ('death', 'ghosts.death_title') if self.form == 'sword' else (
            self.form, 'ghosts.list.%s.name' % self.form)
        return (
            '<header class="page-head frame"><img class="page-ghost" src="%s" width="126" height="126" alt="%s">'
            '<div><h1>%s</h1>%s</div></header>'
        ) % (self.asset('ghosts/%s.png' % ghost), self.t(name), text, '<p class="lead">%s</p>' % lead if lead else '')

    def main_home(self):
        S = self.S
        feats = ''.join('<li class="card"><h3>%s</h3><p>%s</p></li>' % (esc(x['t']), esc(x['d']))
                        for x in S('home.features'))
        strip = ''.join('<a href="%s#%s" style="--c:%s"><img src="%s" width="64" height="64" alt="%s" loading="lazy">'
                        '<span class="tip" aria-hidden="true">%s</span></a>' % (
            self.href('ghosts'), g, self.site.data['scarf'][i + 1], self.asset('ghosts/%s.png' % g),
            self.t('ghosts.list.%s.name' % g), self.t('ghosts.list.%s.name' % g)) for i, g in enumerate(GUARDIANS))
        w, h = MEDIA_SIZE['logo-crt.gif']
        return (
            '<section class="hero frame">\n<div class="hero-art"><img src="%s" width="%d" height="%d" alt="%s"></div>\n'
            '<div class="hero-copy"><p class="eyebrow">%s</p><h1><span class="h1-name">Aladu Zero</span> '
            '<span class="h1-tag">%s</span></h1><p class="lead">%s</p>'
            '<div class="cta"><a class="btn btn-primary" href="%s">%s</a><a class="btn" href="%s">%s</a></div></div>\n'
            '</section>\n<section class="ghost-strip frame" aria-label="%s">%s</section>\n'
            '<section><h2>%s</h2><ul class="cards cards-4">%s</ul></section>\n'
            '<section class="card frame made"><h2>%s</h2><p>%s</p></section>'
        ) % (self.asset('media/logo-crt.gif'), w, h, self.t('ui.logo_alt'), self.t('home.eyebrow'),
             self.t('home.title'), self.t('home.text'), self.href('download'), self.t('home.cta_download'),
             self.href('ghosts'), self.t('home.cta_ghosts'), self.t('nav.ghosts'), strip,
             self.t('home.features_title'), feats, self.t('home.made_title'),
             self.t('home.made_text'))

    def clip(self, name):
        return '<img class="clip" src="%s" width="%d" height="%d" loading="lazy" decoding="async" alt="">' % (
            (self.asset('moves/%s.gif' % name),) + MOVE_SIZE)

    def main_about(self):
        S = self.S
        story = ''.join('<p>%s</p>' % esc(p) for p in S('about.story'))
        w, h = MEDIA_SIZE['shot']
        shots = ''.join('<figure class="shot"><img src="%s" width="%d" height="%d" loading="lazy" alt="%s">'
                        '<figcaption>%s</figcaption></figure>' % (
                            self.asset('media/%s.gif' % s), w, h, self.t('about.shots.' + s),
                            self.t('about.shots.' + s)) for s in SHOTS)
        moves = ''.join('<li class="move">%s<div class="move-body"><kbd>%s</kbd><p>%s</p></div></li>' % (
            self.clip(m), esc(k), esc(v)) for m, (k, v) in zip(MOVES, S('about.controls')))
        powers = ''.join(
            '<li class="move move-power" style="--c:%s">%s<div class="move-body"><h4><a href="%s#%s"><img src="%s" width="36" '
            'height="36" loading="lazy" alt="">%s</a></h4></div></li>' % (
                self.site.data['scarf'][i + 1], self.clip(g), self.href('ghosts'), g, self.asset('ghosts/%s.png' % g),
                self.t('ghosts.list.%s.name' % g)) for i, g in enumerate(GUARDIANS))
        rules = ''.join('<li>%s</li>' % esc(r) for r in S('about.rules'))
        times = ''.join('<div class="stat"><strong>%s</strong><span>%s</span></div>' % (esc(a), esc(b))
                        for a, b in S('about.time'))
        return (
            '%s\n<section><h2>%s</h2>%s<p>%s</p></section>\n'
            '<section><h2>%s</h2><div class="shots">%s</div></section>\n'
            '<section id="how-to-play"><h2>%s</h2><p>%s</p>'
            '<p class="moves-bar" hidden><button type="button" class="btn btn-small" id="moves-toggle" data-pause="%s" data-play="%s">%s</button></p>'
            '<ul class="moves">%s</ul><h3 id="powers">%s</h3><ul class="moves moves-powers">%s</ul></section>\n'
            '<section><h2>%s</h2><ol class="rules">%s</ol></section>\n'
            '<section id="playtime"><h2>%s</h2><div class="stats">%s</div><p>%s</p></section>\n'
            '<section><h2>%s</h2><p>%s</p></section>'
        ) % (self.h1(self.t('about.title')), self.t('about.story_title'), story, self.t('about.zones'),
             self.t('about.shots_title'), shots, self.t('about.howto_title'), self.t('about.howto_intro'),
             self.t('about.moves.pause'), self.t('about.moves.play'), self.t('about.moves.pause'), moves,
             self.t('about.moves.title'), powers,
             self.t('about.rules_title'), rules, self.t('about.time_title'), times, self.t('about.time_note'),
             self.t('about.versus_title'), self.t('about.versus'))

    def main_ghosts(self):
        S, d = self.S, self.site.data
        cards = []
        for i, g in enumerate(GUARDIANS):
            c = d['scarf'][i + 1]
            cards.append(
                '<li class="ghost" id="%s" style="--c:%s;--ci:%s"><div class="ghost-art"><img src="%s" width="108" '
                'height="108" loading="lazy" alt="%s"></div><div class="ghost-body"><h2>%s</h2>'
                '<p class="chips"><span class="chip chip-color">%s: %s</span><span class="chip">%s: %d</span></p>'
                '<h3>%s</h3><p>%s</p><h3>%s</h3><p>%s</p></div></li>' % (
                    g, c, ink(c), self.asset('ghosts/%s.png' % g), self.t('ghosts.list.%s.name' % g),
                    self.t('ghosts.list.%s.name' % g), self.t('ghosts.scarf'),
                    self.t('ghosts.colors.' + FORM_COLOR[i + 1]), self.t('ghosts.lives'), LIVES[g],
                    self.t('ghosts.fights'), self.t('ghosts.list.%s.fights' % g), self.t('ghosts.power'),
                    self.t('ghosts.list.%s.power' % g)))
        spirits = ''.join(
            '<li class="spirit"><img src="%s" width="60" height="108" loading="lazy" alt="%s"><div><h3>%s</h3>'
            '<p class="chips"><span class="chip">%s</span></p><p>%s</p></div></li>' % (
                self.asset('ghosts/%s.png' % n), self.t('ghosts.spirits.%s.name' % n),
                self.t('ghosts.spirits.%s.name' % n), self.t('ghosts.kinds.' + k), self.t('ghosts.spirits.%s.d' % n))
            for n, k, _ in SPIRITS)
        return (
            '%s\n<ul class="ghosts">%s'
            '<li class="death card frame" id="death" style="--c:%s"><div class="ghost-art"><img src="%s" width="108" height="108" '
            'loading="lazy" alt="%s"></div><div><h2>%s</h2><p class="chips"><span class="chip">%s: %d</span></p>'
            '<p>%s</p></div></li></ul>\n'
            '<section id="ult"><h2>%s</h2><p>%s</p></section>\n'
            '<section id="spirits"><h2>%s</h2><p>%s</p><ul class="spirits">%s</ul></section>'
        ) % (self.h1(self.t('ghosts.title'), self.t('ghosts.intro')), ''.join(cards), rgb(0x52), self.asset('ghosts/death.png'),
             self.t('ghosts.death_title'), self.t('ghosts.death_title'), self.t('ghosts.lives'), DEATH_LIVES,
             self.t('ghosts.death'), self.t('ghosts.ult_title'), self.t('ghosts.ult'), self.t('ghosts.spirits_title'),
             self.t('ghosts.spirits_intro'), spirits)

    def main_download(self):
        S = self.S
        hide = '' if self.site.version else ' hidden'
        rows_ = ''.join(
            '<tr data-tv="%s"><th scope="row">%s</th><td>%s</td><td><a class="btn btn-small btn-primary dl" '
            'href="%s/releases/latest" data-tv="%s">%s</a></td></tr>' % (
                tv, tv, self.t('download.tv.' + tv), REPO, tv, self.t('download.button')) for tv in TVS)
        steps = ''.join('<li>%s</li>' % esc(s) for s in S('download.steps'))
        return (
            '%s\n<section class="card frame release" id="release"><p class="release-ver"%s><span>%s</span> '
            '<strong id="rel-version">%s</strong> <span id="rel-date"></span></p>'
            '<p id="rel-status" class="muted"%s>%s</p><p%s><a id="rel-notes" href="%s/releases/latest">%s</a></p></section>\n'
            '<section id="tv"><h2>%s</h2><p>%s</p><div class="table-wrap frame"><table class="tv"><thead><tr><th scope="col">%s</th>'
            '<th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p><a href="%s/releases">%s</a></p></section>\n'
            '<section><h2>%s</h2><ol class="steps">%s</ol></section>\n'
            '<section class="card frame"><p>%s</p></section>'
        ) % (self.h1(self.t('download.title'), self.t('download.intro')), hide, self.t('download.latest'),
             esc(self.site.version), '' if hide else ' hidden', self.t('download.none') if hide else '', hide, REPO, self.t('download.notes'), self.t('download.pick_title'),
             self.t('download.pick_intro'), self.t('download.col_version'), self.t('download.col_where'),
             self.t('download.col_file'), rows_, REPO, self.t('download.all'), self.t('download.steps_title'), steps,
             self.f('download.source'))

    def main_faq(self):
        items = ''.join('<details class="qa"><summary>%s</summary><p>%s</p></details>' % (
            esc(q), fill(a, self.links())) for q, a in self.S('faq.items'))
        return '%s\n<div class="qas">%s</div>' % (self.h1(self.t('faq.title')), items)

    def main_changelog(self):
        S = self.S
        out = []
        if not self.site.changes:
            return '%s\n<section class="ver card frame"><p>%s</p></section>' % (
                self.h1(self.t('changelog.title'), self.t('changelog.intro')), self.t('download.none'))
        for v in self.site.changes:
            name = self.t('ui.unreleased') if v['name'] == 'Unreleased' else 'v' + esc(v['name'])
            date = ' <time datetime="%s">%s</time>' % (v['date'], v['date']) if v['date'] else ''
            body = '<p>%s</p>' % md_inline(v['intro']) if v['intro'] else ''
            for s in v['sections']:
                body += '<h3>%s</h3><ul>%s</ul>' % (esc(s['title']), ''.join('<li>%s</li>' % md_inline(i)
                                                                             for i in s['items']))
            out.append('<section class="ver card frame" lang="en" id="v-%s"><h2>%s%s</h2>%s</section>' % (
                esc(v['name'].lower()), name, date, body))
        return '%s\n%s\n<p><a href="%s/blob/main/CHANGELOG.md">%s</a></p>' % (
            self.h1(self.t('changelog.title'), self.t('changelog.intro')), '\n'.join(out), REPO,
            self.t('changelog.full'))

    def main_troubleshooting(self):
        S = self.S
        items = ''.join('<details class="qa"><summary>%s</summary><p>%s</p></details>' % (
            esc(q), fill(a, self.links())) for q, a in S('troubleshooting.items'))
        return (
            '%s\n<div class="qas">%s</div>\n<section id="reported"><h2>%s</h2><p>%s</p>'
            '<div id="issues" class="issues" data-state="loading"><p class="muted">%s</p></div>'
            '<p><a href="%s/issues?q=is%%3Aissue">%s</a></p></section>\n<section class="card frame"><p>%s</p></section>'
        ) % (self.h1(self.t('troubleshooting.title')), items,
             self.t('troubleshooting.reported_title'), self.t('troubleshooting.reported_intro'), self.t('ui.loading'),
             REPO, self.t('troubleshooting.all'), self.f('troubleshooting.still'))

    def main_bug(self):
        S = self.S
        tvs = ''.join('<option value="%s">%s</option>' % (tv, tv) for tv in TVS)
        return (
            '%s\n<form class="card frame form" id="bug-form" action="%s/issues/new" method="get" target="_blank">'
            '<input type="hidden" name="template" value="bug_report.yml"><input type="hidden" name="labels" value="bug">'
            '<label>%s<input name="title" required maxlength="120" placeholder="%s"></label>'
            '<label>%s<textarea name="what-happened" required rows="5" placeholder="%s"></textarea></label>'
            '<label>%s<textarea name="steps" rows="4" placeholder="%s"></textarea></label>'
            '<div class="row"><label>%s<input name="version" value="%s"></label>'
            '<label>%s<select name="tv"><option value="">%s</option>%s</select></label></div>'
            '<label>%s<input name="platform" placeholder="%s"></label>'
            '<p class="muted">%s %s</p><p><button class="btn btn-primary" type="submit">%s</button></p></form>\n'
            '<p>%s</p>'
        ) % (self.h1(self.t('bug.title'), self.t('bug.intro')), REPO, self.t('bug.f_title'), self.t('bug.f_title_ph'),
             self.t('bug.f_what'), self.t('bug.f_what_ph'), self.t('bug.f_steps'), self.t('bug.f_steps_ph'),
             self.t('bug.f_version'), esc(self.site.version), self.t('bug.f_tv'), self.t('bug.f_tv_unknown'), tvs,
             self.t('bug.f_platform'), self.t('bug.f_platform_ph'), self.t('bug.note'), self.t('bug.any_lang'),
             self.t('bug.submit'), self.f('bug.other'))

    def main_contact(self):
        social = ''.join('<li><a class="btn btn-small" href="%s" rel="me noopener" target="_blank">%s%s</a></li>' % (
            u, pixel_svg(SOCIAL_ICON[n]), n) for n, u in SOCIAL)
        return (
            '%s\n<div class="cards cards-2">'
            '<section class="card frame"><h2>%s</h2><p>%s</p></section>'
            '<section class="card frame"><h2>%s</h2><p>%s</p></section>'
            '<section class="card frame"><h2>%s</h2><p>%s</p><ul class="social social-big">%s</ul></section></div>'
        ) % (self.h1(self.t('contact.title')), self.t('contact.business_title'), self.f('contact.business'),
             self.t('contact.community_title'), self.f('contact.community'), self.t('contact.social_title'), self.f('contact.social'), social)

    def main_notfound(self):
        return '%s\n<p><a class="btn btn-primary" href="%s">%s</a></p>' % (
            self.h1(self.t('notfound.title'), self.t('notfound.text')), self.href('home'), self.t('notfound.home'))


def main():
    ap = argparse.ArgumentParser(description='Build the Aladu Zero website.')
    ap.add_argument('--url', default=os.environ.get('SITE_URL', DEFAULT_URL), help='public base URL of the site')
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'site'), help='output folder')
    args = ap.parse_args()
    Site(args.url, os.path.abspath(args.out)).build()


if __name__ == '__main__':
    main()
