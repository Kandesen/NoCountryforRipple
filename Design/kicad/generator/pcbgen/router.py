"""Small grid A* router for the Rev B board (F.Cu, In2.Cu, B.Cu; In1 is the solid GND plane)."""
import numpy as np, heapq, math
from scipy import ndimage
from PIL import Image, ImageDraw
import pcbnew

MM = pcbnew.FromMM
RES = 0.1
CLR = 0.2
VIA_D, VIA_DR = 0.6, 0.3
# per-layer step cost: prefer the outer layers (they can be probed and cut during debugging), In2 last
LCOST = (1.0, 1.6, 1.15)
LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
LNAME = ['F.Cu', 'In2.Cu', 'B.Cu']


class Grid:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.nx = int(round((x1 - x0) / RES)) + 1
        self.ny = int(round((y1 - y0) / RES)) + 1
        self.owner = np.zeros((3, self.ny, self.nx), np.int32)   # 0 free, >0 net code, -1 blocked for all
        self.solid = np.zeros((3, self.ny, self.nx), np.int32)   # copper that is certainly there (for targets)
        self.vias = np.zeros((self.ny, self.nx), bool)
        self.zone = {}   # net -> bool mask (F.Cu) of power zone area
        self.yy, self.xx = np.mgrid[0:self.ny, 0:self.nx]

    def c2(self, x, y):
        return int(round((x - self.x0) / RES)), int(round((y - self.y0) / RES))

    def p2(self, i, j):
        return self.x0 + i * RES, self.y0 + j * RES

    def mark_rect(self, layers, x0, y0, x1, y1, code):
        i0, j0 = self.c2(x0 - 0.05, y0 - 0.05); i1, j1 = self.c2(x1 + 0.05, y1 + 0.05)
        i0, i1 = sorted((i0, i1)); j0, j1 = sorted((j0, j1))
        i0 = max(i0, 0); j0 = max(j0, 0); i1 = min(i1, self.nx - 1); j1 = min(j1, self.ny - 1)
        for L in layers:
            sl = self.owner[L, j0:j1 + 1, i0:i1 + 1]
            if code == -1:
                sl[:] = -1
            else:
                sl[(sl != 0) & (sl != code)] = -1
                sl[sl == 0] = code

    def solid_rect(self, layers, x0, y0, x1, y1, code, shrink=0.15):
        i0, j0 = self.c2(x0 + shrink, y0 + shrink); i1, j1 = self.c2(x1 - shrink, y1 - shrink)
        for L in layers:
            self.solid[L, max(j0, 0):j1 + 1, max(i0, 0):i1 + 1] = code

    def solid_disk(self, layers, x, y, r, code):
        i, j = self.c2(x, y); n = int(math.ceil(r / RES)) + 1
        j0, j1, i0, i1 = max(j - n, 0), min(j + n, self.ny - 1), max(i - n, 0), min(i + n, self.nx - 1)
        yy, xx = np.mgrid[j0:j1 + 1, i0:i1 + 1]
        m = ((xx - i) ** 2 + (yy - j) ** 2) * RES * RES <= r * r
        for L in layers:
            self.solid[L, j0:j1 + 1, i0:i1 + 1][m] = code

    def mark_disk(self, layers, x, y, r, code):
        i, j = self.c2(x, y); n = int(math.ceil(r / RES)) + 2
        j0, j1, i0, i1 = max(j - n, 0), min(j + n, self.ny - 1), max(i - n, 0), min(i + n, self.nx - 1)
        yy, xx = np.mgrid[j0:j1 + 1, i0:i1 + 1]
        m = (self.x0 + xx * RES - x) ** 2 + (self.y0 + yy * RES - y) ** 2 <= (r + 0.05) ** 2
        for L in layers:
            sl = self.owner[L, j0:j1 + 1, i0:i1 + 1]
            if code == -1:
                sl[m] = -1
            else:
                sl[m & (sl != 0) & (sl != code)] = -1
                sl[m & (sl == 0)] = code

    def mark_seg(self, L, xa, ya, xb, yb, w, code):
        r = w / 2
        i0, j0 = self.c2(min(xa, xb) - r - 0.2, min(ya, yb) - r - 0.2); i1, j1 = self.c2(max(xa, xb) + r + 0.2, max(ya, yb) + r + 0.2)
        i0, j0 = max(i0, 0), max(j0, 0); i1, j1 = min(i1, self.nx - 1), min(j1, self.ny - 1)
        yy, xx = np.mgrid[j0:j1 + 1, i0:i1 + 1]
        px = self.x0 + xx * RES; py = self.y0 + yy * RES
        dx, dy = xb - xa, yb - ya; L2 = dx * dx + dy * dy
        t = np.clip(((px - xa) * dx + (py - ya) * dy) / L2, 0, 1) if L2 > 0 else 0 * px
        d2 = (px - xa - t * dx) ** 2 + (py - ya - t * dy) ** 2
        m = d2 <= (r + 0.05) ** 2
        if code > 0:
            self.solid[L, j0:j1 + 1, i0:i1 + 1][d2 <= max(r - 0.06, 0.05) ** 2] = code
        sl = self.owner[L, j0:j1 + 1, i0:i1 + 1]
        sl[m & (sl != 0) & (sl != code)] = -1
        sl[m & (sl == 0)] = code

    def mark_poly(self, L, pts, code):
        img = Image.new('L', (self.nx, self.ny), 0)
        ImageDraw.Draw(img).polygon([((x - self.x0) / RES, (y - self.y0) / RES) for x, y in pts], fill=1)
        m = np.array(img, bool)
        sl = self.owner[L]
        sl[m & (sl != 0) & (sl != code)] = -1
        sl[m & (sl == 0)] = code
        self.zone[code] = self.zone.get(code, np.zeros_like(m)) | m


