"""Write cut files with every outline as ONE closed path (SVG) / closed POLYLINE (DXF R12).
Many online quoting tools reject files made of loose line segments; closed shapes are
the most widely accepted format. Uses the part geometry from make_base.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_base as mb

TOL = 1e-3


def seg_ends(e):
    if e[0] == 'line':
        return (e[1], e[2]), (e[3], e[4])
    cx, cy, r, a0, a1 = e[1:]
    return ((cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))),
            (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))))


def close(p, q):
    return abs(p[0] - q[0]) < TOL and abs(p[1] - q[1]) < TOL


def chain(prims):
    """Join lines/arcs into closed loops. Returns (loops, circles).
    A loop is a list of (start, end, bulge); bulge 0 = straight, else tan(sweep/4), +ve = CCW."""
    circles = [e for e in prims if e[0] == 'circle']
    segs = []
    for e in prims:
        if e[0] == 'circle':
            continue
        s, t = seg_ends(e)
        if close(s, t):
            continue                                   # zero-length piece
        b = 0.0
        if e[0] == 'arc':
            sweep = (e[5] - e[4]) % 360 or 360
            b = math.tan(math.radians(sweep) / 4)
        segs.append((s, t, b))
    loops = []
    while segs:
        loop = [segs.pop(0)]
        while not close(loop[-1][1], loop[0][0]):
            end = loop[-1][1]
            for i, (s, t, b) in enumerate(segs):
                if close(s, end):
                    loop.append(segs.pop(i)); break
                if close(t, end):
                    segs.pop(i); loop.append((t, s, -b)); break
            else:
                raise ValueError(f'open outline near {end}')
        loops.append(loop)
    return loops, circles


def arc_params(s, t, b):
    chord = math.dist(s, t)
    theta = 4 * math.atan(abs(b))
    r = chord / (2 * math.sin(theta / 2))
    return r, theta > math.pi


def write_svg(path, loops, circles, SW, SH):
    f = lambda v: f'{v:.3f}'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(SW)}mm" height="{f(SH)}mm" viewBox="0 0 {f(SW)} {f(SH)}">',
           '<g fill="none" stroke="#ff0000" stroke-width="0.1">']
    for loop in loops:
        d = [f'M {f(loop[0][0][0])} {f(SH - loop[0][0][1])}']
        for s, t, b in loop:
            if b == 0:
                d.append(f'L {f(t[0])} {f(SH - t[1])}')
            else:
                r, large = arc_params(s, t, b)
                sweep = 0 if b > 0 else 1                  # CCW (y up) is sweep-flag 0 once y is flipped
                d.append(f'A {f(r)} {f(r)} 0 {int(large)} {sweep} {f(t[0])} {f(SH - t[1])}')
        out.append(f'<path d="{" ".join(d)} Z"/>')
    for _, cx, cy, r in circles:
        out.append(f'<circle cx="{f(cx)}" cy="{f(SH - cy)}" r="{f(r)}"/>')
    out += ['</g>', '</svg>']
    open(path, 'w').write('\n'.join(out) + '\n')


def write_dxf(path, loops, circles):
    o = ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1009', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC',
         '0', 'SECTION', '2', 'ENTITIES']
    for loop in loops:
        o += ['0', 'POLYLINE', '8', 'CUT', '66', '1', '10', '0', '20', '0', '30', '0', '70', '1']
        for s, t, b in loop:
            o += ['0', 'VERTEX', '8', 'CUT', '10', f'{s[0]:.4f}', '20', f'{s[1]:.4f}', '30', '0']
            if b:
                o += ['42', f'{b:.6f}']
        o += ['0', 'SEQEND', '8', 'CUT']
    for _, cx, cy, r in circles:
        o += ['0', 'CIRCLE', '8', 'CUT', '10', f'{cx:.4f}', '20', f'{cy:.4f}', '30', '0', '40', f'{r:.4f}']
    o += ['0', 'ENDSEC', '0', 'EOF']
    open(path, 'w').write('\n'.join(o) + '\n')


if __name__ == '__main__':
    out_dir = sys.argv[1] if len(sys.argv) > 1 else mb.OUT
    os.makedirs(out_dir, exist_ok=True)
    for name, (parts, cols) in mb.SHEETS.items():
        placed, SW, SH = mb.layout(parts, cols)
        prims = [e for _, pr, _ in placed for e in pr]
        loops, circles = chain(prims)
        write_svg(os.path.join(out_dir, f'{name}.svg'), loops, circles, SW, SH)
        write_dxf(os.path.join(out_dir, f'{name}.dxf'), loops, circles)
        print(f'{name}: {len(loops)} closed outlines, {len(circles)} circles, sheet {SW:.0f} x {SH:.0f} mm')
