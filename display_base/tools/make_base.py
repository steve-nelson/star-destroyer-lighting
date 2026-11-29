# NOTE: the cut files supplied are written by export_closed.py (closed outlines), which reads the geometry below.
"""Cut files for a Star Destroyer display base (600 mm model).
Writes SVG (mm units, red hairline cuts) and DXF R12 per material sheet,
plus a labelled PNG preview. All dimensions in mm."""
import math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'base_cut_files')

# ---------------- design parameters ----------------
L, W, R = 400, 240, 10          # base footprint, corner radius
WALL = 15                        # spacer frame wall width
BOLT_IN, BOLT_D = 12, 3.2        # M3 corner bolts
POLE_X, POLE_Y, POLE_D = 290, 120, 10.2   # 10 mm carbon tube, under the ventral dome; x=0 is the nose end
HULL_DISC = 70                   # reinforcing disc glued inside hull above the dome
SOCK = 40                        # pole socket block size
GRILLE_C, GRILLE_R = (150, 45), 15          # speaker grille centre / radius
WEDGE_X, WEDGE_Y = 25, 15        # wedge sits under the nose overhang
WEDGE_W, WEDGE_D, WEDGE_H = 90, 52, 45   # rev C: holds the 35 x 17 mm Pi + Display HAT Mini stack
WEDGE_TOPX = 26                  # front slope rises over 26 mm depth (60 degrees)
SLOT = (50, 48, 40, 12)          # cable slot under the back of the wedge x, y, w, h
USB = (25.0, 5)                  # pocket for the HUSB238 board: width of its USB-C edge + 0.5 mm (whole 5 mm layer)
GAP = 12                         # spacing between parts on a sheet

# ---------------- primitives ----------------
def rrect(x, y, w, h, r):
    p = []
    if r <= 0:
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        return [('line', *pts[i], *pts[(i + 1) % 4]) for i in range(4)]
    p += [('line', x + r, y, x + w - r, y), ('line', x + w, y + r, x + w, y + h - r),
          ('line', x + w - r, y + h, x + r, y + h), ('line', x, y + h - r, x, y + r)]
    p += [('arc', x + w - r, y + r, r, 270, 360), ('arc', x + w - r, y + h - r, r, 0, 90),
          ('arc', x + r, y + h - r, r, 90, 180), ('arc', x + r, y + r, r, 180, 270)]
    return p

def circ(cx, cy, d):
    return [('circle', cx, cy, d / 2)]

def poly(pts):
    return [('line', *pts[i], *pts[(i + 1) % len(pts)]) for i in range(len(pts))]

def bolts():
    out = []
    for bx in (BOLT_IN, L - BOLT_IN):
        for by in (BOLT_IN, W - BOLT_IN):
            out += circ(bx, by, BOLT_D)
    return out

