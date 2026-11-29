"""Exploded views of the acrylic display base (rev C). Writes PNGs into ../docs/img/.
Oblique projection: x (length) runs left to right true size, depth (y) recedes up and to the right,
z is up. Painter's order: everything is drawn from the bottom layer upwards."""
import os, sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Polygon, Circle, Ellipse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_base as mb

OUT = os.path.join(HERE, '..', 'docs', 'img')
os.makedirs(OUT, exist_ok=True)
plt.rcParams['font.family'] = 'DejaVu Sans'

KX, KY = 0.42, 0.30                      # depth recession
BLACK_TOP, BLACK_FRONT, BLACK_SIDE = '#3a3d42', '#1c1d20', '#2a2c30'
GLOSS_TOP = '#23262c'
EDGE = '#8a9099'


def P(x, y, z):
    return (x + KX * y, z + KY * y)


def rrect_pts(x, y, w, h, r, n=8):
    pts = []
    corners = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]
    for cx, cy, a0 in corners:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts                                   # counter-clockwise


def circle_pts(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def face(ax, loops, z, fc, ec=EDGE, lw=0.5, alpha=1.0, zo=1):
    """Horizontal face at height z; first loop is the outline, the rest are holes."""
    verts, codes = [], []
    for i, loop in enumerate(loops):
        lp = loop if i == 0 else loop[::-1]
        pts = [P(x, y, z) for x, y in lp]
        verts += pts + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=zo))


