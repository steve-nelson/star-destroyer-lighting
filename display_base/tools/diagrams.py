"""Diagrams for the display base build guide. Writes PNGs into ../docs/img/."""
import os, sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'docs', 'img')
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)

RED, BLK, YEL, BLU, GRN, GRY = '#d32f2f', '#222222', '#e0a800', '#1565c0', '#2e7d32', '#777777'
plt.rcParams['font.family'] = 'DejaVu Sans'


def box(ax, x, y, w, h, title, sub='', fc='#f3f5f8', ec='#5b6573', tc='#111'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=1.2', fc=fc, ec=ec, lw=1))
    ax.text(x + w / 2, y + h / 2 + (1.6 if sub else 0), title, ha='center', va='center', fontsize=9, weight='bold', color=tc)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 2.4, sub, ha='center', va='center', fontsize=7.2, color='#444')


def wire(ax, pts, colour, lw=2.2, label=None, lpos=None, ls='-'):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=colour, lw=lw, solid_capstyle='round', ls=ls)
    if label:
        lx, ly = lpos
        ax.text(lx, ly, label, fontsize=7.2, color=colour if colour != YEL else '#9a7400', ha='center', va='center',
                bbox=dict(fc='white', ec='none', pad=0.5))


def system_diagram():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis('off')
    # zones
    ax.add_patch(Rectangle((1, 1), 98, 27, fc='#fafafa', ec='#bbb', ls='--'))
    ax.text(97.5, 26, 'DISPLAY BASE (acrylic)', fontsize=8, color=GRY, weight='bold', ha='right')
    ax.add_patch(Rectangle((1, 33), 46, 28, fc='#fafafa', ec='#bbb', ls='--'))
    ax.text(2.5, 59, 'DISPLAY WEDGE (on the base, under the nose)', fontsize=8, color=GRY, weight='bold')
    ax.add_patch(Rectangle((55, 33), 44, 28, fc='#fafafa', ec='#bbb', ls='--'))
    ax.text(56.5, 59, 'MODEL HULL (lighting project)', fontsize=8, color=GRY, weight='bold')

    box(ax, 3, 4, 15, 9, 'USB-C charger', '5 V, 3 A or more', fc='#eeeeee')
    box(ax, 23, 4, 17, 9, 'HUSB238 board', 'in the rear wall pocket')
    box(ax, 46, 14, 11, 7, 'Fuse F1', 'lighting')
    box(ax, 46, 4, 11, 7, 'Fuse F2', 'Pi, 1.5 A')
    box(ax, 63, 4, 15, 9, 'JST-PH 3-pin', '1 kΩ in yellow line')
    box(ax, 83, 12, 14, 10, 'Carbon pole', 'Ø10, 8 mm bore', fc='#e9e9e9')
    box(ax, 4, 37, 40, 18, '', fc='#e8f5e9', ec=GRN)
    ax.text(24, 52, 'Raspberry Pi Zero 2 W stack', fontsize=9, weight='bold', ha='center')
    ax.text(24, 47.5, 'Display HAT Mini (screen behind the smoked front)\nAudio Amp SHIM (between Pi and HAT)\nPi Zero 2 W running show.py',
            fontsize=7.4, ha='center', va='center', color='#333')
    box(ax, 22, 16, 15, 7, 'Speaker', '8 Ω 1 W, under grille')
    box(ax, 60, 38, 36, 17, '', fc='#e3f2fd', ec=BLU)
    ax.text(78, 52, 'Nano ESP32 + LED drivers', fontsize=9, weight='bold', ha='center')
    ax.text(78, 46, 'Light show (phone app, button 1 = ON)\nD0 goes HIGH while the show runs\nand LOW when it stops', fontsize=7.4, ha='center', va='center', color='#333')

    # power
    wire(ax, [(18, 8.5), (23, 8.5)], BLK, lw=3, label='USB-C', lpos=(19.4, 10.8))
    wire(ax, [(40, 9.5), (43, 9.5), (43, 17.5), (46, 17.5)], RED)
    wire(ax, [(43, 7.5), (46, 7.5)], RED)
    wire(ax, [(57, 17.5), (61, 17.5), (61, 10.5), (63, 10.5)], RED, label='+5 V', lpos=(60.5, 20))
    wire(ax, [(78, 10.5), (86, 10.5), (86, 12)], RED)
    wire(ax, [(86.5, 22), (86.5, 38)], RED, label='+5 V', lpos=(84, 30))
    wire(ax, [(89.5, 22), (89.5, 38)], BLK, label='GND', lpos=(89.5, 34))
    wire(ax, [(92.5, 38), (92.5, 22)], YEL, label='D0', lpos=(95, 30))
    wire(ax, [(40, 6), (42, 6), (42, 2.5), (80, 2.5), (80, 7), (78, 7)], BLK, label='GND (common)', lpos=(60, 2.5))
    wire(ax, [(78, 6), (82, 6), (82, 14)], BLK)
    wire(ax, [(92.5, 12), (92.5, 8.5), (78, 8.5)], YEL)
    # Pi branch
    wire(ax, [(57, 7.5), (59, 7.5), (59, 30), (14, 30), (14, 37)], RED, label='+5 V to pin 2', lpos=(36, 31.2))
    wire(ax, [(8, 37), (8, 24.5), (21.6, 24.5), (21.6, 1.2), (42, 1.2), (42, 2.5)], BLK)
    ax.text(7, 31, 'GND to\npin 6', fontsize=7.2, ha='right', va='center')
    wire(ax, [(63, 6.5), (61, 6.5), (61, 28), (30, 28), (30, 37)], YEL, label='trigger to GPIO26 (pin 37)', lpos=(46, 26.5))
    wire(ax, [(29.5, 23), (29.5, 26), (26, 26), (26, 37)], '#7b1fa2', lw=1.6)
    ax.text(25.3, 33, 'speaker\nwires', fontsize=7, color='#7b1fa2', ha='right', va='center')
    ax.text(50, -1.5, 'Three wires run up inside the pole: +5 V (red), GND (black) and the D0 trigger (yellow).',
            fontsize=8, ha='center', color='#333')
    fig.savefig(os.path.join(OUT, 'system.png'), dpi=170, bbox_inches='tight'); plt.close(fig)