def grille():
    out, s = [], 5.0
    cx, cy = GRILLE_C
    n = int(GRILLE_R // s)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = cx + i * s, cy + j * s
            if math.hypot(i * s, j * s) <= GRILLE_R - 1:
                out += circ(x, y, 3.0)
    return out

# ---------------- parts (local coords, origin bottom-left = front-left) ----------------
def top_plate():
    p = rrect(0, 0, L, W, R) + bolts() + circ(POLE_X, POLE_Y, POLE_D) + grille()
    p += rrect(*SLOT, 3)
    return p

def spacer(usb=False):
    p = rrect(0, 0, L, W, R) + bolts()
    ix, iy, iw, ih = WALL, WALL, L - 2 * WALL, W - 2 * WALL
    if not usb:
        p += rrect(ix, iy, iw, ih, 5)
        return p
    # inner cutout joined to a notch through the rear wall (y = W side)
    nx0, nx1 = L / 2 - USB[0] / 2, L / 2 + USB[0] / 2
    r = 5
    top = iy + ih
    p += [('line', ix + r, iy, ix + iw - r, iy), ('line', ix + iw, iy + r, ix + iw, top - r),
          ('line', ix, top - r, ix, iy + r),
          ('arc', ix + iw - r, iy + r, r, 270, 360), ('arc', ix + iw - r, top - r, r, 0, 90),
          ('arc', ix + r, top - r, r, 90, 180), ('arc', ix + r, iy + r, r, 180, 270),
          ('line', ix + iw - r, top, nx1, top), ('line', nx0, top, ix + r, top)]
    # notch replaces the outer rear edge segment between nx0..nx1
    p = [e for e in p if not (e[0] == 'line' and e[2] == W and e[4] == W)]
    p += [('line', L - R, W, nx1, W), ('line', nx0, W, R, W),
          ('line', nx0, top, nx0, W), ('line', nx1, top, nx1, W)]
    return p

def bottom_plate():
    return rrect(0, 0, L, W, R) + bolts()

def socket_block():
    return rrect(0, 0, SOCK, SOCK, 2) + circ(SOCK / 2, SOCK / 2, POLE_D)

def hull_disc():
    return circ(0, 0, HULL_DISC) + circ(0, 0, POLE_D)

def wedge_side():  # profile: depth along x, height along y
    return poly([(0, 0), (WEDGE_D, 0), (WEDGE_D, WEDGE_H), (WEDGE_TOPX, WEDGE_H)])

def slope_len():
    return math.hypot(WEDGE_TOPX, WEDGE_H)

T3 = 3.0                         # 3 mm sheet thickness

def wedge_angle():               # front slope angle from horizontal, degrees
    return math.degrees(math.atan2(WEDGE_H, WEDGE_TOPX))

def front_len():                 # smoked front runs from base up to the TOP of the top panel
    return round((WEDGE_H + T3) / math.sin(math.radians(wedge_angle())), 1)

def top_front_x():               # where the slope's inner face crosses the top panel's upper face
    return WEDGE_TOPX * (WEDGE_H + T3) / WEDGE_H

def top_depth():                 # top panel covers the sides and the back panel
    return round(WEDGE_D + T3 - top_front_x(), 1)

def wedge_front():
    return rrect(0, 0, WEDGE_W, front_len(), 0)

def wedge_back():
    return rrect(0, 0, WEDGE_W, WEDGE_H, 0)   # same height as the sides; top panel sits on both

def wedge_top():
    return rrect(0, 0, WEDGE_W, top_depth(), 0)

# ---------------- sheet layout ----------------
def bbox(prims):
    xs, ys = [], []
    for e in prims:
        if e[0] == 'line':
            xs += [e[1], e[3]]; ys += [e[2], e[4]]
        else:
            xs += [e[1] - e[3], e[1] + e[3]]; ys += [e[2] - e[3], e[2] + e[3]]
    return min(xs), min(ys), max(xs), max(ys)

def move(prims, dx, dy):
    out = []
    for e in prims:
        if e[0] == 'line':
            out.append(('line', e[1] + dx, e[2] + dy, e[3] + dx, e[4] + dy))
        else:
            out.append((e[0], e[1] + dx, e[2] + dy, *e[3:]))
    return out

def layout(parts, cols):
    """parts: list of (label, prims). Simple row packing."""
    placed, x, y, rowh, col = [], GAP, GAP, 0, 0
    for label, pr in parts:
        x0, y0, x1, y1 = bbox(pr)
        w, h = x1 - x0, y1 - y0
        if col == cols:
            x, y, rowh, col = GAP, y + rowh + GAP, 0, 0
        placed.append((label, move(pr, x - x0, y - y0), (x, y, w, h)))
        x += w + GAP; rowh = max(rowh, h); col += 1
    allp = [e for _, pr, _ in placed for e in pr]
    _, _, X1, Y1 = bbox(allp)
    return placed, X1 + GAP, Y1 + GAP

# ---------------- writers ----------------
def write_svg(path, placed, SW, SH):
    f = lambda v: f"{v:.3f}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(SW)}mm" height="{f(SH)}mm" '
           f'viewBox="0 0 {f(SW)} {f(SH)}">',
           '<g fill="none" stroke="#ff0000" stroke-width="0.01">']
    for _, pr, _ in placed:
        for e in pr:
            if e[0] == 'line':
                out.append(f'<line x1="{f(e[1])}" y1="{f(SH-e[2])}" x2="{f(e[3])}" y2="{f(SH-e[4])}"/>')
            elif e[0] == 'circle':
                out.append(f'<circle cx="{f(e[1])}" cy="{f(SH-e[2])}" r="{f(e[3])}"/>')
            else:
                cx, cy, r, a0, a1 = e[1:]
                sx, sy = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
                ex, ey = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
                out.append(f'<path d="M {f(sx)} {f(SH-sy)} A {f(r)} {f(r)} 0 0 0 {f(ex)} {f(SH-ey)}"/>')
    out += ['</g>', '</svg>']
    open(path, 'w').write('\n'.join(out))

