"""Build Parthav's slides (motion & adaptability) as a PowerPoint file.

Usage (from the repo root):  python presentation/build_pptx.py
Needs: python-pptx. Fonts: League Spartan (headings) and Outfit (body), both free on Google Fonts.
Speaker notes are read from PRESENTATION_SCRIPT.md, so edit the script there and rebuild.
"""
import os, re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, 'figures')
OUT = os.path.join(ROOT, 'presentation', 'Motion_and_Adaptability_Parthav.pptx')

# ---- look: grey minimal, League Spartan headings, Outfit body ----------------------------
BG, BG2, CARD = '212121', '2A2927', '2F2E2B'
INK, MUTED, DIM = 'F3F1EB', 'B8B4AA', '8F8B83'
PAPER, PAPER_INK, PAPER_MUTED = 'EEEBE4', '1F1E1C', '55524B'
PANEL = 'F7F6F2'
HEAD, BODY = 'League Spartan', 'Outfit'
SYMBOLS = set('→≥μρ')          # not in either font: these characters are set in Arial
M, W = 0.89, 11.556             # side margin and content width (inches) on a 13.333 x 7.5 slide

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def rgb(h):
    return RGBColor.from_string(h)


def new_slide(bg):
    s = prs.slides.add_slide(BLANK)
    f = s.background.fill
    f.solid()
    f.fore_color.rgb = rgb(bg)
    return s


def add_runs(p, text, font, size, color, bold):
    """Add text to paragraph p, switching to Arial for characters the fonts lack.
    **double stars** mark bold spans."""
    for k, part in enumerate(re.split(r'\*\*', text)):
        b = bold or (k % 2 == 1)
        for chunk in re.findall(r'[→≥μρ]+|[^→≥μρ]+', part):
            r = p.add_run()
            r.text = chunk
            r.font.name = 'Arial' if chunk[0] in SYMBOLS else font
            r.font.size = Pt(size)
            r.font.bold = b
            r.font.color.rgb = rgb(color)


