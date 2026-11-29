"""Dimensioned drawing set (PDF) for the display base. Imports geometry from make_base."""
import math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Arc, Circle, Polygon, FancyBboxPatch, Rectangle
import make_base as mb

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'Display_Base_Drawings.pdf')
CUT, DIM, NOTE, HID = '#c00000', '#1f3a93', '#333333', '#888888'
FS = 7.5

def draw(ax, prims, color=CUT, lw=0.9):
    for e in prims:
        if e[0] == 'line':
            ax.plot([e[1], e[3]], [e[2], e[4]], color=color, lw=lw, solid_capstyle='round')
        elif e[0] == 'circle':
            ax.add_patch(Circle((e[1], e[2]), e[3], fill=False, ec=color, lw=lw))
        else:
            ax.add_patch(Arc((e[1], e[2]), 2 * e[3], 2 * e[3], theta1=e[4], theta2=e[5], ec=color, lw=lw))

def hdim(ax, x1, x2, y, ext_from=None, text=None):
    """horizontal dimension at height y; extension lines drop to ext_from"""
    if ext_from is not None:
        for x in (x1, x2):
            ax.plot([x, x], [ext_from, y], color=DIM, lw=0.4)
    ax.annotate('', (x1, y), (x2, y), arrowprops=dict(arrowstyle='<|-|>', color=DIM, lw=0.6,
                                                         shrinkA=0, shrinkB=0, mutation_scale=7))
    t = text or f'{abs(x2 - x1):g}'
    ax.text((x1 + x2) / 2, y, t, ha='center', va='bottom', fontsize=FS, color=DIM,
            bbox=dict(fc='white', ec='none', pad=0.6))

def vdim(ax, y1, y2, x, ext_from=None, text=None):
    if ext_from is not None:
        for y in (y1, y2):
            ax.plot([ext_from, x], [y, y], color=DIM, lw=0.4)
    ax.annotate('', (x, y1), (x, y2), arrowprops=dict(arrowstyle='<|-|>', color=DIM, lw=0.6,
                                                         shrinkA=0, shrinkB=0, mutation_scale=7))
    t = text or f'{abs(y2 - y1):g}'
    ax.text(x, (y1 + y2) / 2, t, ha='center', va='center', fontsize=FS, color=DIM, rotation=90,
            bbox=dict(fc='white', ec='none', pad=0.6))

def label(ax, x, y, tx, ty, text, ha='left'):
    ax.annotate(text, (x, y), (tx, ty), fontsize=FS, color=NOTE, ha=ha, va='center',
                arrowprops=dict(arrowstyle='-', color=NOTE, lw=0.4))

def page(pdf, title, subtitle, draw_fn, xlim, ylim):
    fig = plt.figure(figsize=(11.69, 8.27))           # A4 landscape
    ax = fig.add_axes([0.04, 0.08, 0.92, 0.80])
    draw_fn(ax)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.axis('off')
    fig.text(0.04, 0.95, title, fontsize=15, weight='bold')
    fig.text(0.04, 0.915, subtitle, fontsize=9, color=NOTE)
    fig.text(0.96, 0.03, 'All dimensions in mm  |  NOT TO SCALE when printed - cut from the SVG/DXF files',
             fontsize=7.5, color=NOTE, ha='right')
    # title block
    fig.text(0.04, 0.03, 'Star Destroyer display base  |  Drawing set rev C', fontsize=7.5, color=NOTE)
    pdf.savefig(fig); plt.close(fig)

L, W = mb.L, mb.W

