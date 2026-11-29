"""Build docs/display_build_guide.pdf - the display base build guide."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table,
                                TableStyle, PageBreak, KeepTogether, Preformatted, CondPageBreak)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
IMG = os.path.join(ROOT, 'docs', 'img')
OUT = os.path.join(ROOT, 'docs', 'display_build_guide.pdf')

DJ = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('DV', DJ + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB', DJ + 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DVM', DJ + 'DejaVuSansMono.ttf'))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DVB', italic='DV', boldItalic='DVB')

NAVY = colors.HexColor('#1a2a3a')
ACC = colors.HexColor('#c9a227')
LIGHT = colors.HexColor('#f2f4f7')

title = ParagraphStyle('title', fontName='DVB', fontSize=24, leading=29, textColor=NAVY)
subtitle = ParagraphStyle('sub', fontName='DV', fontSize=12, leading=16, textColor=colors.HexColor('#455'))
h1 = ParagraphStyle('h1', fontName='DVB', fontSize=16, leading=20, textColor=NAVY, spaceBefore=4, spaceAfter=6)
h2 = ParagraphStyle('h2', fontName='DVB', fontSize=11.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=3)
body = ParagraphStyle('body', fontName='DV', fontSize=9.3, leading=13.2, spaceAfter=5)
small = ParagraphStyle('small', parent=body, fontSize=8.2, leading=11.2, textColor=colors.HexColor('#333'))
cell = ParagraphStyle('cell', fontName='DV', fontSize=8, leading=10.4)
cellb = ParagraphStyle('cellb', parent=cell, fontName='DVB')
cap = ParagraphStyle('cap', parent=small, alignment=TA_CENTER, fontSize=7.6, leading=9.5)
codest = ParagraphStyle('code', fontName='DVM', fontSize=6.4, leading=7.7)
codebig = ParagraphStyle('codebig', fontName='DVM', fontSize=8, leading=10, backColor=LIGHT, borderPadding=4,
                         leftIndent=4, spaceBefore=3, spaceAfter=6)

W_AVAIL = A4[0] - 36 * mm


def P(t, s=body):
    return Paragraph(t, s)


def code(t):
    return Preformatted(t, codebig)


def img(name, width):
    from reportlab.lib.utils import ImageReader
    path = os.path.join(IMG, name)
    iw, ih = ImageReader(path).getSize()
    return Image(path, width=width, height=width * ih / iw)


def table(rows, widths, head=True, zebra=True):
    data = [[P(c, cellb if (head and i == 0) else cell) if isinstance(c, str) else c for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#c5ccd6')),
          ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
          ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]
    if head:
        st += [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfe5ee'))]
    if zebra:
        for i in range(1 if head else 0, len(rows)):
            if i % 2 == 0:
                st.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f7f8fa')))
    t.setStyle(TableStyle(st))
    return t


def note(text, colour='#fff8e1', edge='#e0a800'):
    t = Table([[P(text, small)]], colWidths=[W_AVAIL])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(colour)),
                           ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor(edge)),
                           ('LEFTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 5),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    return t


def stage(n, name, goal, steps, checks, extra=None):
    out = [CondPageBreak(60 * mm), P(f'Stage {n} - {name}', h1), P(f'<b>Goal:</b> {goal}')]
    out.append(P('Steps', h2))
    rows = [[P(f'<b>{i}</b>', cell), P(s, ParagraphStyle('st', parent=body, spaceAfter=0))] for i, s in enumerate(steps, 1)]
    t = Table(rows, colWidths=[7 * mm, W_AVAIL - 7 * mm])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 2),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 2), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    out.append(t)
    if extra:
        out.append(KeepTogether(extra))
    box = [[P('<b>Check before moving on</b>', ParagraphStyle('ch', parent=body, textColor=colors.HexColor('#1b5e20'), spaceAfter=2))]]
    box += [[P('☐&nbsp;&nbsp;' + c, ParagraphStyle('cb', parent=body, spaceAfter=0))] for c in checks]
    ct = Table(box, colWidths=[W_AVAIL])
    ct.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#eef7ee')),
                            ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor('#2e7d32')),
                            ('LEFTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 2),
                            ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    out += [Spacer(1, 4), ct, Spacer(1, 6)]
    return out


def on_page(c, doc):
    c.saveState()
    c.setFont('DV', 7.5)
    c.setFillColor(colors.HexColor('#667'))
    if doc.page > 1:
        c.drawString(18 * mm, A4[1] - 11 * mm, 'Star Destroyer display base  |  Build guide: screen, sound and trigger')
        c.setStrokeColor(ACC); c.setLineWidth(0.8)
        c.line(18 * mm, A4[1] - 12.5 * mm, A4[0] - 18 * mm, A4[1] - 12.5 * mm)
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f'Page {doc.page}')
    c.drawString(18 * mm, 10 * mm, 'Rev B  |  October 2026  |  Not yet tested on real hardware')
    c.restoreState()


S = []
# ---------------------------------------------------------------- cover
S += [Spacer(1, 18 * mm), P('Star Destroyer Display Base', title),
       P('Build guide: screen, sound and trigger', subtitle), Spacer(1, 6),
       Table([['']], colWidths=[50 * mm], rowHeights=[2], style=[('BACKGROUND', (0, 0), (-1, -1), ACC)]), Spacer(1, 10),
       P('This guide covers the electronics in the black acrylic display base: a small screen in the angled wedge '
         'under the nose that plays an opening sequence with music whenever the light show starts. It follows the '
         'same pattern as the lighting build guide: a parts list, wiring diagrams, then numbered stages, each ending '
         'with checks to pass before you move on.'),
       P('<b>The sequence:</b> your logo shrinks away into the stars, a card introduces the ship and the model, '
         'the text crawl tilts away into the distance, and the credits roll with your name and the build date. '
         'It starts by itself when you press <b>1</b> (ON) in the phone app, and fades out early if you switch the lights off.'),
       Spacer(1, 4)]
shots = ['seq_0.png', 'seq_1.png', 'seq_2.png', 'seq_3.png', 'seq_4.png', 'seq_5.png', 'seq_6.png', 'seq_7.png']
caps = ['Logo (yours) - start', 'Logo shrinking away', 'Ship card', 'Crawl begins', 'Crawl tilting away',
        'Crawl near the horizon', 'Credits rolling', 'Credits - final hold']
cw = (W_AVAIL - 9) / 4
grid = []
for r in range(2):
    grid.append([img(shots[r * 4 + i], cw - 4) for i in range(4)])
    grid.append([P(caps[r * 4 + i], cap) for i in range(4)])
gt = Table(grid, colWidths=[cw] * 4)
gt.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('TOPPADDING', (0, 0), (-1, -1), 1),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
S += [gt, P('Real frames from show.py, using the placeholder logo and crawl text. You supply your own logo, music and crawl text.', cap),
      Spacer(1, 6),
      note('<b>Status:</b> the code has been run on a computer (all scenes render, and the trigger and fade-out logic '
           'were exercised with simulated hardware), but nothing here has been built or run on a real Raspberry Pi yet. '
           'The checks at the end of each stage are there so any problem shows up early, before the base is closed up.'),
      Spacer(1, 6),
      P('<b>What is in this pack</b>', h2),
      table([['Folder / file', 'What it is for'],
             ['docs/display_build_guide.pdf', 'This guide.'],
             ['docs/Display_Base_Drawings.pdf', 'Dimensioned drawings of every acrylic part (rev C).'],
             ['docs/acrylic_assembly_guide.pdf', 'Step-by-step assembly of the laser-cut parts, with exploded views. It covers the acrylic work in Stage 7 in more detail.'],
             ['base_cut_files/', 'SVG and DXF cut files (rev C), previews and JOB_SPEC.txt for the fabricator.'],
             ['pi/', 'Everything that goes on the Raspberry Pi: show.py, config.toml, crawl.txt, install.sh, starshow.service, assets/.'],
             ['nano/display_trigger_snippet.ino', 'The four small additions to the lighting sketch (also in Appendix B).'],
             ['tools/', 'The scripts that make the cut files, drawings, diagrams and this guide.']],
            [55 * mm, W_AVAIL - 55 * mm]),
      PageBreak()]

# ---------------------------------------------------------------- contents
S += [P('Contents', h1),
      table([['Section', ''],
             ['1. How it works', 'Power, trigger and what happens when'],
             ['2. Parts list', 'Display and base electronics, UK suppliers'],
             ['3. Pin map', 'Which Pi pins are used, and by what'],
             ['4. Inside the base', 'Layout, wedge, pole wiring'],
             ['Stages 1-8', 'SD card, stack, software, your content, Nano change, power, assembly, final test'],
             ['9. Day to day, and making changes later', 'Editing text, music and settings'],
             ['10. Troubleshooting', ''],
             ['11. What changed from the earlier base design', 'Corrections, rev C files'],
             ['Safety notes', ''],
             ['Appendix A', 'config.toml settings'],
             ['Appendix B', 'Nano sketch additions'],
             ['Appendix C', 'show.py listing']],
            [70 * mm, W_AVAIL - 70 * mm], zebra=False),
      Spacer(1, 8)]

# ---------------------------------------------------------------- 1 how it works
S += [P('1. How it works', h1), img('system.png', W_AVAIL),
      P('<b>Power.</b> One USB-C charger plugs into the back of the base. Your HUSB238 board (from the lighting build) sits '
        'in a pocket in the rear wall with its socket flush with the outside, and supplies 5 V to two fused branches: '
        '<b>F1</b> feeds the lighting through the pole (as in the lighting guide), and <b>F2</b> feeds the Raspberry Pi '
        'through its 5 V header pin. All grounds are joined, so the Pi and the Nano share a common ground through the pole.'),
      P('<b>Trigger.</b> A third wire runs down the pole from the Nano\'s spare <b>D0</b> pin to the Pi\'s <b>GPIO26</b> '
        '(physical pin 37), through a 1 kΩ resistor in the base. D0 is held <b>HIGH while the light show is running</b> '
        'and LOW when it stops. When the Pi sees the line go HIGH it plays the sequence once; if the line goes LOW part-way '
        'through (you pressed OFF, or the 2-hour auto-off), the screen fades out and the music stops.'),
      P('<b>Start-up.</b> The Pi takes roughly 30-60 seconds to boot after the charger is plugged in. Because the trigger '
        'is a level rather than a short pulse, if you switch the lights on before the Pi is ready it simply starts the '
        'sequence as soon as it has booted.'),
      P('<b>Idle.</b> Between shows the screen is black with the backlight off, so the smoked front looks like a solid '
        'black panel. Button A on the Display HAT Mini plays the sequence without the Nano (useful on the bench); once '
        'the stack is behind the smoked front you reach it through the back hatch of the wedge.'),
      CondPageBreak(120 * mm)]

# ---------------------------------------------------------------- 2 parts
S += [P('2. Parts list', h1),
      P('Prices are from The Pi Hut on 12 October 2026 where shown; others are marked "approx.". Two items were sold out '
        'when checked, so check stock (Pimoroni in Sheffield sells the Pimoroni parts directly too).', small),
      table([['Part', 'Qty', 'UK source', 'Price', 'Notes'],
             ['Raspberry Pi Zero 2 W', '1', 'The Pi Hut', '£14.40 (sold out when checked); £17.30 with header', 'The "WH" version with a soldered header is fine and saves Stage 2 step 1.'],
             ['2 x 20 male header, 2.54 mm', '1', 'The Pi Hut / Pimoroni', 'approx. £1', 'Not needed with the WH version.'],
             ['Pimoroni Display HAT Mini', '1', 'The Pi Hut', '£18.90', '2.0" 320 x 240 IPS screen, 4 buttons. Board 65.5 x 35 mm; 17 mm deep on a Pi Zero.'],
             ['Pimoroni Audio Amp SHIM (3 W mono)', '1', 'The Pi Hut / Pimoroni', '£10.50 (sold out at The Pi Hut when checked)', 'MAX98357A amplifier. Uses GPIO 18, 19 and 21.'],
             ['Mini Oval Speaker 8 Ω 1 W', '1', 'The Pi Hut', '£2.40', '30 x 20 x 5 mm, fits the 15 mm cavity. Replaces the earlier 4 Ω 3 W idea (about 20 mm deep, too deep).'],
             ['microSD card, 16 GB or larger', '1', 'any', 'approx. £6', 'A1 or better.'],
             ['Adafruit HUSB238 USB-C PD board', '1', 'already owned', '-', 'From the lighting build. Moves into the base wall pocket.'],
             ['Resettable fuse, 1.5 A hold (e.g. Bourns MF-R150)', '1', 'CPC / Rapid', 'approx. £0.50', 'F2, Pi branch. F1 for the lighting is from the lighting build.'],
             ['1 kΩ resistor, 0.25 W', '1', 'any', 'pennies', 'Inline in the yellow trigger wire.'],
             ['24 AWG stranded wire: red, black, yellow', 'approx. 1 m each', 'any', 'approx. £5', 'Silicone insulation is easiest to thread through the pole.'],
             ['JST-PH 3-pin plug and socket pair, pre-wired ("2.0mm Pitch 3-pin Cable Matching Pair - JST PH Compatible")', '1 (buy 2)', 'The Pi Hut', '£0.90', 'Polarised and latching, so it cannot go on backwards or work loose. The housing (about 8 x 4.5 mm) passes through the 10.2 mm pole hole when angled. A spare is useful.'],
             ['Heat-shrink, thin double-sided foam tape', '-', 'any', '-', ''],
             ['Small magnets, about 5 x 2 mm', '4', 'any', 'approx. £3', 'Two pairs to hold the wedge\'s back hatch.'],
             ['Black vinyl or matte black paint (optional)', '-', 'any', '-', 'To mask the board edges behind the smoked front.'],
             ['USB-C charger able to supply 5 V at 3 A, and a USB-C cable', '1', 'any', 'approx. £10-15', 'Most USB-C PD chargers of 15 W or more can. Replaces the separate lighting charger.'],
             ['Acrylic parts (rev C files), M3 x 30 bolts and nuts, rubber feet, acrylic cement, epoxy, Milliput', '-', 'Bay Plastics etc.', '-', 'From the base design. See Display_Base_Drawings.pdf.'],
             ['Carbon fibre tube, 10 mm OD, 8 mm bore', '1', 'already owned', '-', '']],
            [44 * mm, 13 * mm, 24 * mm, 31 * mm, W_AVAIL - 112 * mm]),
      Spacer(1, 4),
      P('<b>Tools:</b> soldering iron, multimeter, wire strippers, small hacksaw and needle file (for the tube notch), '
        'a computer with an SD card reader, and a fine-grit sanding block for the wedge bevel.', small),
      PageBreak()]

# ---------------------------------------------------------------- 3 pin map
S += [P('3. Pin map', h1), img('pinmap.png', W_AVAIL * 0.86),
      P('You only solder to three pins: <b>pin 2</b> (+5 V in), <b>pin 6</b> (GND) and <b>pin 37</b> (GPIO26, the trigger). '
        'Everything else in green and purple is taken by the Display HAT Mini and the Audio Amp SHIM through the header.'),
      note('<b>Correction:</b> earlier I listed GPIO 4, 23, 25 and 26 as free. <b>GPIO25 is not free</b>: the Display HAT Mini '
           'uses it for the screen\'s TE (tear effect) signal. GPIO26 is free and is the one used here; GPIO 4 and 23 are '
           'also spare.'),
      PageBreak()]

# ---------------------------------------------------------------- 4 inside the base
S += [P('4. Inside the base', h1), img('base_layout.png', W_AVAIL),
      P('<b>Pole.</b> The two pole blocks are glued to the <b>underside of the top plate</b>, so the tube is gripped for 15 mm '
        '(top plate plus two blocks). The tube carries on down and stands on the bottom plate, leaving a 5 mm gap under '
        'the blocks. A small notch in the bottom end of the tube lets the three wires out into that gap. The wires end '
        'in a JST-PH 3-pin plug with about 15 cm of slack (the service loop), so the model and pole can be lifted out: pull the '
        'tube up, draw the plug out through the pole hole, and unplug it.'),
      P('<b>Wedge.</b> The Pi stack sits inside the wedge with its screen pressed against the inside of the smoked front. '
        'Its wires, and the speaker wires, pass down through the cable slot in the top plate into the base. The wedge\'s '
        'back panel is not glued: it is a hatch held by small magnets, so you can reach the Pi, its SD card and button A.'),
      img('stack.png', W_AVAIL * 0.8),
      P('The stack, from the bottom: Pi Zero 2 W, Audio Amp SHIM pushed down over the header pins, then the Display HAT Mini '
        'on top. The three supply and trigger wires are soldered to the underside of the Pi\'s header.', cap),
      PageBreak()]

# ---------------------------------------------------------------- stages
S += stage(1, 'Prepare the SD card', 'a Raspberry Pi that joins your Wi-Fi and that you can log in to from your computer.',
           ['On your computer, install <b>Raspberry Pi Imager</b> from raspberrypi.com/software.',
            'Choose the device <b>Raspberry Pi Zero 2 W</b>, the operating system <b>Raspberry Pi OS Lite (64-bit)</b> '
            '(under "Raspberry Pi OS (other)"), and your microSD card.',
            'When Imager offers to customise the settings, set the hostname to <b>starshow</b>, choose a username and password, '
            'enter your Wi-Fi name and password, set the country to GB, and turn on <b>SSH</b> with password login.',
            'Write the card, then put it in the Pi.',
            'For bench work only, power the Pi from a phone charger plugged into the micro-USB port marked <b>PWR IN</b>. '
            'Wait about two minutes for the first boot.',
            'On your computer, open a terminal (PowerShell on Windows) and log in:'],
           ['<font face="DVM">ssh yourname@starshow.local</font> logs in (accept the fingerprint question the first time).',
            'If it cannot find starshow.local, check your router\'s device list for the Pi\'s address and use that instead.'],
           extra=[code('ssh yourname@starshow.local')])

S += stage(2, 'Build the stack', 'Pi, amplifier and screen fitted together, with the supply and trigger wires attached.',
           ['If your Pi has no header, solder the 2 x 20 header on, long pins up, on the component side. Keep each joint small.',
            'Cut about 25 cm each of red, black and yellow wire. Solder <b>red to pin 2</b>, <b>black to pin 6</b> and '
            '<b>yellow to pin 37</b>, on the <b>underside</b> of the board (see the pin map; pin 1 has a square pad). '
            'Cover the loose ends with tape or heat-shrink for now: the red wire is live whenever the Pi is powered.',
            'Push the Audio Amp SHIM down over the header pins as far as it will go, lining up its pin-1 marking with pin 1 on the Pi.',
            'Push the Display HAT Mini onto the header. Check nothing metal on the HAT\'s underside touches the top of the SHIM.',
            'Cut the small plug off the speaker lead, strip about 5 mm, and push the two wires into the SHIM\'s speaker '
            'terminals. Either way round is fine.'],
           ['Each header joint is shiny and cone-shaped, with no bridges between pins.',
            'The three wires are on pins 2, 6 and 37 (count twice).',
            'The stack is about 17 mm thick and the HAT sits level.'])

S += stage(3, 'Install the software', 'the sequence plays on the screen, with sound, when you press button A.',
           ['Power the Pi from the phone charger again. On your computer, open a terminal in the folder that contains the '
            '<font face="DVM">pi</font> folder from this pack and copy it across:',
            'Log in, go to the folder and run the installer. It enables SPI for the screen, sets up the Audio Amp SHIM, '
            'installs the screen driver and sets the show to start at boot. On a Zero it can take 10-20 minutes.',
            'When it finishes, reboot with <font face="DVM">sudo reboot</font> and log in again after a minute or two.',
            'Check the sound card and the service, then play a test tone:',
            'Press <b>button A</b> on the Display HAT Mini. The placeholder sequence should play: a "YOUR LOGO" box '
            'shrinking away, the ship card, the placeholder crawl and the credits. There is no music yet.'],
           ['<font face="DVM">aplay -l</font> lists a card called <b>sndrpihifiberry</b>.',
            '<font face="DVM">systemctl status starshow</font> says <b>active (running)</b>.',
            'The test tone is heard from the speaker.',
            'The picture is the right way up for how the stack will sit in the wedge. If not, set '
            '<font face="DVM">flip_180 = true</font> in config.toml (Stage 4 shows how to edit it).',
            'Motion looks smooth. If it judders, try <font face="DVM">fps = 20</font> in config.toml.'],
           extra=[code('scp -r pi yourname@starshow.local:~/starshow\n\n'
                       'ssh yourname@starshow.local\n'
                       'cd ~/starshow\n'
                       'chmod +x install.sh\n'
                       'sudo ./install.sh\n'
                       'sudo reboot\n\n'
                       '# after the reboot:\n'
                       'aplay -l\n'
                       'systemctl status starshow\n'
                       'sudo systemctl stop starshow\n'
                       'speaker-test -D plughw:CARD=sndrpihifiberry,DEV=0 -c 2 -t sine -f 440 -l 1\n'
                       'sudo systemctl start starshow')])

S += stage(4, 'Add your logo, music and crawl text', 'the sequence shows your own content, name and build date.',
           ['Copy your logo (a PNG, ideally with a transparent background) and your music (mp3 or wav) into the '
            '<font face="DVM">assets</font> folder on the Pi. Name them <font face="DVM">logo.png</font> and '
            '<font face="DVM">theme.mp3</font>, or change the names in config.toml.',
            'Edit <font face="DVM">crawl.txt</font>: replace the placeholder text with your own. A line starting '
            '<font face="DVM">--</font> is a small centred heading, <font face="DVM">==</font> a large title, and each '
            'other block of lines becomes one justified paragraph.',
            'Edit <font face="DVM">config.toml</font>: put your name and the build date in the <b>[credits]</b> lines, '
            'check the <b>[ship]</b> lines (credits lines written as <font face="DVM">Role | NAME</font> appear in two columns), and set the volume. Appendix A lists every setting.',
            'Restart the show and press button A to see the result.',
            'Optional: you can preview the whole sequence on your computer without the Pi. With Python 3.11 or later, '
            'numpy and Pillow installed, run show.py with --preview to write every frame as a PNG, or --timings to see how '
            'long each part lasts.'],
           ['Your logo, ship card, crawl and credits all appear, with no "YOUR NAME" or placeholder text left.',
            'The music starts with the logo and is comfortably loud without crackling (keep volume at 0.7 or below).',
            'The whole sequence lasts about 1.5-2 minutes (more crawl text makes it longer; raise <font face="DVM">speed</font> to shorten it).'],
           extra=[code('# from your computer:\n'
                       'scp logo.png theme.mp3 yourname@starshow.local:~/starshow/assets/\n\n'
                       '# on the Pi:\n'
                       'nano ~/starshow/crawl.txt        # Ctrl+O to save, Ctrl+X to exit\n'
                       'nano ~/starshow/config.toml\n'
                       'sudo systemctl restart starshow\n\n'
                       '# optional, on your computer, inside the pi folder:\n'
                       'python3 show.py --timings\n'
                       'python3 show.py --preview frames --preview-fps 2')])

S += stage(5, 'Add the trigger to the Nano and bench-test it', 'pressing 1 in the phone app starts the sequence, and pressing 2 fades it out.',
           ['In the lighting project, open <font face="DVM">main_nano_esp32.ino</font> and make the four small additions '
            'from <font face="DVM">nano/display_trigger_snippet.ino</font> (Appendix B): the pin definition, two lines in '
            '<font face="DVM">setup()</font>, one line at the end of <font face="DVM">startShow()</font> and one at the start '
            'of <font face="DVM">stopShow()</font>. Upload as usual and commit the change to your lighting repository.',
            'With a multimeter between the Nano\'s D0 and GND: about 0 V when idle, about 3.3 V after pressing 1 in the app, '
            'and back to 0 V after pressing 2.',
            'Bench link: with the Pi on its phone charger and the Nano on its own USB supply, connect a jumper from Nano '
            '<b>GND</b> to the Pi\'s <b>black</b> wire, and from Nano <b>D0</b> through the <b>1 kΩ resistor</b> to the '
            'Pi\'s <b>yellow</b> wire. Leave the red wire unconnected.',
            'Press 1 in the app: the lights start and the sequence plays. Let it finish, press 2, then press 1 again '
            'and this time press 2 part-way through: the screen fades out within about a second and the music stops.'],
           ['D0 reads about 3.3 V while the show runs and about 0 V otherwise.',
            'The sequence starts within a fraction of a second of pressing 1.',
            'Pressing 2 part-way through fades the screen and stops the music.',
            'Never join the two boards\' +5 V lines while each has its own USB supply.'])

S += stage(6, 'Wire the power in the base', 'both 5 V branches measure correctly before anything is connected to them.',
           ['Do this with spacer 2 loose on the bench, before the base is stacked.',
            'Leave the HUSB238\'s voltage setting at the default <b>5 V</b>. Never select a higher voltage: it would damage '
            'the Pi, the Nano and the LEDs. With the lights, Pi and speaker together the load can approach 1.5-2 A, more '
            'than the board\'s default 1 A request; Adafruit\'s guide for the board explains its current-request jumpers.',
            'Slide the board into spacer 2\'s rear pocket so the USB-C socket\'s face is flush with the outside edge. '
            'Epoxy it in place, keeping glue out of the socket, so plugging in a cable cannot push it inwards.',
            'Solder the red and black supply wires directly to the board\'s V+ and GND pads (the terminal block is too tall '
            'for the 15 mm cavity).',
            'Make the joints shown in the base diagram: +5 V through <b>F1</b> to the pole\'s red wire and through <b>F2</b> '
            'to the Pi\'s red wire; all blacks joined; the 1 kΩ resistor inline in the yellow wire. Heat-shrink every joint.',
            'Solder the <b>socket</b> half of the JST-PH pair (the half with no exposed metal) onto the base side of the pole wires, '
            'leaving about 15 cm of slack. The base side is live whenever the charger is plugged in, so it must be the shrouded half. '
            'Match the colours straight through (red to red, black to black, yellow to the third wire), note which wire is in which position, and heat-shrink each joint.'],
           ['With nothing connected to the outputs, plug in the charger: the Pi branch and the pole branch each read about '
            '5.0 V on the multimeter, the right way round.',
            'Nothing gets warm after a few minutes.',
            'Unplug the charger. Unplug the Pi\'s phone charger, connect the Pi\'s red and black to the base supply, '
            'plug the charger back in and check the Pi boots and button A still works.',
            '<b>From now on, never plug anything into the Pi\'s micro-USB port while the base supply is connected.</b>'])

S += stage(7, 'Assemble the base and the wedge', 'the base is closed, the wedge is fitted, and the screen sits centred behind the smoked front.',
           ['Peel the protective film from the inner faces only. Leave it on the gloss top face until the very end.',
            'Glue the speaker under the top plate, centred on the grille, with a ring of thin foam tape round its rim so the '
            'sound comes out through the grille rather than into the cavity.',
            'Glue the two pole blocks to the underside of the top plate, holes lined up with the pole hole, using the carbon '
            'tube wrapped in one layer of PTFE tape as an alignment pin (acrylic assembly guide, step 5). Do not grease it.',
            'Stack bottom plate, spacer 1, spacer 2 (with the HUSB238), spacer 3 and top plate. Feed the Pi\'s three wires '
            'and the speaker wires up through the cable slot, and leave the JST-PH socket and its slack just below the pole hole. '
            'Fit the four M3 bolts (acrylic assembly guide, step 7). Do not glue the layers, so the base can be opened later.',
            'Build the wedge: sand the smoked front\'s bottom edge to a 30° bevel, then glue the two sides, the top and the '
            'front together (drawing page 4). Do not glue the back panel: fix two magnets to it and two to the wedge so it '
            'works as a hatch.',
            'Glue the wedge to the top plate over the cable slot, 25 mm from the nose end and 15 mm from the front edge.',
            'Optional: stick black vinyl on the inside of the smoked front, leaving a window of about 41 x 31 mm for the screen.',
            'Mount the stack with thin double-sided foam tape on the HAT\'s board, not the screen, with the screen pressed '
            'against the smoked front and centred. Its bottom edge sits about 11 mm up the slope (drawing page 4).'],
           ['No wire is pinched between layers, and the hatch closes.',
            'With the charger plugged in and button A pressed (through the hatch), the sequence is visible and centred through the smoked front.',
            'Between shows the front looks like plain black.'])

S += stage(8, 'Fit the pole and the model, then test everything', 'the full system works from the phone app, and the SD card is protected.',
           ['Cut the carbon tube to about 220 mm (trim later). File a notch about 4 x 4 mm into one end for the wires. '
            'Wear a dust mask and work over a damp cloth.',
            'Thread the three wires from the hull (+5 V, GND and D0, from the lighting build) down the tube and out of the '
            'notch, and solder on the <b>plug</b> half of the JST-PH pair, wire for wire in the same positions as the base side. '
            'Check with a multimeter that +5 V, GND and D0 each come out on the matching pin before plugging it in.',
            'Pull the base\'s plug up through the pole hole, connect the two halves, push the connector and slack back down '
            'through the hole, then slide the tube in until it stands on the bottom plate.',
            'Fit the model onto the pole using the hull socket from the earlier mounting steps. Epoxy it only once everything has passed the checks below.',
            'Plug in the charger and wait about a minute. Press 1 in the app: the lights and the sequence should start together.',
            'Leave it running for at least 30 minutes, then press 2.',
            'Protect the SD card: run <font face="DVM">sudo raspi-config</font>, choose <b>Performance Options</b>, then '
            '<b>Overlay File System</b>, answer <b>Yes</b> to enable it and Yes to making the boot partition read-only, and '
            'reboot. This stops the card being damaged when the charger is unplugged without shutting down.'],
           ['Lights and sequence start together from the app; pressing 2 fades both out.',
            'Switching on before the Pi has booted still works: the sequence starts once the Pi is ready.',
            'After 30 minutes nothing in the base or wedge is more than warm.',
            'The overlay file system is enabled (raspi-config shows it as enabled).'])

# ---------------------------------------------------------------- 9 day to day
S += [CondPageBreak(70 * mm), P('9. Day to day, and making changes later', h1),
      P('Plug in the charger, wait for the Pi to boot, and use the phone app as before: 1 starts the lights and the '
        'sequence, 2 ends both. Unplugging the charger is fine once the overlay file system is on.'),
      P('<b>To change the text, music or settings later</b>, the overlay file system has to be switched off first, '
        'because while it is on, any change is lost at the next reboot:'),
      code('ssh yourname@starshow.local\n'
           'sudo raspi-config        # Performance Options > Overlay File System > No (both), then reboot\n'
           '# ...log in again, edit or copy files as in Stage 4...\n'
           'sudo systemctl restart starshow    # check it, then switch the overlay back on and reboot'),
      P('If the Pi will not join your Wi-Fi any more (for example, a new router), open the hatch, take the stack out and '
        're-image the SD card as in Stage 1, then repeat Stages 3 and 4 with your saved files.')]

# ---------------------------------------------------------------- 10 troubleshooting
S += [CondPageBreak(60 * mm), P('10. Troubleshooting', h1),
      table([['Symptom', 'Check'],
             ['Screen stays dark when button A is pressed', 'Run <font face="DVM">systemctl status starshow</font> and <font face="DVM">journalctl -u starshow -n 50</font> for errors. Re-run install.sh if SPI or the driver is missing.'],
             ['Picture upside down', 'Set <font face="DVM">flip_180 = true</font> in config.toml and restart.'],
             ['No sound', '<font face="DVM">aplay -l</font> must show sndrpihifiberry; config.txt must contain <font face="DVM">dtoverlay=hifiberry-dac</font>; the file name in [audio] must match; try the speaker-test command from Stage 3.'],
             ['Sound distorts', 'Lower <font face="DVM">volume</font> to 0.5-0.6. The speaker is rated 1 W.'],
             ['Sequence does not start with the lights', 'Measure D0 (Stage 5). Check the yellow wire and resistor, the JST-PH connector, and that the grounds are joined. Wait until the Pi has finished booting.'],
             ['Screen fades out straight away', 'The trigger line is dropping out: a loose plug or broken yellow wire.'],
             ['Movement judders', 'Lower <font face="DVM">fps</font> to 20 in config.toml.'],
             ['Pi restarts when the lights come on', 'The supply cannot keep up: check the charger can supply 5 V at 3 A and see the HUSB238 note in Stage 6.'],
             ['Edits disappear after a reboot', 'The overlay file system is on: see section 9.']],
            [55 * mm, W_AVAIL - 55 * mm])]

# ---------------------------------------------------------------- 11 changes
S += [CondPageBreak(60 * mm), P('11. What changed from the earlier base design', h1),
      P('Writing this guide against real part sizes showed four problems with the files sent for quotation. The rev C cut files '
        'and drawings in this pack fix them; send the rev C set to the fabricator in place of the earlier one.'),
      table([['Change', 'Why'],
             ['Display wedge enlarged: 45 mm tall (was 36), 52 mm deep, 60° slope; front panel now 90 x 55.4 mm', 'The Pi + Display HAT Mini stack is 35 x 17 mm (The Pi Hut\'s figures) and would not fit inside the old wedge at that angle.'],
             ['Spacer 2: 25 mm pocket through the rear wall (was a 9.5 mm notch)', 'The wall is 15 mm thick, so a USB-C plug could not reach a socket behind it, and round panel-mount sockets need a thinner panel. The HUSB238 board now sits in the wall with its socket flush. The 25 mm assumes the socket is on the board\'s 24.5 mm edge: measure yours.'],
             ['Cable slot moved behind the stack', 'So the wires drop straight out of the back of the Pi.'],
             ['Two pole blocks (was three), glued under the top plate', 'Three blocks filled the cavity and trapped the pole wires at the bottom of the tube.'],
             ['8 Ω 1 W slim speaker (no file change)', '4 Ω 3 W speakers are about 20 mm deep; the cavity is 15 mm.'],
             ['Trigger is a level, not a pulse', 'A Pi that boots late still starts the sequence, and the display stops when the lights go off.'],
             ['GPIO26 for the trigger, not GPIO25', 'GPIO25 is used by the Display HAT Mini.'],
             ['JST-PH 3-pin connector on the pole wires (was a 2.54 mm Dupont plug)', 'JST-PH is polarised and latches, so it cannot be fitted backwards (which would put 5 V onto the trigger pins) or shake loose.'],
             ['Trigger from Nano D0, not A2', 'A2 is now used for accent lighting. D0 is free; D1 is avoided because it sends start-up messages at power-on.']],
            [70 * mm, W_AVAIL - 70 * mm])]

# ---------------------------------------------------------------- safety
S += [CondPageBreak(50 * mm), P('Safety notes', h1),
      P('• Feeding 5 V into header pin 2 bypasses the Pi\'s own input protection. That is why F2 is there: do not leave it out.<br/>'
        '• Never connect the Pi\'s micro-USB, or the Nano\'s USB, while the base supply is connected.<br/>'
        '• Never set the HUSB238 to anything other than 5 V.<br/>'
        '• Carbon fibre dust irritates skin and lungs: cut it with a mask on and the dust kept damp.<br/>'
        '• Acrylic cement and epoxy: work in a ventilated room and follow the instructions on the tube.<br/>'
        '• Do every electrical check before gluing or closing anything up.')]

# ---------------------------------------------------------------- appendix A
S += [PageBreak(), P('Appendix A - config.toml settings', h1),
      P('Edit with <font face="DVM">nano ~/starshow/config.toml</font>, then <font face="DVM">sudo systemctl restart starshow</font>. '
        'Colours are [red, green, blue], 0-255; times are in seconds.', small),
      table([['Section', 'Setting', 'Default', 'What it does'],
             ['[hardware]', 'trigger_gpio', '26', 'BCM pin the Nano\'s D0 wire is on (physical pin 37).'],
             ['', 'test_button_gpio', '5', 'Display HAT Mini button A: plays the sequence without the Nano.'],
             ['', 'fps', '25', 'Frames per second. Lower it if the motion judders.'],
             ['', 'flip_180', 'false', 'Turn the picture upside down.'],
             ['[audio]', 'file', 'assets/theme.mp3', 'Your music (mp3 or wav). "" for silence.'],
             ['', 'volume', '0.6', '0.0 to 1.0. Keep at or below 0.7 for the 1 W speaker.'],
             ['', 'device', 'plughw:CARD=sndrpihifiberry,DEV=0', 'The amplifier\'s sound card name, as listed by aplay -l.'],
             ['', 'start_with', 'logo', 'Which part the music starts with.'],
             ['[intro]', 'text, seconds, colour, size', '"" (off)', 'An optional line of your own words before the logo.'],
             ['[logo]', 'file, seconds, end_scale', 'assets/logo.png, 8, 0.04', 'Your logo, how long it takes to shrink away, and how small it gets.'],
             ['[ship]', 'title, lines, seconds, line_delay, sizes, colours', 'see file', 'The ship card. Each entry in lines is one line; "" is a gap.'],
             ['[crawl]', 'file, font', 'crawl.txt, ""', 'The crawl text file, and an optional .ttf font of your choice.'],
             ['', 'speed', '22', 'How fast the text moves away. Higher is faster and shorter.'],
             ['', 'text_size, title_size, heading_size', '20, 30, 18', 'Text sizes on the flat page before the tilt.'],
             ['', 'horizon, end_distance', '16, 60', 'Where the text vanishes, and when the crawl fades out.'],
             ['[credits]', 'lines', 'see file', '"== text" large line, "-- text" small heading, "Role | NAME" two columns like the film credits, plain text a centred name, "" a gap.'],
             ['', 'colour, heading_colour', '[140, 212, 224], [128, 192, 204]', 'Light blue, matched to the film credits. Roles and headings are slightly dimmer.'],
             ['', 'speed, hold_last', '24, 3', 'Roll speed in pixels per second, and the pause at the end.']],
            [20 * mm, 40 * mm, 38 * mm, W_AVAIL - 98 * mm])]

# ---------------------------------------------------------------- appendix B
S += [PageBreak(), P('Appendix B - Nano sketch additions', h1),
      P('From <font face="DVM">nano/display_trigger_snippet.ino</font>. These go in the lighting project\'s '
        '<font face="DVM">main_nano_esp32.ino</font>.', small),
      Preformatted(open(os.path.join(ROOT, 'nano', 'display_trigger_snippet.ino'), encoding='utf-8').read(), codest)]

# ---------------------------------------------------------------- appendix C
S += [PageBreak(), P('Appendix C - show.py', h1),
      P('The program that runs on the Pi. It is commented throughout; you should not need to edit it, since everything '
        'adjustable is in config.toml and crawl.txt.', small),
      Preformatted(open(os.path.join(ROOT, 'pi', 'show.py'), encoding='utf-8').read(), codest)]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm, bottomMargin=16 * mm,
                      title='Star Destroyer display base - build guide', author='')
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
doc.addPageTemplates([PageTemplate(id='p', frames=[frame], onPage=on_page)])
doc.build(S)
print('wrote', os.path.abspath(OUT))