def walls(ax, loop, z0, z1, fc_front, fc_side, outward=True, ec=EDGE, alpha=1.0, zo=1):
    """Vertical walls along a loop. Draws only the faces turned towards the viewer."""
    n = len(loop)
    quads = []
    for i in range(n):
        (x0, y0), (x1, y1) = loop[i], loop[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        nx, ny = dy, -dx                         # outward normal for a CCW loop
        if not outward:
            nx, ny = -nx, -ny
        # viewer looks along +y and -x (sees faces with normal -y or +x)
        vis = (-ny * 1.0 + nx * 0.6)
        if vis <= 1e-9:
            continue
        depth = (y0 + y1) / 2 - (x0 + x1) / 2 * 0.01
        col = fc_front if abs(ny) >= abs(nx) else fc_side
        quads.append((depth, [P(x0, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y0, z1)], col))
    for _, q, col in sorted(quads, key=lambda t: -t[0]):
        ax.add_patch(Polygon(q, closed=True, fc=col, ec=col, lw=0.3, alpha=alpha, zorder=zo))


def slab(ax, outline, holes, z, t, top=BLACK_TOP, inner=(), alpha=1.0, zo=1, edge=EDGE):
    """Extruded plate/frame. inner = hole loops whose walls should show (frame openings)."""
    for loop in inner:
        walls(ax, loop, z, z + t, BLACK_FRONT, BLACK_SIDE, outward=False, alpha=alpha, zo=zo)
    walls(ax, outline, z, z + t, BLACK_FRONT, BLACK_SIDE, outward=True, alpha=alpha, zo=zo)
    face(ax, [outline] + list(holes), z + t, top, ec=edge, alpha=alpha, zo=zo)


def box(ax, x, y, z, w, d, h, top, front, side, alpha=1.0, zo=2, ec='#222'):
    lp = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
    walls(ax, lp, z, z + h, front, side, outward=True, alpha=alpha, zo=zo)
    face(ax, [lp], z + h, top, ec=ec, alpha=alpha, zo=zo)


def tag(ax, n, xy, txy, zo=50):
    ax.annotate('', xy, txy, arrowprops=dict(arrowstyle='-', color='#444', lw=0.6), zorder=zo)
    ax.add_patch(Circle(txy, 7.5, fc='#c9a227', ec='#6b5410', lw=0.8, zorder=zo + 1))
    ax.text(*txy, str(n), ha='center', va='center', fontsize=8.5, weight='bold', color='#111', zorder=zo + 2)


def arrow_down(ax, x, y, z_from, z_to, zo=40):
    ax.annotate('', P(x, y, z_to), P(x, y, z_from),
                arrowprops=dict(arrowstyle='-|>', color='#2e7d32', lw=1.2, mutation_scale=10), zorder=zo)


# ------------------------------------------------------------------ geometry (rev C)
L, W, R, WALL = mb.L, mb.W, mb.R, mb.WALL
OUTER = rrect_pts(0, 0, L, W, R)
INNER = rrect_pts(WALL, WALL, L - 2 * WALL, W - 2 * WALL, 5)
BOLTS = [(bx, by) for bx in (mb.BOLT_IN, L - mb.BOLT_IN) for by in (mb.BOLT_IN, W - mb.BOLT_IN)]
BOLT_HOLES = [circle_pts(x, y, mb.BOLT_D / 2, 12) for x, y in BOLTS]
POLE = (mb.POLE_X, mb.POLE_Y)
SX, SY, SW, SH = mb.SLOT
GX, GY = mb.GRILLE_C


def grille_holes():
    out, s = [], 5.0
    n = int(mb.GRILLE_R // s)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if math.hypot(i * s, j * s) <= mb.GRILLE_R - 1:
                out.append(circle_pts(GX + i * s, GY + j * s, 1.5, 8))
    return out


def spacer2_inner():
    """Inner opening of spacer 2 including the pocket through the rear wall."""
    pw = mb.USB[0]
    x0, x1 = L / 2 - pw / 2, L / 2 + pw / 2
    pts = []
    for p in INNER:
        pts.append(p)
    # splice a rectangular bite into the rear (max y) edge
    top = W - WALL
    out = []
    inserted = False
    for i, (x, y) in enumerate(pts):
        out.append((x, y))
        nx, ny = pts[(i + 1) % len(pts)]
        if not inserted and abs(y - top) < 1e-6 and abs(ny - top) < 1e-6 and x > x1 and nx < x0:
            out += [(x1, top), (x1, W - 0.01), (x0, W - 0.01), (x0, top)]
            inserted = True
    return out


def draw_base(ax, gap, show_tags=True):
    T3, T5 = 3, 5
    z = 0
    zs = {}
    # bottom plate
    zs['bottom'] = z
    slab(ax, OUTER, BOLT_HOLES, z, T3)
    z += T3 + gap
    # spacers
    for name in ('sp1', 'sp2', 'sp3'):
        zs[name] = z
        inner = spacer2_inner() if name == 'sp2' else INNER
        slab(ax, OUTER, [inner] + BOLT_HOLES, z, T5, inner=[inner])
        z += T5 + gap * (0.55 if name == 'sp3' else 1)
    # HUSB238 board pulled out behind the pocket (shown ghosted, it is at the rear)
    zb = zs['sp2']
    box(ax, L / 2 - 12.25, W + 18, zb + 0.2, 24.5, 20.2, 4.6, '#1e88e5', '#1565c0', '#0d47a1', alpha=0.95, zo=3)
    # pole blocks + speaker, under the top plate
    zpb = z
    box(ax, POLE[0] - 20, POLE[1] - 20, zpb, 40, 40, 5, '#45484f', BLACK_FRONT, BLACK_SIDE, zo=4)
    box(ax, POLE[0] - 20, POLE[1] - 20, zpb + 5, 40, 40, 5, '#45484f', BLACK_FRONT, BLACK_SIDE, zo=4)
    face(ax, [circle_pts(POLE[0], POLE[1], 5.1)], zpb + 10.01, '#0d0d0d', zo=4)
    spk = rrect_pts(GX - 15, GY - 10, 30, 20, 9.5, 6)
    walls(ax, spk, zpb + 2, zpb + 7, '#7b1fa2', '#6a1b9a', zo=4)
    face(ax, [spk], zpb + 7, '#ab47bc', ec='#4a148c', zo=4)
    z = zpb + 10 + 50
    # top plate (gloss)
    zs['top'] = z
    holes = BOLT_HOLES + [circle_pts(POLE[0], POLE[1], mb.POLE_D / 2)] + grille_holes() + \
            [rrect_pts(SX, SY, SW, SH, 3, 4)]
    slab(ax, OUTER, holes, z, T5, top=GLOSS_TOP, zo=5, edge='#b0b6bf')
    ztop = z + T5
    return zs, ztop, zpb


def draw_wedge_solid(ax, x0, y0, z0, alpha=1.0, zo=8, smoked_alpha=0.75):
    """The assembled wedge sitting on the plate at (x0, y0)."""
    D, H, TX, T, Wd = mb.WEDGE_D, mb.WEDGE_H, mb.WEDGE_TOPX, mb.T3, mb.WEDGE_W
    # side profile (x = along the base length is the wedge width; y = depth)
    # right side face (visible): polygon in the plane x = x0 + Wd
    xr = x0 + Wd
    prof = [(y0, 0), (y0 + D + T, 0), (y0 + D + T, H + T), (y0 + TX * (H + T) / H, H + T)]
    ax.add_patch(Polygon([P(xr, yy, z0 + zz) for yy, zz in prof], closed=True, fc=BLACK_SIDE, ec=EDGE, lw=0.5, alpha=alpha, zorder=zo))
    # top
    tfx = TX * (H + T) / H
    top = [(x0, y0 + tfx), (xr, y0 + tfx), (xr, y0 + D + T), (x0, y0 + D + T)]
    face(ax, [top], z0 + H + T, BLACK_TOP, alpha=alpha, zo=zo)
    # smoked sloped front
    front = [P(x0, y0, z0), P(xr, y0, z0), P(xr, y0 + tfx, z0 + H + T), P(x0, y0 + tfx, z0 + H + T)]
    ax.add_patch(Polygon(front, closed=True, fc='#3d4552', ec='#9aa3ad', lw=0.6, alpha=smoked_alpha, zorder=zo + 1))
    # screen glow behind the smoked front
    s0, s1 = 0.30, 0.82
    cx0, cx1 = x0 + 16, xr - 16
    scr = [P(cx0, y0 + tfx * s0, z0 + (H + T) * s0), P(cx1, y0 + tfx * s0, z0 + (H + T) * s0),
           P(cx1, y0 + tfx * s1, z0 + (H + T) * s1), P(cx0, y0 + tfx * s1, z0 + (H + T) * s1)]
    ax.add_patch(Polygon(scr, closed=True, fc='#c9a227', ec='none', alpha=0.35, zorder=zo + 2))
    return xr


def base_exploded():
    fig, ax = plt.subplots(figsize=(11.5, 10.5))
    gap = 34
    zs, ztop, zpb = draw_base(ax, gap)
    # wedge, lifted above its position
    wx, wy = mb.WEDGE_X, mb.WEDGE_Y
    zw = ztop + 40
    draw_wedge_solid(ax, wx, wy, zw)
    arrow_down(ax, wx + mb.WEDGE_W / 2, wy + 45, zw - 3, ztop + 4)
    # wedge footprint on the plate
    fp = [(wx, wy), (wx + mb.WEDGE_W, wy), (wx + mb.WEDGE_W, wy + mb.WEDGE_D + mb.T3), (wx, wy + mb.WEDGE_D + mb.T3)]
    face(ax, [fp], ztop + 0.02, 'none', ec='#2e7d32', lw=0.9, zo=6)
    # carbon pole
    px, py = POLE
    ax.plot(*zip(P(px, py, ztop + 2), P(px, py, ztop + 150)), color='#111', lw=4.5, solid_capstyle='butt', zorder=9)
    ax.plot(*zip(P(px, py, ztop + 2), P(px, py, ztop + 150)), color='#555', lw=1.0, zorder=9)
    ax.plot(*zip(P(px, py, zs['bottom'] + 3), P(px, py, ztop)), color='#111', lw=1.0, ls=(0, (4, 3)), zorder=9)
    # bolts (axes) at the four corners
    for bx, by in BOLTS:
        ax.plot(*zip(P(bx, by, ztop + 22), P(bx, by, zs['bottom'] - 18)), color='#777', lw=0.7, ls=(0, (2, 3)), zorder=10)
        hx, hy = P(bx, by, ztop + 22)
        ax.add_patch(Ellipse((hx, hy), 9, 4.2, fc='#111', ec='#666', lw=0.6, zorder=11))
        nx_, ny_ = P(bx, by, zs['bottom'] - 18)
        ax.add_patch(Polygon([(nx_ - 4.2, ny_ - 1.6), (nx_ + 4.2, ny_ - 1.6), (nx_ + 4.2, ny_ + 1.6), (nx_ - 4.2, ny_ + 1.6)],
                             fc='#888', ec='#444', lw=0.5, zorder=11))
    # rubber feet
    for fx, fy in ((40, 40), (L - 40, 40), (40, W - 40), (L - 40, W - 40)):
        cx, cy = P(fx, fy, zs['bottom'] - 34)
        ax.add_patch(Ellipse((cx, cy), 14, 6, fc='#5d5d5d', ec='#222', lw=0.5, zorder=0))
    # tags
    T = lambda n, pt, off: tag(ax, n, pt, (pt[0] + off[0], pt[1] + off[1]))
    T(1, P(L, 40, zs['bottom'] + 1.5), (60, -10))
    T(2, P(L, 60, zs['sp1'] + 2.5), (60, -4))
    T(3, P(L, 80, zs['sp2'] + 2.5), (60, 2))
    T(4, P(L, 100, zs['sp3'] + 2.5), (60, 8))
    T(5, P(px + 20, py - 20, zpb + 6), (110, -6))
    T(6, P(GX, GY - 10, zpb + 4), (-60, -38))
    T(7, P(L, 120, ztop - 2.5), (60, 10))
    T(8, P(wx + mb.WEDGE_W, wy + 20, zw + 20), (95, 25))
    T(9, P(px, py, ztop + 110), (60, 10))
    T(10, P(L - mb.BOLT_IN, W - mb.BOLT_IN, ztop + 22), (40, 22))
    T(11, P(L / 2 + 12, W + 28, zs['sp2'] + 4), (70, 20))
    T(12, P(L - 40, 40, zs['bottom'] - 34), (45, -14))
    # orientation labels
    ax.text(*P(-8, 0, zs['bottom']), 'NOSE END', ha='right', va='center', fontsize=8, color='#666')
    ax.text(*P(L / 2, -12, zs['bottom'] - 6), 'FRONT (viewer side)', ha='center', va='top', fontsize=8, color='#666')
    ax.text(*P(L / 2 - 60, W + 30, zs['sp2'] + 2), 'REAR', ha='center', fontsize=8, color='#666')
    legend = ['1  Bottom plate (3 mm)', '2  Spacer 1 (5 mm)', '3  Spacer 2 - rear pocket (5 mm)', '4  Spacer 3 (5 mm)',
              '5  Pole blocks x2 - glued under the top plate', '6  Speaker - under the grille',
              '7  Top plate (5 mm gloss, gloss face up)', '8  Display wedge (built first, see wedge view)',
              '9  Carbon tube, stands on the bottom plate', '10 M3 x 30 bolts x4, nuts underneath',
              '11 HUSB238 USB-C board - slides into the pocket', '12 Rubber feet x4']
    ax.text(0.01, 0.99, 'Display base - exploded view (rev C)', transform=ax.transAxes, fontsize=13, weight='bold', va='top')
    ax.text(0.01, 0.955, '\n'.join(legend), transform=ax.transAxes, fontsize=8.2, va='top', family='DejaVu Sans Mono')
    ax.text(0.99, 0.005, 'Layer gaps exaggerated for clarity. Green outline = where the wedge is glued.',
            transform=ax.transAxes, fontsize=7.5, ha='right', color='#555')
    ax.set_aspect('equal'); ax.axis('off'); ax.autoscale_view()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    ax.set_xlim(x0 - 10, x1 + 20); ax.set_ylim(y0 - 10, y1 + 120)
    fig.savefig(os.path.join(OUT, 'exploded_base.png'), dpi=170, bbox_inches='tight')
    plt.close(fig)


def wedge_exploded():
    """Wedge parts pulled apart. Seen from the nose end: the side profile is true shape,
    the sloped smoked front is on the right, the back hatch on the left."""
    D, H, TX, T, Wd = mb.WEDGE_D, mb.WEDGE_H, mb.WEDGE_TOPX, mb.T3, mb.WEDGE_W
    fig, ax = plt.subplots(figsize=(11, 7.6))
    S = 2.6
    KX2, KY2 = 0.55, 0.38

    def Q(x, y, z):                       # x = across the wedge (receding), y = depth (0 = front), z = up
        u = (D + T - y)                   # front on the right
        return ((u + KX2 * x) * S, (z + KY2 * x) * S)

    def poly(pts3, fc, ec=EDGE, alpha=1.0, zo=2, lw=0.6):
        ax.add_patch(Polygon([Q(*p) for p in pts3], closed=True, fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=zo))

    def prism(face_pts, off, fc_face, fc_edge, zo, alpha=1.0, ec=EDGE):
        """face_pts: the face nearest the viewer; off: thickness vector away from the viewer."""
        back = [(x + off[0], y + off[1], z + off[2]) for x, y, z in face_pts]
        poly(back, fc_edge, ec=ec, alpha=alpha, zo=zo)
        n = len(face_pts)
        for i in range(n):
            a, b = face_pts[i], face_pts[(i + 1) % n]
            poly([a, b, back[(i + 1) % n], back[i]], fc_edge, ec=ec, alpha=alpha, zo=zo + 0.01)
        poly(face_pts, fc_face, ec=ec, alpha=alpha, zo=zo + 0.02)

    ex = 22
    prof = [(0, 0), (D, 0), (D, H), (TX, H)]                       # (y, z) side profile
    tfx = TX * (H + T) / H
    # far side C (x = Wd - T, pushed away)
    xc = Wd - T + ex
    prism([(xc, y, z) for y, z in prof], (T, 0, 0), '#3b3f46', BLACK_FRONT, 1)
    # back panel E (pulled left = towards larger y)
    yb = D + ex
    prism([(0, yb + T, 0), (Wd, yb + T, 0), (Wd, yb + T, H), (0, yb + T, H)], (0, -T, 0), BLACK_FRONT, BLACK_SIDE, 2)
    for mx in (14, Wd - 14):
        c = Q(mx, yb + T, H * 0.55)
        ax.add_patch(Circle(c, 6, fc='#c0c0c0', ec='#555', lw=0.6, zorder=2.5))
    # top panel D (lifted)
    tz = H + ex
    prism([(0, tfx, tz + T), (0, D + T, tz + T), (Wd, D + T, tz + T), (Wd, tfx, tz + T)], (0, 0, -T), BLACK_TOP, BLACK_FRONT, 3)
    # near side B (x = 0, pulled towards the viewer)
    xb = -ex
    prism([(xb, y, z) for y, z in prof], (T, 0, 0), '#4a4f57', BLACK_FRONT, 4)
    # smoked front A (pulled forward = smaller y)
    fy = -ex
    ang = math.atan2(H, TX)
    fl = (H + T) / math.sin(ang)
    u = (math.cos(ang), math.sin(ang))
    p0 = (fy, 0); p1 = (fy + u[0] * fl, u[1] * fl)
    nrm = (-u[1] * T, u[0] * T)
    front = [(0, p0[0], p0[1]), (0, p1[0], p1[1]), (Wd, p1[0], p1[1]), (Wd, p0[0], p0[1])]
    prism(front, (0, -nrm[0], -nrm[1]), '#59636f', '#3d4552', 5, alpha=0.78, ec='#9aa3ad')
    # bevel on the bottom edge
    ax.plot(*zip(Q(0, fy, 0), Q(Wd, fy, 0)), color='#e0a800', lw=2.6, zorder=6)
    # the top plate underneath, with the glue footprint and the cable slot
    zb = -16
    poly([(-30, -ex - 30, zb), (Wd + 40, -ex - 30, zb), (Wd + 40, D + ex + 20, zb), (-30, D + ex + 20, zb)], '#26292e', ec='#666', zo=0)
    poly([(0, 0, zb), (Wd, 0, zb), (Wd, D + T, zb), (0, D + T, zb)], 'none', ec='#2e7d32', zo=0.5, lw=1.2)
    sx, sy, sw, sh = mb.SLOT
    lx0, ly0 = sx - mb.WEDGE_X, sy - mb.WEDGE_Y
    poly([(lx0, ly0, zb), (lx0 + sw, ly0, zb), (lx0 + sw, ly0 + sh, zb), (lx0, ly0 + sh, zb)], '#000', ec='#2e7d32', zo=0.6)

    def t(n, p3, off):
        q = Q(*p3); tag(ax, n, q, (q[0] + off[0], q[1] + off[1]))
    t('A', (Wd * 0.5, fy + 10, 25), (150, 40))
    t('B', (xb, D * 0.55, H * 0.45), (-230, 10))
    t('C', (xc + T, D * 0.5, H * 0.8), (60, 110))
    t('D', (Wd * 0.5, (tfx + D) / 2, tz + T), (-40, 85))
    t('E', (Wd * 0.5, yb + T, H * 0.85), (-120, 40))
    t('F', (Wd * 0.3, fy, 0), (120, -55))
    t('G', (lx0 + sw / 2, ly0 + sh / 2, zb), (40, -150))
    ax.text(*Q(0, D + ex + 20, zb - 6), 'BACK (hatch side)', fontsize=8, color='#666', ha='left', va='top')
    ax.text(*Q(0, -ex - 30, zb - 6), 'FRONT (screen side)', fontsize=8, color='#666', ha='right', va='top')
    legend = ['A  Front - 3 mm smoked, 90 x 55.4 (keep the film on)',
              'B  Side - 3 mm black, 52 x 45 profile',
              'C  Side - 3 mm black, 52 x 45 profile',
              'D  Top - 3 mm black, 90 x 27.3',
              'E  Back - 3 mm black, 90 x 45: NOT glued, magnet hatch',
              'F  Front bottom edge: sand to a 30 degree bevel',
              'G  Cable slot in the top plate, inside the wedge footprint']
    ax.text(0.01, 0.99, 'Display wedge - exploded view', transform=ax.transAxes, fontsize=13, weight='bold', va='top')
    ax.text(0.01, 0.945, '\n'.join(legend), transform=ax.transAxes, fontsize=8.2, va='top', family='DejaVu Sans Mono')
    ax.text(0.99, 0.01, 'Seen from the nose end. The two sides sit INSIDE the front, top and back. Not to scale with the base view.',
            transform=ax.transAxes, fontsize=7.5, ha='right', color='#555')
    ax.set_aspect('equal'); ax.axis('off'); ax.autoscale_view()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    ax.set_xlim(x0 - 170, x1 + 170); ax.set_ylim(y0 - 90, y1 + 190)
    fig.savefig(os.path.join(OUT, 'exploded_wedge.png'), dpi=170, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    base_exploded()
    wedge_exploded()
    print('written exploded_base.png and exploded_wedge.png')