# ---------------- page 1: top plate ----------------
def p_top(ax):
    draw(ax, mb.top_plate())
    wx, wy = mb.WEDGE_X, mb.WEDGE_Y
    ax.add_patch(Rectangle((wx, wy), mb.WEDGE_W, mb.WEDGE_D + mb.T3, fill=False, ec=HID, lw=0.7, ls='--'))
    ax.text(wx + mb.WEDGE_W / 2, wy + mb.WEDGE_D + 8, 'display wedge footprint\n(glued on, not cut)',
            fontsize=FS - 0.5, color=HID, ha='center')
    hdim(ax, 0, L, -28, ext_from=0)
    vdim(ax, 0, W, L + 28, ext_from=L)
    # bolt holes
    hdim(ax, 0, mb.BOLT_IN, -12, ext_from=0)
    vdim(ax, 0, mb.BOLT_IN, -12, ext_from=0)
    label(ax, L - mb.BOLT_IN, W - mb.BOLT_IN, L - 175, W + 22, '4 x Ø3.2 holes, 12 in from each edge')
    label(ax, L - 3, W - 3, L - 40, W + 40, 'R10 corners (all)')
    # pole
    px, py = mb.POLE_X, mb.POLE_Y
    hdim(ax, 0, px, W + 12, ext_from=W, text=f'{px:g} to pole centre')
    vdim(ax, 0, py, L + 12, ext_from=px, text=f'{py:g}')
    label(ax, px + 5, py + 4, px + 40, py + 40, f'Ø{mb.POLE_D:g} pole hole\n(under model dome)')
    # slot
    sx, sy, sw, sh = mb.SLOT
    hdim(ax, sx, sx + sw, sy + sh + 4, text=f'{sw:g}')
    label(ax, sx + sw, sy + 4, sx + sw + 10, sy - 18, f'cable slot {sw:g} x {sh:g}, R3\nlower-left corner at ({sx:g}, {sy:g})')
    # grille
    gx, gy = mb.GRILLE_C
    label(ax, gx + 12, gy + 10, gx + 40, gy + 60, f'speaker grille: Ø3 holes, 5 pitch,\nwithin Ø{2*mb.GRILLE_R:g} circle, centred ({gx:g}, {gy:g})')
    ax.text(5, W / 2, 'NOSE END', rotation=90, fontsize=FS, color=HID, va='center')
    ax.text(L - 5, W / 2, 'TAIL END', rotation=90, fontsize=FS, color=HID, va='center', ha='right')
    ax.text(L / 2, 6, 'FRONT (viewer side)', fontsize=FS, color=HID, ha='center')
    ax.text(L / 2, W - 10, 'REAR (USB-C)', fontsize=FS, color=HID, ha='center')

# ---------------- page 2: spacers ----------------
def p_spacer(ax):
    draw(ax, mb.spacer(usb=True))
    hdim(ax, 0, L, -28, ext_from=0)
    vdim(ax, 0, W, L + 28, ext_from=L)
    hdim(ax, 0, mb.WALL, mb.WALL + 25, text='15')
    vdim(ax, 0, mb.WALL, 40, text='15')
    hdim(ax, mb.WALL, L - mb.WALL, mb.WALL + 12, text=f'{L - 2*mb.WALL:g}')
    vdim(ax, mb.WALL, W - mb.WALL, mb.WALL + 12, text=f'{W - 2*mb.WALL:g}')
    nx0 = L / 2 - mb.USB[0] / 2
    hdim(ax, nx0, nx0 + mb.USB[0], W + 14, ext_from=W, text=f'{mb.USB[0]:g}')
    label(ax, L / 2, W - 7, L / 2 + 40, W - 45, 'Pocket for the HUSB238 USB-C board,\nthrough the rear wall, centred on length.\nWidth = board\'s USB-C edge + 0.5\n(SPACER 2 ONLY)')
    label(ax, L - mb.WALL - 2, mb.WALL + 2, L - 90, mb.WALL + 40, 'inner corners R5')
    ax.text(L / 2, W / 2, 'SPACER FRAME  x3\n(5 mm black)\nSpacers 1 and 3: identical, no pocket\nSame Ø3.2 bolt holes as top plate',
            ha='center', va='center', fontsize=9, color=NOTE)