def write_dxf(path, placed):
    o = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC',
         '0', 'SECTION', '2', 'ENTITIES']
    for _, pr, _ in placed:
        for e in pr:
            if e[0] == 'line':
                o += ['0', 'LINE', '8', 'CUT', '10', f'{e[1]:.4f}', '20', f'{e[2]:.4f}', '30', '0',
                      '11', f'{e[3]:.4f}', '21', f'{e[4]:.4f}', '31', '0']
            elif e[0] == 'circle':
                o += ['0', 'CIRCLE', '8', 'CUT', '10', f'{e[1]:.4f}', '20', f'{e[2]:.4f}', '30', '0',
                      '40', f'{e[3]:.4f}']
            else:
                o += ['0', 'ARC', '8', 'CUT', '10', f'{e[1]:.4f}', '20', f'{e[2]:.4f}', '30', '0',
                      '40', f'{e[3]:.4f}', '50', f'{e[4]:.4f}', '51', f'{e[5]:.4f}']
    o += ['0', 'ENDSEC', '0', 'EOF']
    open(path, 'w').write('\n'.join(o) + '\n')

def preview(path, title, placed, SW, SH):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Circle
    fig, ax = plt.subplots(figsize=(10, 10 * SH / SW + 0.6))
    for label, pr, (x, y, w, h) in placed:
        for e in pr:
            if e[0] == 'line':
                ax.plot([e[1], e[3]], [e[2], e[4]], color='#c00', lw=0.6)
            elif e[0] == 'circle':
                ax.add_patch(Circle((e[1], e[2]), e[3], fill=False, ec='#c00', lw=0.6))
            else:
                ax.add_patch(Arc((e[1], e[2]), 2 * e[3], 2 * e[3], theta1=e[4], theta2=e[5], ec='#c00', lw=0.6))
        ax.text(x + w / 2, y + h / 2, label, ha='center', va='center', fontsize=7, color='#225')
    ax.set_xlim(0, SW); ax.set_ylim(0, SH); ax.set_aspect('equal')
    ax.set_title(f"{title}  —  sheet {SW:.0f} x {SH:.0f} mm", fontsize=10)
    ax.tick_params(labelsize=7)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

SHEETS = {
    '5mm_black_acrylic': ([('TOP PLATE', top_plate()), ('SPACER 1', spacer()),
                           ('SPACER 2 (USB-C pocket)', spacer(usb=True)), ('SPACER 3', spacer()),
                           ('POLE BLOCK 1', socket_block()), ('POLE BLOCK 2', socket_block())], 2),
    '3mm_black_acrylic': ([('BOTTOM PLATE', bottom_plate()), ('WEDGE SIDE L', wedge_side()),
                           ('WEDGE SIDE R', wedge_side()), ('WEDGE BACK', wedge_back()),
                           ('WEDGE TOP', wedge_top()), ('HULL DISC', hull_disc())], 6),
    '3mm_smoked_acrylic': ([('WEDGE FRONT', wedge_front())], 1),
}

if __name__ == '__main__':
    for name, (parts, cols) in SHEETS.items():
        placed, SW, SH = layout(parts, cols)
        write_svg(os.path.join(OUT, f'{name}.svg'), placed, SW, SH)
        write_dxf(os.path.join(OUT, f'{name}.dxf'), placed)
        preview(os.path.join(OUT, f'preview_{name}.png'), name.replace('_', ' '), placed, SW, SH)
        print(name, f'{SW:.0f} x {SH:.0f} mm', len(parts), 'parts')
    print('wedge front', front_len(), 'top depth', top_depth(), 'angle', round(wedge_angle(), 1))
