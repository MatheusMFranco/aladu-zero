import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = re.compile(r'^## \[([^\]]+)\](.*)$')
SEMVER = re.compile(r'^\d+\.\d+\.\d+$')


def sections():
    out = []
    with open(os.path.join(ROOT, 'CHANGELOG.md'), encoding='utf-8') as f:
        for line in f.read().splitlines():
            m = HEAD.match(line)
            if m:
                out.append((m.group(1).strip(), []))
            elif out:
                out[-1][1].append(line)
    return out


def released():
    vs = [(v, body) for v, body in sections() if v.lower() != 'unreleased']
    for v, body in vs:
        if not SEMVER.match(v):
            sys.exit('CHANGELOG.md: invalid version: %r (use x.y.z)' % v)
        if not any(line.strip() for line in body):
            sys.exit('CHANGELOG.md: version %s has no notes' % v)
    return vs


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'version'
    vs = released()
    if cmd == 'version':
        print(vs[0][0] if vs else '')
        return
    if cmd != 'notes':
        sys.exit('usage: release_notes.py version | notes [VERSION]')
    if not vs:
        sys.exit('CHANGELOG.md: no version "## [x.y.z] - date"')
    want = sys.argv[2] if len(sys.argv) > 2 else vs[0][0]
    body = dict(vs).get(want)
    if body is None:
        sys.exit('CHANGELOG.md: version %s does not exist' % want)
    text = '\n'.join(body).strip('\n')
    foot = os.path.join(ROOT, '.github', 'release_footer.md')
    if os.path.exists(foot):
        with open(foot, encoding='utf-8') as f:
            foot_text = f.read().strip('\n').replace('vX.Y.Z', 'v' + want)
            text += '\n\n' + foot_text.replace('VX.Y.Z', 'V' + want)
    sys.stdout.write(text + '\n')


if __name__ == '__main__':
    main()