# ---------------- page 3: bottom, pole blocks, hull disc ----------------
def p_small(ax):
    draw(ax, mb.bottom_plate())
    hdim(ax, 0, L, -20, ext_from=0)
    vdim(ax, 0, W, -20, ext_from=0)
    ax.text(L / 2, W / 2, 'BOTTOM PLATE  x1 (3 mm black)\nOutline, R10 corners and Ø3.2 bolt holes\nidentical to the top plate',
            ha='center', va='center', fontsize=9, color=NOTE)
    ox = L + 50
    draw(ax, mb.move(mb.socket_block(), ox, W - mb.SOCK))
    hdim(ax, ox, ox + mb.SOCK, W - mb.SOCK - 12)
    vdim(ax, W - mb.SOCK, W, ox + mb.SOCK + 12)
    ax.text(ox + mb.SOCK / 2, W + 10, 'POLE BLOCK  x2 (5 mm black)', ha='center', fontsize=FS + 0.5, color=NOTE)
    ax.text(ox + mb.SOCK / 2, W - mb.SOCK - 30, f'Ø{mb.POLE_D:g} centred, R2 corners', ha='center', fontsize=FS, color=NOTE)
    cy = 60
    HD = mb.HULL_DISC
    draw(ax, mb.move(mb.hull_disc(), ox + HD / 2, cy))
    hdim(ax, ox, ox + HD, cy - HD / 2 - 8, ext_from=cy)
    ax.text(ox + HD / 2, cy + HD / 2 + 6, 'HULL DISC  x1 (3 mm black)', ha='center', fontsize=FS + 0.5, color=NOTE)
    ax.text(ox + HD / 2, cy - HD / 2 - 24, f'Ø{HD:g} with Ø{mb.POLE_D:g} centre hole\n(spans the 48.5 dome bowl, 10.75 bearing all round)', ha='center', fontsize=FS, color=NOTE)

