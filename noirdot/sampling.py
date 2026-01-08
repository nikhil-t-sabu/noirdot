from .config import VARIANCE_THRESHOLD


def average_sample(img, x, y, r):
    w, h = img.size
    rs = gs = bs = c = 0

    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            px = min(max(x + dx, 0), w - 1)
            py = min(max(y + dy, 0), h - 1)
            r_, g_, b_ = img.getpixel((px, py))
            rs += r_
            gs += g_
            bs += b_
            c += 1

    return (rs // c, gs // c, bs // c)


def stabilize(samples, row_width):
    out = []
    n = len(samples)

    for i, (x, y, rgb) in enumerate(samples):
        rs = gs = bs = var = c = 0
        r, g, b = rgb

        for j in range(max(0, i - row_width), min(n, i + row_width + 1)):
            _, _, (rr, gg, bb) = samples[j]
            rs += rr
            gs += gg
            bs += bb
            var += (r - rr) ** 2 + (g - gg) ** 2 + (b - bb) ** 2
            c += 1

        if var / c < VARIANCE_THRESHOLD:
            out.append((x, y, (rs // c, gs // c, bs // c)))
        else:
            out.append((x, y, rgb))

    return out
