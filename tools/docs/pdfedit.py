"""Small in-place editing helpers for the original PDFs (PyMuPDF).

Everything works on the text that is already on the page: it finds the
original line, removes just that text (backgrounds, table lines and drawings
stay), and writes the new text in the same font, size, colour and position.
"""
import re
import pymupdf

# The originals use Helvetica (ReportLab pages) and Liberation Sans (Chrome
# pages, metrically identical to Helvetica), plus Courier for code.
FONTS = {(False, False): "helv", (True, False): "hebo", (False, True): "cour", (True, True): "cobo"}


def _font(span):
    bold = "Bold" in span["font"] or bool(span["flags"] & 16)
    mono = "Courier" in span["font"]
    return FONTS[(bold, mono)]


def _rgb(c):
    return ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255


def _lines(page):
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if l["spans"]:
                yield l, "".join(s["text"] for s in l["spans"])


def _erase(page, rect):
    page.add_redact_annot(rect, fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)


def _shrink(r):
    # stay inside the glyph box so neighbouring text on the same line survives
    return pymupdf.Rect(r.x0 + 0.3, r.y0 + 1, r.x1 - 0.3, r.y1 - 1)


def _hits(page, old, whole_line=False):
    """Rects (with the span at their start) of each exact, case-sensitive
    occurrence of `old` inside one line, using per-character boxes."""
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            chars = [(c, s) for s in l["spans"] for c in s["chars"]]
            text = "".join(c["c"] for c, _ in chars)
            if whole_line and text.strip() != old:
                continue
            i = 0
            while (i := text.find(old, i)) >= 0:
                seg = chars[i:i + len(old)]
                r = pymupdf.Rect(seg[0][0]["bbox"])
                for c, _ in seg:
                    r |= pymupdf.Rect(c["bbox"])
                out.append((r, seg[0][1], seg[0][0]["origin"]))
                i += len(old)
    return out


def swap(page, old, new, nth=None, bold=None, size=None, whole_line=False):
    """Replace a single-line piece of text (it may span bold/plain runs),
    keeping its font, size, colour and baseline. Case-sensitive. nth=None
    replaces every occurrence. Raises if `old` isn't on the page."""
    hits = _hits(page, old, whole_line)
    if not hits:
        raise ValueError(f"page {page.number + 1}: {old!r} not found")
    for k, (r, s, origin) in enumerate(hits):
        if nth is not None and k != nth:
            continue
        fn = _font(s) if bold is None else FONTS[(bold, "Courier" in s["font"])]
        _erase(page, _shrink(r))
        if new:
            page.insert_text(origin, new, fontname=fn, fontsize=size or s["size"], color=_rgb(s["color"]))


def _words(markup):
    """'plain **bold** plain' -> [(word, bold), ...]"""
    out = []
    for k, part in enumerate(re.split(r"\*\*", markup)):
        out += [(w, k % 2 == 1) for w in part.split()]
    return out


def reflow(page, first, last, markup, x1=None, extra_lines=0):
    """Rewrite a paragraph in place. `first`/`last` are text found on its first
    and last line; the new text (**bold** allowed) is wrapped to the same left
    edge, width, size and line spacing. It may use at most the original number
    of lines (+extra_lines, for when there is white space below)."""
    lines = list(_lines(page))
    i0 = next(i for i, (_, t) in enumerate(lines) if first in t)
    i1 = next(i for i, (_, t) in enumerate(lines) if i >= i0 and last in t)
    para = lines[i0:i1 + 1]
    s0 = para[0][0]["spans"][0]
    size, color = s0["size"], _rgb(s0["color"])
    x0 = min(l["bbox"][0] for l, _ in para)
    x1 = x1 or max(page.rect.width - 42.5, max(l["bbox"][2] for l, _ in para))
    ys = [l["spans"][0]["origin"][1] for l, _ in para]
    lead = (ys[-1] - ys[0]) / (len(ys) - 1) if len(ys) > 1 else size * 1.3
    for l, _ in para:
        _erase(page, _shrink(pymupdf.Rect(l["bbox"])))
    # greedy word wrap with real glyph widths
    rows, row, w = [], [], 0
    space = pymupdf.get_text_length(" ", "helv", size)
    for word, b in _words(markup):
        ww = pymupdf.get_text_length(word, FONTS[(b, False)], size)
        glue = row and word[0] in ".,;:)"     # punctuation straight after a bold run: no space
        if row and not glue and w + space + ww > x1 - x0:
            rows.append(row); row, w = [], 0
        w += (space if row and not glue else 0) + ww
        row.append((word, b, glue))
    rows.append(row)
    if len(rows) > len(para) + extra_lines:
        raise ValueError(f"page {page.number + 1}: new text needs {len(rows)} lines, room for {len(para) + extra_lines}")
    for n, row in enumerate(rows):
        x, y = x0, ys[0] + n * lead
        for word, b, glue in row:
            x -= space if glue else 0
            page.insert_text((x, y), word, fontname=FONTS[(b, False)], fontsize=size, color=color)
            x += pymupdf.get_text_length(word, FONTS[(b, False)], size) + space
    return len(rows)


def blank(page, rect, white=True):
    """Remove everything (text and drawings) inside rect, e.g. a table row or a
    diagram that no longer applies."""
    page.add_redact_annot(pymupdf.Rect(rect), fill=(1, 1, 1) if white else False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)


def find(page, text, nth=0):
    """Rect of the nth line containing `text` (for working out blank() areas)."""
    hits = [pymupdf.Rect(l["bbox"]) for l, t in _lines(page) if text in t]
    if len(hits) <= nth:
        raise ValueError(f"page {page.number + 1}: {text!r} not found")
    return hits[nth]


def renumber(doc, fmt="Page {}", y_min=800):
    """Rewrite every footer page number to match the page's real position."""
    for page in doc:
        for line, t in list(_lines(page)):
            if line["bbox"][1] > y_min and re.fullmatch(r"Page \d+", t.strip()):
                new = fmt.format(page.number + 1)
                if t.strip() != new:
                    s = line["spans"][0]
                    right = line["bbox"][2]
                    _erase(page, _shrink(pymupdf.Rect(line["bbox"])))
                    w = pymupdf.get_text_length(new, _font(s), s["size"])
                    page.insert_text((right - w, s["origin"][1]), new, fontname=_font(s),
                                     fontsize=s["size"], color=_rgb(s["color"]))