def disk(r):
    n = int(math.ceil(r / RES))
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    return (xx * xx + yy * yy) * RES * RES <= r * r


DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def astar(G, code, src_cells, tgt_mask, w, box, layers_ok=(0, 1, 2), via_cost=1.2, extra_block=None, src_free=None):
    """src_cells: list of (L,i,j). tgt_mask: bool [3,ny,nx]. Returns list of (L,i,j)."""
    i0, j0, i1, j1 = box
    i0 = max(i0, 0); j0 = max(j0, 0); i1 = min(i1, G.nx - 1); j1 = min(j1, G.ny - 1)
    sub = (slice(j0, j1 + 1), slice(i0, i1 + 1))
    foreign0 = (G.owner[:, sub[0], sub[1]] != 0) & (G.owner[:, sub[0], sub[1]] != code)
    foreign = foreign0.copy()
    if extra_block is not None:
        foreign |= extra_block[:, sub[0], sub[1]]
    rt = CLR + w / 2 + 0.1
    blk = np.stack([ndimage.binary_dilation(foreign[L], disk(rt)) for L in range(3)])
    for L in range(3):
        if L not in layers_ok:
            blk[L] = True
    if src_free is not None:
        blk &= ~src_free[:, sub[0], sub[1]]
    vf = ndimage.binary_dilation(foreign0.any(0), disk(VIA_D / 2 + CLR + 0.1))
    vf |= ndimage.binary_dilation(G.vias[sub[0], sub[1]], disk(0.62))
    tgt = tgt_mask[:, sub[0], sub[1]]
    H, W = blk.shape[1:]
    tl = np.argwhere(tgt)
    if len(tl) == 0:
        return None
    tc = tl[:, 1:]  # (j,i)
    tcen = tc.mean(0)

    def h(j, i):
        d = np.abs(tc - (j, i)).min(0) if False else None
        dy = abs(j - tcen[0]); dx = abs(i - tcen[1])
        return 0.0

    # heuristic: octile distance to nearest target via KD approximation (use a few sample points)
    samp = tc[np.linspace(0, len(tc) - 1, min(len(tc), 64)).astype(int)]

    def heur(j, i):
        dy = np.abs(samp[:, 0] - j); dx = np.abs(samp[:, 1] - i)
        d = np.maximum(dx, dy) + 0.4142 * np.minimum(dx, dy)
        return d.min() * RES * 0.95

    openh = []
    g = {}
    prev = {}
    for (L, i, j) in src_cells:
        ii, jj = i - i0, j - j0
        if 0 <= ii < W and 0 <= jj < H:
            s = (L, jj, ii, -1)
            g[s] = 0.0
            heapq.heappush(openh, (heur(jj, ii), 0.0, s))
    best = None
    n = 0
    while openh:
        f, gc, s = heapq.heappop(openh)
        if g.get(s, 1e9) < gc - 1e-9:
            continue
        L, j, i, d = s
        if tgt[L, j, i] and gc > 0:
            best = s
            break
        n += 1
        if n > 1500000:
            break
        for k, (di, dj) in enumerate(DIRS):
            ni, nj = i + di, j + dj
            if not (0 <= ni < W and 0 <= nj < H):
                continue
            if blk[L, nj, ni] and not tgt[L, nj, ni]:
                continue
            if di and dj and (blk[L, j, ni] or blk[L, nj, i]) and not tgt[L, nj, ni]:
                continue
            step = RES * (1.4142 if di and dj else 1.0) * LCOST[L]
            if d != -1 and d != k:
                step += 0.35
            ns = (L, nj, ni, k)
            ng = gc + step
            if ng < g.get(ns, 1e9):
                g[ns] = ng; prev[ns] = s
                heapq.heappush(openh, (ng + heur(nj, ni), ng, ns))
        if not vf[j, i] or tgt[:, j, i].any():
            for NL in layers_ok:
                if NL == L or blk[NL, j, i] and not tgt[NL, j, i]:
                    continue
                if vf[j, i]:
                    continue
                ns = (NL, j, i, -1)
                ng = gc + via_cost
                if ng < g.get(ns, 1e9):
                    g[ns] = ng; prev[ns] = s
                    heapq.heappush(openh, (ng + heur(j, i), ng, ns))
    if best is None:
        return None
    path = []
    s = best
    while s in prev:
        path.append((s[0], s[2] + i0, s[1] + j0)); s = prev[s]
    path.append((s[0], s[2] + i0, s[1] + j0))
    return path[::-1]


def path_to_items(G, path):
    """returns list of ('seg', L, (x,y),(x,y)) and ('via', (x,y))"""
    items = []
    run = [path[0]]
    for c in path[1:]:
        if c[0] != run[-1][0]:
            items += _segs(G, run)
            items.append(('via', G.p2(c[1], c[2])))
            run = [c]
        else:
            run.append(c)
    items += _segs(G, run)
    return items


def _segs(G, run):
    out = []
    if len(run) < 2:
        return out
    pts = [run[0]]
    for k in range(1, len(run) - 1):
        a, b, c = run[k - 1], run[k], run[k + 1]
        if (b[1] - a[1], b[2] - a[2]) != (c[1] - b[1], c[2] - b[2]):
            pts.append(b)
    pts.append(run[-1])
    for a, b in zip(pts, pts[1:]):
        out.append(('seg', a[0], G.p2(a[1], a[2]), G.p2(b[1], b[2])))
    return out
