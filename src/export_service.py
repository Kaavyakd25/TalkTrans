from datetime import datetime
import io
from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from fontTools.ttLib import TTCollection
from fpdf import FPDF

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FONT_CACHE_DIR = PROJECT_ROOT / "data" / "fonts"
WINDOWS_NIRMALA_TTC = Path(r"C:\Windows\Fonts\Nirmala.ttc")

FALLBACK_FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]


def _ensure_unicode_fonts():
    """Return (regular_font_path, bold_font_path) with Tamil Unicode support."""
    regular_ttf = FONT_CACHE_DIR / "NirmalaUI-Regular.ttf"
    bold_ttf = FONT_CACHE_DIR / "NirmalaUI-Bold.ttf"

    if regular_ttf.is_file() and bold_ttf.is_file():
        return regular_ttf, bold_ttf

    if WINDOWS_NIRMALA_TTC.is_file():
        FONT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        collection = TTCollection(str(WINDOWS_NIRMALA_TTC))
        # Nirmala.ttc contains: 0 = Nirmala UI Regular, 1 = Nirmala UI Bold.
        collection.fonts[0].save(str(regular_ttf))
        bold_index = 1 if len(collection.fonts) > 1 else 0
        collection.fonts[bold_index].save(str(bold_ttf))
        return regular_ttf, bold_ttf

    for candidate in FALLBACK_FONT_CANDIDATES:
        if candidate.is_file():
            return candidate, candidate

    raise RuntimeError(
        "No Tamil-capable Unicode font was found on this system for PDF export."
    )


def _format_datetime_label(iso_string):
    """Format an ISO timestamp into a human-readable local date/time string."""
    if not iso_string:
        return "Unknown"
    try:
        parsed = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
        local_dt = parsed.astimezone()
        return local_dt.strftime("%b %d, %Y at %I:%M %p %Z").strip()
    except ValueError:
        return iso_string


def _format_seconds(value):
    """Format seconds cleanly for report metadata."""
    if value is None:
        return "Not available"
    try:
        return f"{float(value):.2f} seconds"
    except (TypeError, ValueError):
        return "Not available"


def build_export_filename(recording, extension):
    """Build a sanitized download filename from the recording title."""
    raw_title = (recording.get("title") or "Voice_Translation_Report").strip()
    cleaned = re.sub(r"[^\w\s-]", "", raw_title, flags=re.UNICODE)
    cleaned = re.sub(r"[-\s]+", "_", cleaned).strip("_")
    if not cleaned:
        cleaned = "Voice_Translation_Report"
    cleaned = cleaned[:60]
    ext = extension.lstrip(".")
    return f"TalkTrans_{cleaned}.{ext}"


class _TalkTransReportPDF(FPDF):
    """Custom FPDF report layout with running header and page numbers."""

    def __init__(self, font_family_name):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.font_family_name = font_family_name
        self.alias_nb_pages()
        self.set_margins(18, 18, 18)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font(self.font_family_name, "", 8.5)
        self.set_text_color(107, 114, 128)
        self.cell(0, 6, "TalkTrans  •  Voice Translation Report", align="L")
        self.ln(7)
        self.set_draw_color(224, 231, 255)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_draw_color(224, 231, 255)
        self.line(18, self.get_y(), 192, self.get_y())
        self.set_y(-13)
        self.set_font(self.font_family_name, "", 8.5)
        self.set_text_color(107, 114, 128)
        self.cell(90, 6, "TalkTrans • AI-Powered Tanglish Voice Translation", align="L")
        self.cell(0, 6, f"Page {self.page_no()} of {{nb}}", align="R")


def _pdf_write_section_heading(pdf, font_name, label, accent_rgb):
    """Render a section heading with a colored left accent bar."""
    if pdf.get_y() > 255:
        pdf.add_page()
    y_start = pdf.get_y()
    pdf.set_fill_color(*accent_rgb)
    pdf.rect(18, y_start + 1, 2.2, 6.5, style="F")
    pdf.set_x(23)
    pdf.set_font(font_name, "B", 13)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 8, label, new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(229, 231, 235)
    pdf.line(18, pdf.get_y() + 1, 192, pdf.get_y() + 1)
    pdf.ln(4.5)