def pinmap():
    used = {
        1: ('3V3', 'power'), 2: ('5V  <- base supply', 'in'), 3: ('', ''), 4: ('5V', 'power'),
        6: ('GND <- base supply', 'in'), 7: ('GPIO4  spare', 'spare'), 9: ('GND', 'gnd'),
        11: ('GPIO17  HAT LED red', 'hat'), 12: ('GPIO18  Amp SHIM I2S', 'amp'),
        13: ('GPIO27  HAT LED green', 'hat'), 14: ('GND', 'gnd'), 15: ('GPIO22  HAT LED blue', 'hat'),
        16: ('GPIO23  spare', 'spare'), 18: ('GPIO24  HAT button Y', 'hat'), 19: ('GPIO10  HAT LCD MOSI', 'hat'),
        20: ('GND', 'gnd'), 21: ('GPIO9  HAT LCD D/C', 'hat'), 22: ('GPIO25  HAT LCD TE', 'hat'),
        23: ('GPIO11  HAT LCD SCLK', 'hat'), 25: ('GND', 'gnd'), 26: ('GPIO7  HAT LCD CS', 'hat'),
        29: ('GPIO5  HAT button A (test)', 'hat'), 30: ('GND', 'gnd'), 31: ('GPIO6  HAT button B', 'hat'),
        33: ('GPIO13  HAT backlight', 'hat'), 34: ('GND', 'gnd'), 35: ('GPIO19  Amp SHIM I2S', 'amp'),
        36: ('GPIO16  HAT button X', 'hat'), 37: ('GPIO26  <- TRIGGER from Nano D0', 'in'),
        39: ('GND', 'gnd'), 40: ('GPIO21  Amp SHIM I2S', 'amp'),
    }
    col = {'in': '#c62828', 'hat': GRN, 'amp': '#7b1fa2', 'spare': '#999999', 'gnd': BLK, 'power': '#e65100', '': '#cccccc'}
    fig, ax = plt.subplots(figsize=(9.5, 7.6))
    ax.set_xlim(-46, 46); ax.set_ylim(-1, 44.5); ax.axis('off'); ax.invert_yaxis()
    ax.add_patch(Rectangle((-3.2, 0), 6.4, 41, fc='#263238', ec='none'))
    for p in range(1, 41):
        row = (p - 1) // 2
        left = p % 2 == 1
        x = -1.5 if left else 1.5
        y = row * 2 + 1.5
        name, kind = used.get(p, ('', ''))
        c = col[kind] if name else '#cccccc'
        ax.add_patch(Circle((x, y), 0.75, fc=c, ec='white', lw=0.8))
        ax.text(x, y, str(p), ha='center', va='center', fontsize=5.5, color='white', weight='bold')
        if name:
            weight = 'bold' if kind == 'in' else 'normal'
            ax.text(x + (-2 if left else 2), y, name, ha='right' if left else 'left', va='center', fontsize=7.6,
                    color=c, weight=weight)
    ax.text(0, -0.6, 'Pi Zero 2 W GPIO header (pin 1 is next to the SD card end)', ha='center', fontsize=8.5, weight='bold')
    leg = [('in', 'wires you add from the base'), ('hat', 'used by Display HAT Mini'), ('amp', 'used by Audio Amp SHIM'),
           ('spare', 'spare'), ('gnd', 'ground'), ('power', 'power')]
    for i, (k, t) in enumerate(leg):
        cx, cy = -40 + (i % 3) * 29, 41.6 + (i // 3) * 1.8
        ax.add_patch(Circle((cx, cy), 0.6, fc=col[k], ec='none'))
        ax.text(cx + 1.2, cy, t, fontsize=7, va='center')
    fig.savefig(os.path.join(OUT, 'pinmap.png'), dpi=170, bbox_inches='tight'); plt.close(fig)


def base_layout():
    import make_base as mb
    L, Wd = mb.L, mb.W
    fig, ax = plt.subplots(figsize=(10, 6.4))
    ax.set_xlim(-10, L + 10); ax.set_ylim(-28, Wd + 18); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(FancyBboxPatch((0, 0), L, Wd, boxstyle='round,pad=0,rounding_size=10', fc='#2b2b2b', ec='#000'))
    ax.add_patch(FancyBboxPatch((mb.WALL, mb.WALL), L - 2 * mb.WALL, Wd - 2 * mb.WALL,
                                boxstyle='round,pad=0,rounding_size=5', fc='#f4f4f4', ec='#555'))
    ax.set_title('Inside the base (top plate removed), viewed from above', fontsize=10, weight='bold', color='#333')
    # HUSB238 pocket
    px = L / 2 - mb.USB[0] / 2
    ax.add_patch(Rectangle((px, Wd - mb.WALL - 5), mb.USB[0], mb.WALL + 5, fc='#1565c0', ec='#0d47a1'))
    ax.text(L / 2, Wd - mb.WALL - 14, 'HUSB238 in pocket\n(USB-C flush with rear face)', ha='center', fontsize=7.2, color='#0d47a1', va='top')
    # fuses / junction
    jx, jy = L / 2 - 40, Wd - 65
    ax.add_patch(Rectangle((jx - 14, jy - 8), 28, 16, fc='#fff3e0', ec='#e65100'))
    ax.text(jx, jy, 'F1  F2\njoints', ha='center', va='center', fontsize=7)
    # speaker under grille
    gx, gy = mb.GRILLE_C
    ax.add_patch(FancyBboxPatch((gx - 15, gy - 10), 30, 20, boxstyle='round,pad=0,rounding_size=8', fc='#ce93d8', ec='#6a1b9a'))
    ax.text(gx, gy - 17, 'speaker under grille', ha='center', fontsize=7, color='#6a1b9a', va='top')
    # wedge footprint & slot
    wx, wy = mb.WEDGE_X, mb.WEDGE_Y
    ax.add_patch(Rectangle((wx, wy), mb.WEDGE_W, mb.WEDGE_D + mb.T3, fill=False, ec='#2e7d32', ls='--', lw=1.2))
    ax.text(wx + mb.WEDGE_W / 2, wy + mb.WEDGE_D + 8, 'display wedge above\n(Pi stack inside)', ha='center', fontsize=7, color='#2e7d32')
    sx, sy, sw, sh = mb.SLOT
    ax.add_patch(Rectangle((sx, sy), sw, sh, fc='#ffffff', ec='#2e7d32', lw=1.2, hatch='///'))
    ax.text(sx + sw + 3, sy + sh / 2, 'cable slot', fontsize=7, color='#2e7d32', va='center')
    # pole + blocks
    ax.add_patch(Rectangle((mb.POLE_X - 20, mb.POLE_Y - 20), 40, 40, fc='#bdbdbd', ec='#616161'))
    ax.add_patch(Circle((mb.POLE_X, mb.POLE_Y), 5, fc='#111', ec='#000'))
    ax.text(mb.POLE_X, mb.POLE_Y - 27, 'pole + 2 blocks\n(under the top plate)', ha='center', va='top', fontsize=7)
    # wires
    wire(ax, [(L / 2, Wd - mb.WALL - 5), (L / 2, jy + 3), (jx + 14, jy + 3)], RED, lw=2)
    wire(ax, [(L / 2 + 4, Wd - mb.WALL - 5), (L / 2 + 4, jy - 3), (jx + 14, jy - 3)], BLK, lw=1.6)
    # pole: three wires + service loop
    loop = [(mb.POLE_X - 6, mb.POLE_Y + 4)] + [(mb.POLE_X - 30 - 14 * math.cos(a), mb.POLE_Y + 30 + 14 * math.sin(a)) for a in [i / 12 * 2 * math.pi for i in range(13)]] + [(jx + 30, mb.POLE_Y + 30), (jx + 14, jy - 8)]
    for off, c in ((0, RED), (2.2, BLK), (4.4, YEL)):
        wire(ax, [(x + off, y + off) for x, y in loop], c, lw=1.4)
    ax.text(mb.POLE_X - 30, mb.POLE_Y + 50, 'service loop\n+ JST-PH 3-pin', ha='center', fontsize=7)
    # to Pi via slot
    for off, c in ((0, RED), (2.5, BLK), (5, YEL)):
        wire(ax, [(jx - 14, jy - 2 - off), (sx + sw - 6 - off * 2, jy - 2 - off), (sx + sw - 6 - off * 2, sy + sh / 2)], c, lw=1.4)
    wire(ax, [(gx - 15, gy + 2), (sx + 10, gy + 2), (sx + 10, sy + sh / 2)], '#7b1fa2', lw=1.4)
    # labels
    ax.text(L / 2, Wd + 9, 'REAR (USB-C)', ha='center', fontsize=8, color=GRY)
    ax.text(L / 2, -9, 'FRONT (viewer side)', ha='center', fontsize=8, color=GRY)
    ax.text(-6, Wd / 2, 'NOSE END', rotation=90, ha='center', va='center', fontsize=8, color=GRY)
    ax.text(L + 6, Wd / 2, 'TAIL END', rotation=90, ha='center', va='center', fontsize=8, color=GRY)
    ax.text(L / 2, -22, 'Red = +5 V   Black = GND   Yellow = trigger (D0 to GPIO26)   Purple = speaker', ha='center', fontsize=7.5)
    fig.savefig(os.path.join(OUT, 'base_layout.png'), dpi=170, bbox_inches='tight'); plt.close(fig)


def stack_diagram():
    fig, ax = plt.subplots(figsize=(8, 2.4))
    ax.set_xlim(0, 100); ax.set_ylim(-1, 24); ax.axis('off')
    layers = [(6, 3, '#1b5e20', 'Raspberry Pi Zero 2 W  (header soldered, pins pointing up)'),
              (11, 1.6, '#6a1b9a', 'Audio Amp SHIM  (slides over the pins, friction fit)'),
              (17, 3, '#2e7d32', 'Display HAT Mini  (pushes onto the header)'),
              (20, 2.5, '#111', 'screen  (faces the smoked front)')]
    for y, h, c, t in layers:
        ax.add_patch(Rectangle((8, y), 40, h, fc=c, ec='#000', lw=0.5))
        ax.text(52, y + h / 2, t, va='center', fontsize=8)
    for i in range(10):
        ax.add_patch(Rectangle((12 + i * 3.4, 9), 0.6, 8, fc='#c9a227', ec='none'))
    ax.add_patch(Rectangle((11, 9), 34, 2, fc='#333', ec='none'))
    ax.annotate('', (10, 3), (10, 6), arrowprops=dict(arrowstyle='-', color=RED, lw=1.6))
    ax.text(8, 1.2, 'wires soldered to pins 2, 6 and 37 on the underside', fontsize=7.5, color=RED)
    ax.text(3, 13.5, '≈17 mm', rotation=90, fontsize=8, va='center')
    ax.annotate('', (5, 6), (5, 22.5), arrowprops=dict(arrowstyle='<->', lw=0.8))
    fig.savefig(os.path.join(OUT, 'stack.png'), dpi=170, bbox_inches='tight'); plt.close(fig)


if __name__ == '__main__':
    system_diagram(); pinmap(); base_layout(); stack_diagram()
    print('diagrams written to', os.path.abspath(OUT))