# ---------------- page 4: wedge ----------------
def p_wedge(ax):
    D, H, TX, T = mb.WEDGE_D, mb.WEDGE_H, mb.WEDGE_TOPX, mb.T3
    ang = mb.wedge_angle()
    # side profile, large
    ox, oy = 0, 0
    draw(ax, mb.move(mb.wedge_side(), ox, oy), lw=1.1)
    hdim(ax, ox, ox + D, oy - 8, ext_from=oy)
    vdim(ax, oy, oy + H, ox + D + 8, ext_from=ox + D)
    hdim(ax, ox + TX, ox + D, oy + H + 6, ext_from=oy + H, text=f'{D - TX:g}')
    hdim(ax, ox, ox + TX, oy + H + 6, text=f'{TX:g}')
    ax.add_patch(Arc((ox, oy), 18, 18, theta1=0, theta2=ang, ec=DIM, lw=0.6))
    ax.text(ox + 11, oy + 3.5, f'{ang:.1f}°', fontsize=FS, color=DIM)
    ax.text(ox + D / 2 + 5, oy + H / 2 - 4, 'WEDGE SIDE\nx2 (3 mm black)', ha='center', fontsize=FS + 0.5, color=NOTE)
    ax.text(ox + D / 2, oy - 20, f'Sloped edge length {mb.slope_len():.1f}', ha='center', fontsize=FS, color=NOTE)

    # assembly section to the right
    ax_x = 85
    side = [(ax_x, 0), (ax_x + D, 0), (ax_x + D, H), (ax_x + TX, H)]
    ax.add_patch(Polygon(side, closed=True, fc='#dddddd', ec='#555555', lw=0.6))
    ax.add_patch(Rectangle((ax_x + D, 0), T, H, fc='#222222', ec='#222222'))           # back
    tfx = mb.top_front_x()
    ax.add_patch(Rectangle((ax_x + tfx, H), mb.top_depth(), T, fc='#222222', ec='#222222'))  # top
    u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    n = (-u[1], u[0])
    fl = mb.front_len()
    p0 = (ax_x, 0); p1 = (ax_x + u[0] * fl, u[1] * fl)
    front = [p0, p1, (p1[0] + n[0] * T, p1[1] + n[1] * T), (p0[0] + n[0] * T, p0[1] + n[1] * T)]
    ax.add_patch(Polygon(front, closed=True, fc='#6a6a78', ec='#444', lw=0.5))
    ax.plot([ax_x - 15, ax_x + D + 15], [0, 0], color='#000', lw=1.2)
    ax.text(ax_x + D + 15, -4, 'top plate of base', fontsize=FS, ha='right', color=NOTE)
    label(ax, ax_x + D + T / 2, H * 0.3, ax_x + D + 30, H * 0.3 - 4, f'BACK  90 x {H:g}\n(3 mm black, removable hatch)')
    label(ax, ax_x + tfx + mb.top_depth() / 2, H + T, ax_x + tfx + 12, H + 22, f'TOP  90 x {mb.top_depth():g}\n(3 mm black)')
    label(ax, (p0[0] + p1[0]) / 2 - 2, (p0[1] + p1[1]) / 2, ax_x - 30, H + 12, f'FRONT  90 x {fl:g}\n(3 mm smoked)', ha='left')
    # Pi Zero 2 W + Display HAT Mini stack: 35 tall along the slope, 17 thick, lowest edge 11 up the slope
    s0, SL, ST = 11, 35, 17
    q0 = (ax_x + n[0] * T + u[0] * s0, n[1] * T + u[1] * s0)
    m = (u[1], -u[0])          # inward normal (towards the back)
    stack = [q0, (q0[0] + u[0] * SL, q0[1] + u[1] * SL),
             (q0[0] + u[0] * SL + m[0] * ST, q0[1] + u[1] * SL + m[1] * ST), (q0[0] + m[0] * ST, q0[1] + m[1] * ST)]
    ax.add_patch(Polygon(stack, closed=True, fc='#2e7d32', ec='#1b5e20', lw=0.6, alpha=0.85))
    ax.text(sum(p[0] for p in stack) / 4, sum(p[1] for p in stack) / 4, 'Pi +\nHAT', ha='center', va='center', fontsize=FS - 0.5, color='white')
    label(ax, stack[2][0], stack[2][1], ax_x + D + 30, H + 2, 'Pi Zero 2 W + Display HAT Mini\nstack (35 x 17), screen against\nthe smoked front')
    ax.text(ax_x + D * 0.78, H * 0.18, 'side\n(behind)', ha='center', fontsize=FS - 0.5, color='#555')
    ax.text(ax_x + D / 2, -22, 'ASSEMBLY SECTION (side view)', ha='center', fontsize=FS + 0.5, color=NOTE, weight='bold')
    vdim(ax, 0, H + T, ax_x + D + T + 12, ext_from=ax_x + D + T, text=f'{H + T:g} overall')

    # flat panels below
    by = -75
    for i, (name, w, h, col) in enumerate([('FRONT x1 (3 mm smoked)', 90, fl, '#6a6a78'),
                                           (f'BACK x1 (3 mm black)', 90, H, CUT),
                                           (f'TOP x1 (3 mm black)', 90, mb.top_depth(), CUT)]):
        x0 = i * 105 - 5
        draw(ax, mb.move(mb.rrect(0, 0, w, h, 0), x0, by - h), color=CUT)
        hdim(ax, x0, x0 + w, by - h - 8)
        vdim(ax, by - h, by, x0 + w + 6)
        ax.text(x0 + w / 2, by + 5, name, ha='center', fontsize=FS, color=NOTE)
    ax.text(-5, by - 75,
            'ASSEMBLY: the two sides sit INSIDE the front, back and top panels (inner width 84 mm, outer width 90 mm).\n'
            f'The front panel bottom edge needs sanding to a {90 - ang:.1f}° bevel so it sits flat on the base - or ask the fabricator to line-bend the wedge instead.\n'
            'Glue front, sides and top with acrylic cement (e.g. Tensol 12). Leave the BACK panel unglued as a service hatch (two small magnets or tape) so you can reach the Pi.',
            fontsize=FS, color=NOTE, va='top')

