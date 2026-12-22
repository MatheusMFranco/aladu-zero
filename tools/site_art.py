def mix(a, b, t):
    pa, pb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


def strip(hero, poses, black, scarf):
    wide, high, back = 22, 18, 13
    out = [[None] * (wide * len(poses)) for _ in range(high)]
    for i, (pose, lift) in enumerate(poses):
        ox = i * wide
        for n in range(11):
            wave = [0, 1, 1, 0, 0, -1, -1, 0][(n + i // 2 * 3) % 8] if n > 2 else 0
            y = 10 + lift + wave + (n > 7)
            for dy in range(2 if n < 8 else 1):
                out[y + dy][ox + back + 2 - n] = scarf[0] if dy == 0 else scarf[1]
        for y, r in enumerate(hero[pose]):
            for x, c in enumerate(r):
                if c != '.':
                    out[2 + y + lift][ox + back + x] = black
        for x in range(3, 7):
            out[10 + lift][ox + back + x] = scarf[0]
    return out


def sunset(size, high, bands):
    r = size / 2
    return [[bands[y * len(bands) // high] if (x + 0.5 - r) ** 2 + (y + 0.5 - r) ** 2 <= r * r else None
             for x in range(size)] for y in range(high)]


def gate(wide, high, wood, dark):
    out = [[None] * wide for _ in range(high)]

    def box(x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                out[yy][xx] = c

    left = (wide - 36) // 2
    box(left, 2, 36, 2, wood)
    box(left - 1, 1, 3, 2, wood)
    box(left + 34, 1, 3, 2, wood)
    box(left + 2, 4, 32, 1, dark)
    box(left + 3, 8, 30, 1, wood)
    for x in (left + 6, left + 28):
        box(x, 5, 2, high - 5, wood)
        box(x - 1, high - 3, 4, 3, dark)
    box(left + 16, 4, 5, 5, dark)
    return out