def text(s, x, y, w, h, lines, font=BODY, size=16, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.15, gap=0, name=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate([lines] if isinstance(lines, str) else lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        if i and gap:
            p.space_before = Pt(gap)
        add_runs(p, line, font, size, color, bold)
    return tb


def box(s, x, y, w, h, fill, name=None):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = min(0.12 / min(w, h), 0.5)
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    sh.shadow.inherit = False
    if name:
        sh.name = name
    return sh


def figure(s, path, x, y, img_w, aspect, alt):
    pad = 0.17
    img_h = img_w / aspect
    box(s, x, y, img_w + 2 * pad, img_h + 2 * pad, PANEL, name='Figure panel')
    pic = s.shapes.add_picture(os.path.join(FIG, path), Inches(x + pad), Inches(y + pad), Inches(img_w), Inches(img_h))
    pic._element.nvPicPr.cNvPr.set('descr', alt)
    return y + img_h + 2 * pad


def header(s, page=None, dark=True):
    col = INK if dark else PAPER_INK
    text(s, M, 0.39, 6, 0.3, 'CS 690K · Robot Dynamics', HEAD, 12, col, True, name='Course label')
    text(s, 13.333 - M - 4, 0.39, 4, 0.3, page or '2026', HEAD, 12, col, True, PP_ALIGN.RIGHT, name='Page label')


def title(s, y, t, color=INK):
    text(s, M, y, W, 0.75, t, HEAD, 40, color, True, spacing=1.0, name='Title')


def card(s, x, y, w, h, head, desc, head_size=28, desc_size=15):
    box(s, x, y, w, h, CARD, name='Card')
    text(s, x + 0.3, y + 0.28, w - 0.6, 0.55, head, HEAD, head_size, INK, True, spacing=1.0)
    text(s, x + 0.3, y + 0.28 + head_size / 72 + 0.22, w - 0.6, h - 0.9, desc, BODY, desc_size, MUTED)


def notes(s, body):
    s.notes_slide.notes_text_frame.text = body


# ---- speaker notes from the script ------------------------------------------------------------
script = open(os.path.join(ROOT, 'PRESENTATION_SCRIPT.md'), encoding='utf-8').read()
NOTES = [blk.split('\n', 1)[1].strip() for blk in re.split(r'^## Slide \d+: ', script, flags=re.M)[1:]]

# 1. Title ---------------------------------------------------------------------------------------
s = new_slide(BG)
header(s)
text(s, M, 2.15, 11.3, 2.45, 'Design and Optimization of a Spring-Actuated Linkage Mechanism for a Robotic Gripper.',
     HEAD, 52, INK, True, spacing=0.95, name='Title')
text(s, M, 4.85, 8, 0.5, 'Parthav & Tilden', HEAD, 22, MUTED, True, name='Authors')

# 2. Pinch vs wrap -------------------------------------------------------------------------------
s = new_slide(BG2)
header(s, '02')
title(s, 1.85, 'A pinch can slip. A wrap holds.')
text(s, M, 2.7, 10.4, 0.7, 'Most simple grippers squeeze an object between two fingertips. Our finger can also bend '
     'around the object, and a spring decides when.', size=18, color=MUTED)
cw = (W - 0.25) / 2
card(s, M, 3.7, cw, 1.85, 'Pinch', 'Two fingertips squeeze from the sides. Quick and simple, but a round or heavy '
     'object can slide out.')
card(s, M + cw + 0.25, 3.7, cw, 1.85, 'Wrap', 'The finger curls around the object and touches it in two places. '
     'The object is trapped and can’t slip.')

# 3. Mechanism -----------------------------------------------------------------------------------
s = new_slide(BG)
header(s, '03')
title(s, 0.95, 'One motor. A spring decides when to curl.')
bottom = figure(s, 'fig1_mechanism.png', M, 1.8, 10.0, 2600 / 880,
                'Three snapshots of design C1: free closing, first contact with an 85 mm object, then the fingertip wrapping around it')
sw = (10.34 - 2 * 0.3) / 3
steps = [('1. Close', 'The spring acts like a solid bar, so the whole finger swings in as one piece.'),
         ('2. Touch', 'The object stops the lower finger. If it pushes hard enough, the spring gives.'),
         ('3. Curl', 'The motor keeps turning, and now it curls the fingertip around the object.')]
for i, (n, t) in enumerate(steps):
    x = M + i * (sw + 0.3)
    ln = s.shapes.add_connector(1, Inches(x), Inches(bottom + 0.22), Inches(x + sw), Inches(bottom + 0.22))
    ln.line.color.rgb = rgb('3E3D39')
    ln.line.width = Pt(1.5)
    text(s, x, bottom + 0.33, sw, 0.3, n, HEAD, 15, INK, True)
    text(s, x, bottom + 0.65, sw, 0.55, t, BODY, 13, MUTED)

# 4. Eight links ---------------------------------------------------------------------------------
s = new_slide(BG2)
header(s, '04')
title(s, 1.05, 'Eight lengths decide everything.')
text(s, M, 1.9, 10.4, 0.7, 'The finger is a chain of links. Change one length and the finger moves differently. '
     'My job was to find the lengths that wrap the most objects.', size=18, color=MUTED)
links = [('a', 'Crank', 'Turned by the motor'), ('b', 'Coupler', 'The spring link'),
         ('c', 'Rocker arm', 'Where it grabs the finger'), ('d', 'Ground', 'Gap between palm pivots'),
         ('Lp', 'Lower finger', 'First segment'), ('Ld', 'Fingertip', 'Second segment'),
         ('h', 'Link 6', 'Pushes the fingertip'), ('g', 'Tip lever', 'What link 6 pushes on')]
gw = (W - 3 * 0.2) / 4
for i, (sym, nm, d) in enumerate(links):
    x, y = M + (i % 4) * (gw + 0.2), 2.9 + (i // 4) * 1.65
    box(s, x, y, gw, 1.45, CARD, name='Link card')
    text(s, x + 0.25, y + 0.2, gw - 0.5, 0.5, sym, HEAD, 30, INK, True, spacing=1.0)
    text(s, x + 0.25, y + 0.72, gw - 0.5, 0.3, nm, HEAD, 15, INK, True)
    text(s, x + 0.25, y + 1.02, gw - 0.5, 0.3, d, BODY, 13, MUTED)
text(s, M, 6.25, W, 0.3, 'Every label and output is defined in PARAMETERS.md in the repo.', size=12, color=MUTED)

# 5. Switching -----------------------------------------------------------------------------------
s = new_slide(BG)
header(s, '05')
title(s, 1.15, 'The object has to push past the spring.')
figure(s, 'fig4_switching_condition.png', 13.333 - M - 6.3, 2.15, 5.96, 1500 / 920,
       'Switch-force ratio rho against contact distance s for designs B0, C1 and C2, all inside the 0.3 to 3 window')
lw = 13.333 - 2 * M - 6.3 - 0.5
text(s, M, 2.35, lw, 0.85, 'The finger only curls if the object pushes harder than the spring holds back.', size=17, color=MUTED)
text(s, M, 3.35, lw, 0.6, 'F · s ≥ P · c · sin μ', HEAD, 28, INK, True)
text(s, M, 4.1, lw, 0.7, ['**F** push from the object · **s** where it touches',
                          '**P** spring strength · **c** rocker arm · **μ** link angle'], size=14, color=MUTED)
text(s, M, 4.95, lw, 1.0, '**ρ = c · sin μ / s** says how hard the push must be, compared with the spring. '
     'Between 0.3 and 3 works well.', size=14, color=MUTED)

# 6. Maps ----------------------------------------------------------------------------------------
s = new_slide(BG2)
header(s, '06')
title(s, 0.95, 'We tested 594 virtual objects.')
text(s, M, 1.75, 10.4, 0.7, 'Round objects 15–100 mm wide, at every height above the palm. Dark blue means a secure '
     'wrap. It only shows up in one narrow band.', size=18, color=MUTED)
figure(s, 'fig3_adaptability_maps.png', M, 2.55, 9.6, 2400 / 920,
       'Outcome maps for designs B0, C1 and C2 by object diameter and height; enclosing wraps cover 6, 19 and 14 percent of the grid')

# 7. Headline ------------------------------------------------------------------------------------
s = new_slide(PAPER)
header(s, '07', dark=False)
text(s, M, 2.1, W, 2.1, '6% → 19%', HEAD, 140, PAPER_INK, True, spacing=0.9, name='Headline number')
text(s, M, 4.45, 10.2, 0.8, 'Just by picking better lengths, the finger securely wraps three times as many objects. '
     'It also handles objects sitting 41 mm higher or lower, up from 14 mm.', size=18, color=PAPER_MUTED)

# 8. Trade-offs table ----------------------------------------------------------------------------
s = new_slide(BG)
header(s, '08')
title(s, 0.95, 'No single design wins everything.')
text(s, M, 1.75, 10.4, 0.7, 'I optimized for four different goals. Each design is best at something and pays for it '
     'somewhere else.', size=18, color=MUTED)
rows = [('What we measured', 'B0', 'C1', 'C2', 'C3', 'C4'),
        ('Objects wrapped (%)', '6', '19*', '14', '19*', '6'),
        ('Sizes it can wrap (%)', '39', '39', '61*', '39', '11'),
        ('Smallest object wrapped (mm)', '70', '70', '50*', '70', '95'),
        ('Height range tolerated (mm)', '14', '41', '18', '40', '43*'),
        ('Spring travel needed (mm)', '6*', '25', '13', '24', '14')]
tbl = s.shapes.add_table(len(rows), 6, Inches(M), Inches(2.85), Inches(W), Inches(0.5 * len(rows))).table
tbl._tbl.tblPr.find(qn('a:tableStyleId')).text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'  # no style, no grid
tbl.columns[0].width = Inches(W * 0.4)
for j in range(1, 6):
    tbl.columns[j].width = Inches(W * 0.12)
for i, row in enumerate(rows):
    tbl.rows[i].height = Inches(0.5)
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = rgb(CARD if i == 0 else (BG if i % 2 else '262624'))
        c.margin_left = c.margin_right = Inches(0.15)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
        best = val.endswith('*')
        add_runs(p, val.rstrip('*'), BODY, 15, INK if (i == 0 or best) else DIM, i == 0 or best)
text(s, M, 6.05, W, 0.35, 'B0 original · C1 most wraps · C2 most sizes · C3 reliable switch · C4 big objects. '
     'Bright bold = best in row.', size=12, color=MUTED)

# 9. What we learned -----------------------------------------------------------------------------
s = new_slide(BG2)
header(s, '09')
title(s, 1.35, 'What we learned.')
cw = (W - 0.25) / 2
cards = [('Wraps need the right height', 'The object has to sit just below the knuckle. Higher gives a pinch, lower gives no tip contact.'),
         ('Small objects are hard', 'No design wraps anything under 50 mm. The finger can’t close in far enough.'),
         ('The spring link must be precise', 'Make coupler b 15% shorter and wrapping disappears. The fingertip lengths barely matter.'),
         ('Next: the spring', 'Our best designs need up to 25 mm of spring travel. Tilden sizes that spring and checks the grip forces.')]
for i, (h, d) in enumerate(cards):
    card(s, M + (i % 2) * (cw + 0.25), 2.3 + (i // 2) * 2.0, cw, 1.75, h, d, head_size=20)

for slide, body in zip(prs.slides, NOTES):
    notes(slide, body)
assert len(NOTES) == len(prs.slides), (len(NOTES), len(prs.slides))
prs.core_properties.title = 'Design and Optimization of a Spring-Actuated Linkage Mechanism for a Robotic Gripper'
prs.core_properties.author = 'Parthav & Tilden'
prs.save(OUT)
print('wrote', OUT)