# ---------------- page 5: stack ----------------
def p_stack(ax):
    layers = [('Bottom plate', 3, '#333333', '3 mm black'), ('Spacer 1', 5, '#111111', '5 mm black'),
              ('Spacer 2 (USB-C pocket)', 5, '#111111', '5 mm black'), ('Spacer 3', 5, '#111111', '5 mm black'),
              ('Top plate', 5, '#000000', '5 mm GLOSS black, gloss up')]
    y = 0; S = 4  # exaggerate vertical scale
    for name, t, c, mat in layers:
        ax.add_patch(Rectangle((0, y), 300, t * S, fc=c, ec='#666', lw=0.4))
        ax.text(310, y + t * S / 2, f'{name}  -  {mat}', va='center', fontsize=FS + 0.5, color=NOTE)
        y += t * S
    for k in range(2):   # two blocks glued under the top plate, leaving a 5 mm gap above the bottom plate
        ax.add_patch(Rectangle((200, 8 * S + k * 5 * S), 30, 5 * S, fc='#555', ec='#999', lw=0.4))
    ax.text(215, 13 * S, 'pole\nblocks', ha='center', va='center', color='white', fontsize=FS - 0.5)
    ax.add_patch(Rectangle((213, 3 * S), 4, 130, fc='#2a2a2a', ec='#000', lw=0.4))
    ax.plot([217, 240], [3 * S + 4, 3 * S + 4], color='#d4a017', lw=1.2)
    ax.annotate('', (240, 3 * S + 4), (262, -6), arrowprops=dict(arrowstyle='-', color=NOTE, lw=0.4))
    ax.text(222, 120, 'Ø10 carbon tube\n(through top plate and both blocks,\nstanding on the bottom plate)', fontsize=FS, color=NOTE)
    ax.text(264, -6, 'wires leave through a notch in the tube end,\ninto the 5 mm gap under the blocks', fontsize=FS - 0.5, color=NOTE, va='center')
    wh = (mb.WEDGE_H + mb.T3) * S * 0.5
    ax.add_patch(Rectangle((20, y), 90, wh, fc='#555566', ec='#333', lw=0.4))
    ax.text(65, y + wh / 2, f'display wedge\n{mb.WEDGE_H + mb.T3:g} tall', ha='center', va='center', color='white', fontsize=FS)
    vdim(ax, 0, 23 * S, -12, text='23 total')
    ax.text(0, -28, 'SECTION THROUGH BASE (vertical scale exaggerated x4)\n'
            '4 x M3 x 30 bolts through all five layers at the corners, or glue the layers with acrylic cement.',
            fontsize=FS + 0.5, color=NOTE, va='top')

if __name__ == '__main__':
    with PdfPages(OUT) as pdf:
        page(pdf, '1. Top plate  (5 mm gloss black, x1)',
             'Visible display surface - cut gloss face up. Origin at front-left corner (nose end).',
             p_top, (-45, L + 55), (-45, W + 60))
        page(pdf, '2. Spacer frames  (5 mm black, x3)', 'Spacer 2 has the USB-C board pocket; spacers 1 and 3 do not.',
             p_spacer, (-45, L + 55), (-45, W + 40))
        page(pdf, '3. Bottom plate, pole blocks, hull disc', 'Both pole blocks glue to the underside of the top plate, around the pole hole; the hull disc is glued inside the model.',
             p_small, (-45, L + 140), (-60, W + 30))
        page(pdf, '4. Display wedge', f'Front slope {mb.wedge_angle():.1f}° from horizontal. Sides 2 x 3 mm black, back and top 3 mm black, front 3 mm smoked.',
             p_wedge, (-40, 330), (-245, 85))
        page(pdf, '5. How the layers stack', f'Bottom to top. Total base height 23 mm; the wedge adds {mb.WEDGE_H + mb.T3:g} mm at the nose end.',
             p_stack, (-40, 520), (-50, 170))
    print('wrote', OUT)