def _pdf_write_paragraphs(pdf, font_name, text, empty_fallback):
    """Render multi-paragraph UTF-8 text cleanly with automatic page breaks."""
    content = (text or "").strip()
    if not content:
        pdf.set_x(18)
        pdf.set_font(font_name, "", 10.5)
        pdf.set_text_color(107, 114, 128)
        pdf.multi_cell(0, 6.5, empty_fallback, wrapmode="WORD", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        return

    pdf.set_font(font_name, "", 11)
    pdf.set_text_color(31, 41, 55)
    for paragraph in content.splitlines():
        line = paragraph.strip()
        if not line:
            pdf.ln(3.5)
            continue
        pdf.set_x(18)
        pdf.multi_cell(0, 7, line, wrapmode="WORD", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2.5)
    pdf.ln(3)


def generate_pdf_bytes(recording):
    """Generate a formatted PDF Voice Translation Report in memory."""
    regular_ttf, bold_ttf = _ensure_unicode_fonts()

    pdf = _TalkTransReportPDF("NirmalaUI")
    pdf.add_font("NirmalaUI", "", str(regular_ttf))
    pdf.add_font("NirmalaUI", "B", str(bold_ttf))
    pdf.set_text_shaping(True)
    pdf.add_page()

    # Branded Header Banner
    banner_y = pdf.get_y()
    pdf.set_fill_color(30, 27, 75)
    pdf.rect(18, banner_y, 174, 28, style="F")
    pdf.set_fill_color(124, 58, 237)
    pdf.rect(18, banner_y, 4, 28, style="F")

    pdf.set_xy(26, banner_y + 4.5)
    pdf.set_font("NirmalaUI", "B", 10.5)
    pdf.set_text_color(196, 181, 253)
    pdf.cell(0, 5.5, "TALKTRANS  •  AI-POWERED TANGLISH VOICE TRANSLATION", new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(26)
    pdf.set_font("NirmalaUI", "B", 18)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9.5, "Voice Translation Report", new_x="LMARGIN", new_y="NEXT")

    pdf.set_y(banner_y + 33)

    # Recording Title & Timestamp Summary Card
    title_text = (recording.get("title") or "Untitled Recording").strip()
    date_label = _format_datetime_label(recording.get("created_at"))
    filename_label = recording.get("audio_filename") or "Unknown"
    duration_label = _format_seconds(recording.get("duration_seconds"))
    processing_label = _format_seconds(recording.get("response_time"))

    card_y = pdf.get_y()
    pdf.set_draw_color(221, 214, 254)
    pdf.line(18, card_y, 192, card_y)

    pdf.set_xy(23, card_y + 3.5)
    pdf.set_font("NirmalaUI", "B", 9.5)
    pdf.set_text_color(91, 33, 182)
    pdf.cell(34, 6, "Recording Title:")
    pdf.set_font("NirmalaUI", "B", 10.5)
    pdf.set_text_color(17, 24, 39)
    pdf.multi_cell(132, 6, title_text, wrapmode="WORD", new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(23)
    pdf.set_font("NirmalaUI", "B", 9.5)
    pdf.set_text_color(91, 33, 182)
    pdf.cell(34, 6, "Date & Time:")
    pdf.set_font("NirmalaUI", "", 10)
    pdf.set_text_color(55, 65, 81)
    pdf.cell(0, 6, date_label, new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(23)
    pdf.set_font("NirmalaUI", "B", 9.5)
    pdf.set_text_color(91, 33, 182)
    pdf.cell(34, 6, "Audio File:")
    pdf.set_font("NirmalaUI", "", 10)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(132, 6, filename_label, wrapmode="WORD", new_x="LMARGIN", new_y="NEXT")

    card_bottom = pdf.get_y() + 3
    pdf.set_fill_color(124, 58, 237)
    pdf.rect(18, card_y, 1.5, card_bottom - card_y, style="F")
    pdf.set_draw_color(221, 214, 254)
    pdf.line(18, card_bottom, 192, card_bottom)
    pdf.set_y(card_bottom + 7)

    # Section 1: Tamil-English Transcript
    _pdf_write_section_heading(
        pdf, "NirmalaUI", "Section 1: Tamil-English Transcript", (124, 58, 237)
    )
    _pdf_write_paragraphs(
        pdf,
        "NirmalaUI",
        recording.get("codemix"),
        "No Tamil-English transcript was recorded for this audio.",
    )

    # Section 2: English Translation
    _pdf_write_section_heading(
        pdf, "NirmalaUI", "Section 2: English Translation", (79, 70, 229)
    )
    _pdf_write_paragraphs(
        pdf,
        "NirmalaUI",
        recording.get("english"),
        "No English translation was recorded for this audio.",
    )

    # Additional Information Block
    _pdf_write_section_heading(
        pdf, "NirmalaUI", "Additional Information", (99, 102, 241)
    )

    details = [
        ("Audio Filename", filename_label),
        ("Audio Duration", duration_label),
        ("API Processing Time", processing_label),
        ("Translation Status", (recording.get("status") or "completed").capitalize()),
        ("Recording ID", recording.get("id") or "—"),
    ]
    for label, value in details:
        if pdf.get_y() > 266:
            pdf.add_page()
        pdf.set_x(18)
        pdf.set_font("NirmalaUI", "B", 10)
        pdf.set_text_color(55, 65, 81)
        pdf.cell(48, 6.8, f"{label}:")
        pdf.set_font("NirmalaUI", "", 10)
        pdf.set_text_color(17, 24, 39)
        pdf.multi_cell(126, 6.8, str(value), wrapmode="WORD", new_x="LMARGIN", new_y="NEXT")

    output_bytes = bytes(pdf.output())
    return io.BytesIO(output_bytes)


def _set_run_unicode_font(run, font_name="Nirmala UI"):
    """Assign a Tamil-capable Unicode font across all Word font slots."""
    run.font.name = font_name
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), font_name)


def _shade_cell(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _add_docx_heading(doc, text, color_rgb=(30, 27, 75)):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(13.5)
    run.font.color.rgb = RGBColor(*color_rgb)
    _set_run_unicode_font(run)

    p_pr = p._p.get_or_add_pPr()
    p_bdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        '<w:bottom w:val="single" w:sz="8" w:space="4" w:color="DDD6FE"/>'
        "</w:pBdr>"
    )
    p_pr.append(p_bdr)
    return p


def _add_docx_body_paragraphs(doc, text, empty_fallback):
    content = (text or "").strip()
    if not content:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(empty_fallback)
        run.italic = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(107, 114, 128)
        _set_run_unicode_font(run)
        return

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.35
        run = p.add_run(line)
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(31, 41, 55)
        _set_run_unicode_font(run)


def _append_page_number_field(paragraph, field_name):
    run = paragraph.add_run()
    _set_run_unicode_font(run)
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(107, 114, 128)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_name} "
    fld_separate = OxmlElement("w:fldChar")
    fld_separate.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_separate)
    run._r.append(fld_end)


