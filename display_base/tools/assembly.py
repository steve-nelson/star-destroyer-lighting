"""Build docs/acrylic_assembly_guide.pdf - step-by-step assembly of the laser-cut base (rev C)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'guide.py'), encoding='utf-8').read()
exec(_src[:_src.index('\nS = []')])          # shared fonts, styles and helpers (P, img, table, note, stage ...)

import make_base as mb
from PIL import Image as PILImage, ImageChops
OUT = os.path.join(ROOT, 'docs', 'acrylic_assembly_guide.pdf')

for _n in ('exploded_base', 'exploded_wedge'):        # trim white margins so the drawings print large
    _im = PILImage.open(os.path.join(IMG, _n + '.png')).convert('RGB')
    _bb = ImageChops.difference(_im, PILImage.new('RGB', _im.size, 'white')).getbbox()
    _im.crop((max(0, _bb[0] - 20), max(0, _bb[1] - 20), min(_im.width, _bb[2] + 20), min(_im.height, _bb[3] + 20))).save(
        os.path.join(IMG, _n + '_trim.png'))

_stage = stage
def stage(n, name, goal, steps, checks, extra=None):
    out = _stage(n, name, goal, steps, checks, extra)
    out[1] = P(f'Step {n} - {name}', h1)
    return out


def on_page_asm(c, doc):
    c.saveState()
    c.setFont('DV', 7.5)
    c.setFillColor(colors.HexColor('#667'))
    if doc.page > 1:
        c.drawString(18 * mm, A4[1] - 11 * mm, 'Star Destroyer display base  |  Acrylic assembly guide (rev C parts)')
        c.setStrokeColor(ACC); c.setLineWidth(0.8)
        c.line(18 * mm, A4[1] - 12.5 * mm, A4[0] - 18 * mm, A4[1] - 12.5 * mm)
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f'Page {doc.page}')
    c.drawString(18 * mm, 10 * mm, 'Rev A  |  October 2026  |  Not yet test-built')
    c.restoreState()


wx, wy = mb.WEDGE_X, mb.WEDGE_Y
S = []
# ---------------------------------------------------------------- cover + exploded view
S += [Spacer(1, 4 * mm), P('Display Base - Acrylic Assembly', title),
      P('Step-by-step assembly of the laser-cut parts (rev C)', subtitle), Spacer(1, 4),
      Table([['']], colWidths=[50 * mm], rowHeights=[2], style=[('BACKGROUND', (0, 0), (-1, -1), ACC)]), Spacer(1, 6),
      P('This guide covers putting the acrylic together: the base, the display wedge, the pole blocks and the speaker. '
        'The electronics are in the <b>build guide</b> (display_build_guide.pdf); where the two meet, this guide tells you '
        'which build-guide stage to do. Sizes come from the rev C drawings (Display_Base_Drawings.pdf).'),
      P('The order of work', h1),
      table([['Step', 'What you do', 'Glue?'],
             ['1', 'Unpack, identify and label every part', '-'],
             ['2', 'Fit-check the bought parts (tube, HUSB238, Pi stack, speaker)', '-'],
             ['3', 'Dry-fit the whole base with the bolts and mark the orientation', '-'],
             ['4', 'Build the display wedge (back panel left loose as a hatch)', 'Solvent cement'],
             ['5', 'Top plate: pole blocks, speaker, then glue the wedge on', 'Solvent cement, foam tape'],
             ['6', 'Spacer 2: fit the HUSB238, then do build-guide Stage 6 (power wiring)', 'Epoxy'],
             ['7', 'Stack the layers, feed the wires, bolt the base together, fit the feet', 'None - bolted'],
             ['8', 'Fit the Pi stack in the wedge and close the hatch (build guide Stage 7)', 'Foam tape'],
             ['9', 'Pole and model (build guide Stage 8), peel the film, clean', '-']],
            [12 * mm, W_AVAIL - 47 * mm, 35 * mm]),
      Spacer(1, 6),
      note('<b>The base layers are bolted, not glued.</b> Four M3 bolts clamp the bottom plate, the three spacers and the '
           'top plate together, so you can open the base later to reach the wiring, fuses and USB-C board. Only the wedge, '
           'the pole blocks, the speaker and the USB-C board are glued.'),
      PageBreak(),
      img('exploded_base_trim.png', W_AVAIL),
      PageBreak(),
      P('Before you start', h1),
      P('Parts check', h2),
      P('Lay everything out and tick it off. If a part is missing or a size is clearly different, stop and check it '
        'against the drawings before going further.', small),
      table([['', 'Part', 'Qty', 'Material', 'Size (mm)', 'How to recognise it'],
             ['☐', 'Top plate', '1', '5 mm gloss black', '400 x 240', 'Pole hole, speaker grille holes, cable slot'],
             ['☐', 'Spacer frames', '3', '5 mm black', '400 x 240', 'Hollow frames, 15 mm walls'],
             ['☐', '   of which spacer 2', '(1)', '', '', '25 mm pocket through one long wall: that wall is the REAR'],
             ['☐', 'Pole blocks', '2', '5 mm black', '40 x 40', '10.2 mm hole in the middle'],
             ['☐', 'Bottom plate', '1', '3 mm black', '400 x 240', 'Plain plate with four corner holes'],
             ['☐', 'Wedge sides', '2', '3 mm black', '52 x 45', 'Four-sided, one sloping edge'],
             ['☐', 'Wedge back', '1', '3 mm black', '90 x 45', 'Plain rectangle (the taller of the two)'],
             ['☐', 'Wedge top', '1', '3 mm black', '90 x 27.3', 'Plain rectangle (the shorter of the two)'],
             ['☐', 'Hull disc', '1', '3 mm black', '70 dia', 'Round, 10.2 mm centre hole. Goes in the model, not the base'],
             ['☐', 'Wedge front', '1', '3 mm smoked', '90 x 55.4', 'The only tinted part']],
            [6 * mm, 30 * mm, 9 * mm, 27 * mm, 21 * mm, W_AVAIL - 93 * mm]),
      Spacer(1, 4),
      P('Fixings and materials', h2),
      table([['Item', 'Qty', 'Notes'],
             ['M3 x 30 bolts, black (socket or button head)', '4', 'Through all five layers at the corners. Heads show on the top, so black looks best.'],
             ['M3 nuts, and M3 nylon washers', '4 + 8', 'Nuts go underneath. A nylon washer under each head and nut spreads the load on the acrylic.'],
             ['Self-adhesive rubber feet, at least 9 mm tall', '4', 'They must stand taller than the bolt ends under the base (or trim the bolts, step 7).'],
             ['Small disc magnets, about 5 x 2 mm', '2', 'For the wedge hatch.'],
             ['M3 steel washers', '2', 'For the hatch to stick to the magnets (no magnet polarity to worry about).'],
             ['Acrylic solvent cement', '1', 'A thin "capillary" type for the wedge, or Tensol 12. Not superglue: it leaves a white bloom on acrylic.'],
             ['Two-part epoxy (e.g. Araldite)', '1', 'For the USB-C board and the hatch magnets.'],
             ['Thin double-sided foam tape', '1 roll', 'Speaker and Pi stack.'],
             ['Masking tape, PTFE plumber\'s tape, cocktail sticks', '-', 'Holding parts, a snug pole alignment pin, applying small amounts of glue.'],
             ['240 and 400 grit wet-and-dry, a flat block, a set square', '-', 'For the 30 degree bevel on the smoked front.'],
             ['Plastic cleaner and a microfibre cloth', '-', 'Final clean of the gloss top and smoked front.']],
            [62 * mm, 14 * mm, W_AVAIL - 76 * mm]),
      Spacer(1, 6),
      P('Working with acrylic', h2),
      P('• <b>Keep the protective film on</b> every visible face until the very end. Where a joint is to be glued, peel the '
        'film back only a few millimetres along the joint.<br/>'
        '• <b>Solvent cement only works on clean, close-fitting joints.</b> Hold the parts together, touch the applicator to '
        'the inside of the joint and let it run along by itself. Hold still for about 30 seconds; leave 24 hours before any load.<br/>'
        '• <b>Solvent marks gloss and smoked faces permanently.</b> Always apply it from the inside of a joint, and practise first '
        'on a hidden face or the inside of a spacer.<br/>'
        '• <b>Never over-tighten bolts</b> into acrylic: finger-tight plus a quarter turn.<br/>'
        '• Work in a ventilated room; solvent cements give off strong fumes.', body),
      PageBreak()]

# ---------------------------------------------------------------- steps
S += stage(1, 'Unpack, identify and label', 'every part identified, its face marked, and the gloss side of the top plate found.',
           ['Lay the parts on a soft cloth. Tick them off against the parts check.',
            'Mark each part on an <b>inside</b> face with masking tape and a pen: BOTTOM, S1, S2, S3, TOP. On spacer 2, mark the '
            'wall with the pocket <b>REAR</b>.',
            'Find the <b>gloss face</b> of the top plate. It is the more mirror-like side (peel back a corner of the film on each '
            'side to compare, then smooth it back down). Write <b>UP</b> on that side\'s film.',
            'Set the hull disc aside with the model parts; it is not part of the base.',
            'Check the cut edges. If any have a small raised bead from the laser, scrape it off gently with a sharp blade held '
            'upright. Do not sand visible edges.'],
           ['All 13 parts are present and labelled.',
            'You know which face of the top plate is gloss, and which wall of spacer 2 is the rear.'])

S += stage(2, 'Fit-check the bought parts', 'the tube, USB-C board, Pi stack and speaker all fit before anything is glued.',
           ['<b>Carbon tube:</b> slide it through the top plate\'s pole hole and both pole blocks. It should be a snug sliding '
            'fit. If it is tight, ease the hole with a round needle file; if it is loose, a single turn of tape round the tube '
            'end takes up the play.',
            '<b>HUSB238 board:</b> slide it into spacer 2\'s pocket from the inside, USB-C socket first, until the socket face is '
            'flush with the outer edge. It should slide in without force. If your board\'s USB-C edge is narrower than the '
            '25 mm pocket, it will be packed with epoxy later (step 6); if it is too tight, file the pocket sides a little.',
            '<b>Pi stack:</b> tape the wedge together dry (step 4b) and stand the Pi + Display HAT Mini stack inside with the '
            'screen against the smoked front. Its bottom edge should sit about 11 mm up the slope, with the back of the stack '
            'clear of the back panel.',
            '<b>Speaker:</b> hold it under the grille. The 30 x 20 mm oval should sit within the grille circle.'],
           ['The tube slides through all three holes.',
            'The USB-C socket sits flush with the outside of spacer 2.',
            'The Pi stack fits inside the wedge with the hatch in place.'])

S += stage(3, 'Dry-fit the whole base', 'the five layers line up, and you have marked which way round everything goes.',
           ['On the soft cloth, stack in order: <b>bottom plate</b>, <b>spacer 1</b>, <b>spacer 2</b> (pocket at the rear), '
            '<b>spacer 3</b>, <b>top plate</b> (gloss up).',
            'Turn the top plate so the <b>cable slot and the speaker grille are along the front edge</b>, the slot near the '
            'left-hand (nose) end, and the pole hole towards the right-hand (tail) end. The four corner holes line up in every '
            'orientation, so check this carefully.',
            'Push the four bolts down through the corners and run the nuts on loosely underneath.',
            'Look along each edge: the layers should sit flush. If one layer is slightly larger, it is usually a part '
            'turned the wrong way; try turning it end for end.',
            'With a pencil, mark FRONT and NOSE on the inside face of each layer, then take the stack apart.'],
           ['All corner holes line up with the bolts through them.',
            'The pocket in spacer 2 is at the rear, the slot and grille are at the front, the slot is at the nose end.'])

S += stage(4, 'Build the display wedge', 'a rigid wedge with a 60 degree smoked front and a removable back hatch.',
           ['<b>Bevel the smoked front.</b> Tape 240 grit paper to a flat surface. Hold the front panel\'s bottom edge (a 90 mm '
            'edge) on the paper at 60 degrees, using a set square as a guide, and rub it along until the edge is a full, flat '
            '30 degree bevel. Finish with 400 grit. Keep the film on both faces.',
            '<b>Tape it together dry</b> (wedge view): the two sides stand <b>inside</b> the other panels, sloping edges '
            'to the front. The top sits on the sides, the smoked front leans on the sloping edges and meets the top, '
            'and the back panel stands behind the sides. Check it stands square and the front sits flat on the bench.',
            '<b>Glue the sides to the top.</b> Remove the front. With the back panel in place but <b>not glued</b> (keep its '
            'film on so solvent cannot bond it), run solvent along the inside of each side-to-top joint. Hold for 30 seconds.',
            '<b>Glue the front.</b> Peel the smoked front\'s film back about 3 mm along its two side edges and its top edge on the '
            '<b>inside</b> face only. Fit it, and run solvent along the inside of the joints from behind. Keep the solvent well '
            'away from the outer face.',
            '<b>Hatch magnets.</b> Epoxy one magnet by its rim to the inside face of each side panel, at the rear edge and about '
            'half way up, with the magnet\'s flat face flush with the rear edge and facing backwards. Epoxy a steel washer to '
            'the inside face of the back panel opposite each magnet.',
            'Leave the wedge for 24 hours.'],
           ['The front is at 60 degrees and its bevel sits flat on the bench.',
            'The back panel clicks on and off the magnets.',
            'No solvent marks on the smoked face (look through it at a light).'],
           extra=[Spacer(1, 4), img('exploded_wedge_trim.png', W_AVAIL)])

S += stage(5, 'Top plate: pole blocks, speaker and wedge', 'the top plate carries everything that is glued to it.',
           ['Lay the top plate <b>gloss face down</b> on the soft cloth (film still on).',
            '<b>Pole blocks - mark out.</b> On the underside of the top plate, peel the film off a 40 x 40 mm square centred on '
            'the pole hole (the block sits 270-310 mm from the nose end and 100-140 mm from the front edge). The bare square '
            'is both your outline and a clean gluing surface.',
            '<b>Make the tube a snug alignment pin.</b> The holes are 10.2 mm for a 10 mm tube, enough play to tilt it about a '
            'degree. Wrap one layer of PTFE plumber\'s tape (or cling film) round the tube where it passes through the plate '
            'and blocks, so it slides through with no wobble. Do not use Vaseline or any grease: it gets onto the acrylic and '
            'stops the solvent bonding.',
            '<b>Glue the two blocks to each other first.</b> Thread both blocks onto the wrapped tube, push them together and '
            'stand them on a flat surface against a set square so their edges line up. Run solvent along the joint between them, '
            'hold for a minute, then slide them off the tube and leave for an hour.',
            '<b>Glue the pair to the plate.</b> Push the wrapped tube up through the pole hole from the gloss side, slide the '
            'block pair onto it and onto the bare square, edges parallel to the plate edges. Check the tube is at 90 degrees '
            'with a set square <b>front-to-back and side-to-side</b>, a long length of tube shows any lean far better than a '
            'short one. Then run solvent round the block-to-plate joint, keeping it away from the tube. Hold, re-check both '
            'directions, and leave the tube in, giving it a quarter turn every few minutes so it cannot stick, for an hour.',
            '<b>Speaker.</b> Cut a ring of thin foam tape to go round the speaker\'s rim. Stick the speaker, cone facing the '
            'plate, centred over the grille holes. The ring seals it, so the sound goes out through the grille.',
            '<b>Wedge.</b> Turn the plate gloss face up. Mark the wedge\'s position on the film: its outer corner '
            f'{wx} mm from the nose end and {wy} mm from the front edge, {mb.WEDGE_W} x {mb.WEDGE_D + mb.T3:g} mm (drawing page 1, '
            'dashed outline). The cable slot must be inside that area. Cut the film round the outline with a sharp blade and '
            'peel it off inside it only.',
            'Stand the wedge on the bare area, with the smoked front facing the front edge. Tape a fence of masking tape round it. '
            'Through the open back, run solvent along the inside of the joints where the sides and the front bevel meet the plate. '
            'Do not glue the back hatch.',
            'Leave 24 hours.'],
           ['With the tape-wrapped tube in place, it is square to the plate both front-to-back and side-to-side.',
            'The bare tube (without tape) slides in and out freely.',
            'The speaker is centred on the grille.',
            'The wedge is square to the front edge, and the cable slot is inside it.'])

S += stage(6, 'Spacer 2: USB-C board and power wiring', 'the USB-C board is fixed and the base wiring is done while the layers are apart.',
           ['Mix a little epoxy. Slide the HUSB238 into spacer 2\'s pocket with the socket flush with the outside edge, and fix '
            'it with epoxy on its top and bottom faces where they meet the pocket. If the board is narrower than the pocket, '
            'fill the gaps either side with epoxy. Keep glue out of the socket.',
            'Leave it to cure (see the epoxy instructions).',
            'Now do <b>build-guide Stage 6</b> (power wiring) with the layers apart on the bench: wires soldered to the board\'s '
            'pads, fuses F1 and F2, the 1 kΩ resistor and the JST-PH socket with about 15 cm of slack. Run the Stage 6 voltage '
            'checks before going on.'],
           ['A USB-C cable plugs in firmly without the board moving.',
            'Both 5 V branches read about 5.0 V (build-guide Stage 6 checks).'])

S += stage(7, 'Stack and bolt the base', 'the base is closed, flat and square, with all the wires in the right place.',
           ['Lay the bottom plate on the soft cloth. Stack spacer 1 and spacer 2 (pocket at the rear) on it, matching your '
            'pencil marks.',
            'Lay the wiring into the cavity: the Pi\'s red, black and yellow wires and the speaker wires routed towards the cable '
            'slot, and the JST-PH socket with its slack under the pole hole position. Keep wires away from the corner bolt holes.',
            'Add spacer 3.',
            'Feed the Pi wires and the speaker wires up through the cable slot from below, and lower the top plate on. Check '
            'nothing is caught between layers as it goes down.',
            'Push the four bolts down through the corners (nylon washer under each head). Underneath, add a nylon washer and a '
            'nut to each. Tighten in a diagonal order, finger-tight plus a quarter turn.',
            'The bolts stick out about 7 mm below the base. Either trim them with a fine hacksaw to about 1 mm past the nut, or '
            'use feet at least 9 mm tall.',
            'Stick the four feet about 40 mm in from each corner.'],
           ['No gaps between the layers, and the edges are flush all round.',
            'The base sits flat on the table without rocking.',
            'The USB-C socket is centred in the rear edge and a cable plugs in.'])

S += stage(8, 'Fit the Pi stack and close the wedge', 'the screen sits centred behind the smoked front.',
           ['Optional: stick black vinyl on the inside of the smoked front, leaving a window of about 41 x 31 mm for the screen.',
            'Solder or connect the Pi\'s wires and the speaker wires as in the build guide (they are already on the Pi if you '
            'followed build-guide Stage 2).',
            'Mount the stack with thin foam tape on the HAT\'s board (not the screen), screen against the smoked front, centred, '
            'with its bottom edge about 11 mm up the slope. Tuck the spare wire down through the slot.',
            'Click the back hatch on.'],
           ['With the charger plugged in and button A pressed (hatch off), the sequence shows centred through the front.',
            'The hatch closes without pressing on the wires.'])

S += stage(9, 'Pole, model and finishing', 'the model is on its pole and the base is clean.',
           ['Do <b>build-guide Stage 8</b>: notch the tube end, thread the hull wires, fit the JST-PH plug, connect it, push the '
            'connector and slack back down through the pole hole, and stand the tube on the bottom plate.',
            'When everything has passed its checks, peel the protective film from the top plate, the wedge and the smoked front.',
            'Clean the gloss and smoked faces with plastic cleaner and a microfibre cloth. Never use kitchen spray or paper '
            'towel: they scratch and haze acrylic.'],
           ['No film left on, no fingerprints or glue marks on the gloss top.',
            'The model stands level and steady on the pole.'])

S += [CondPageBreak(60 * mm), P('Opening the base later', h1),
      P('1. Lift the model and pole out, draw the JST-PH plug up through the pole hole and unplug it.<br/>'
        '2. Turn the base over onto a soft cloth, take the four nuts off and push the bolts out.<br/>'
        '3. Lift the bottom plate away. The spacers and the top plate stay together on the cloth, so the wiring, fuses and '
        'USB-C board are all reachable.<br/>'
        '4. Reassemble in the reverse order, and do not over-tighten the bolts.', body)]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm, bottomMargin=16 * mm,
                      title='Star Destroyer display base - acrylic assembly guide', author='')
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
doc.addPageTemplates([PageTemplate(id='p', frames=[frame], onPage=on_page_asm)])
doc.build(S)
print('wrote', os.path.abspath(OUT))