def generate_docx_bytes(recording):
    """Generate an editable Microsoft Word (.docx) Voice Translation Report."""
    doc = Document()

    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Nirmala UI"
    normal_style.font.size = Pt(11)

    # Running Header & Footer
    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    h_run = header_p.add_run("TalkTrans  •  Voice Translation Report")
    h_run.font.size = Pt(8.5)
    h_run.font.color.rgb = RGBColor(107, 114, 128)
    _set_run_unicode_font(h_run)

    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f_run = footer_p.add_run("TalkTrans AI-Powered Tanglish Voice Translation  •  Page ")
    f_run.font.size = Pt(8.5)
    f_run.font.color.rgb = RGBColor(107, 114, 128)
    _set_run_unicode_font(f_run)
    _append_page_number_field(footer_p, "PAGE")
    mid_run = footer_p.add_run(" of ")
    mid_run.font.size = Pt(8.5)
    mid_run.font.color.rgb = RGBColor(107, 114, 128)
    _set_run_unicode_font(mid_run)
    _append_page_number_field(footer_p, "NUMPAGES")

    # Branding & Report Title
    brand_p = doc.add_paragraph()
    brand_p.paragraph_format.space_after = Pt(2)
    brand_run = brand_p.add_run("TalkTrans  •  AI-Powered Tanglish Voice Translation")
    brand_run.bold = True
    brand_run.font.size = Pt(10)
    brand_run.font.color.rgb = RGBColor(109, 40, 217)
    _set_run_unicode_font(brand_run)

    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_after = Pt(12)
    title_run = title_p.add_run("Voice Translation Report")
    title_run.bold = True
    title_run.font.size = Pt(21)
    title_run.font.color.rgb = RGBColor(30, 27, 75)
    _set_run_unicode_font(title_run)

    # Recording Overview Table
    meta_table = doc.add_table(rows=2, cols=2)
    meta_table.autofit = False
    meta_rows = [
        ("Recording Title", (recording.get("title") or "Untitled Recording").strip()),
        ("Recording Date & Time", _format_datetime_label(recording.get("created_at"))),
    ]
    for idx, (label, val) in enumerate(meta_rows):
        row = meta_table.rows[idx]
        left_cell, right_cell = row.cells[0], row.cells[1]
        left_cell.width = Inches(2.1)
        right_cell.width = Inches(4.45)
        _shade_cell(left_cell, "F5F3FF")
        _shade_cell(right_cell, "F5F3FF")
        _set_cell_margins(left_cell)
        _set_cell_margins(right_cell)

        lp = left_cell.paragraphs[0]
        lp.paragraph_format.space_after = Pt(0)
        lr = lp.add_run(label)
        lr.bold = True
        lr.font.size = Pt(10)
        lr.font.color.rgb = RGBColor(91, 33, 182)
        _set_run_unicode_font(lr)

        rp = right_cell.paragraphs[0]
        rp.paragraph_format.space_after = Pt(0)
        rr = rp.add_run(val)
        rr.bold = idx == 0
        rr.font.size = Pt(10.5)
        rr.font.color.rgb = RGBColor(17, 24, 39)
        _set_run_unicode_font(rr)

    # Section 1: Tamil-English Transcript
    _add_docx_heading(doc, "Tamil-English Transcript", color_rgb=(109, 40, 217))
    _add_docx_body_paragraphs(
        doc,
        recording.get("codemix"),
        "No Tamil-English transcript was recorded for this audio.",
    )

    # Section 2: English Translation
    _add_docx_heading(doc, "English Translation", color_rgb=(67, 56, 202))
    _add_docx_body_paragraphs(
        doc,
        recording.get("english"),
        "No English translation was recorded for this audio.",
    )

    # Additional Information Table
    _add_docx_heading(doc, "Additional Information", color_rgb=(30, 27, 75))
    info_rows = [
        ("Audio Filename", recording.get("audio_filename") or "Unknown"),
        ("Recording Duration", _format_seconds(recording.get("duration_seconds"))),
        ("API Processing Time", _format_seconds(recording.get("response_time"))),
        ("Status", (recording.get("status") or "completed").capitalize()),
        ("Recording ID", recording.get("id") or "—"),
    ]
    info_table = doc.add_table(rows=len(info_rows), cols=2)
    info_table.autofit = False
    for idx, (label, val) in enumerate(info_rows):
        row = info_table.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Inches(2.1)
        c1.width = Inches(4.45)
        bg = "F8FAFC" if idx % 2 == 0 else "FFFFFF"
        _shade_cell(c0, bg)
        _shade_cell(c1, bg)
        _set_cell_margins(c0, top=75, bottom=75)
        _set_cell_margins(c1, top=75, bottom=75)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(label)
        r0.bold = True
        r0.font.size = Pt(10)
        r0.font.color.rgb = RGBColor(55, 65, 81)
        _set_run_unicode_font(r0)

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(str(val))
        r1.font.size = Pt(10)
        r1.font.color.rgb = RGBColor(17, 24, 39)
        _set_run_unicode_font(r1)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
