"""
Converts DOCUMENTATION.md to DOCUMENTATION.pdf using fpdf2.
Handles: H1/H2/H3 headings, bold, bullet lists, code blocks, tables, horizontal rules.
"""

from fpdf import FPDF
import re

MD_FILE  = "DOCUMENTATION.md"
PDF_FILE = "DOCUMENTATION.pdf"

# ---------------------------------------------------------------------------
# Unicode -> ASCII sanitizer (fpdf2 built-in fonts are latin-1 only)
# ---------------------------------------------------------------------------
UNICODE_MAP = {
    "\u2014": "--",   # em dash
    "\u2013": "-",    # en dash
    "\u03A9": "ohm",  # Omega / ohm symbol
    "\u2019": "'",    "\u2018": "'",
    "\u201C": '"',    "\u201D": '"',
    "\u2192": "->",   "\u2190": "<-",
    "\u00B0": "deg",  "\u00B1": "+/-",
    "\u00D7": "x",    "\u2026": "...",
    "\u2022": "-",    "\u00A9": "(c)",
    "\u00AE": "(R)",
}

def s(text: str) -> str:
    """Sanitize: replace unsupported Unicode chars then enforce latin-1."""
    for ch, rep in UNICODE_MAP.items():
        text = text.replace(ch, rep)
    return text.encode("latin-1", errors="replace").decode("latin-1")


# ---------------------------------------------------------------------------
# PDF class
# ---------------------------------------------------------------------------
class DocPDF(FPDF):
    PRIMARY   = (13,  33,  87)
    ACCENT    = (21, 101, 192)
    TEXT      = (30,  30,  30)
    MUTED     = (90,  90,  90)
    CODE_BG   = (240, 240, 240)
    TABLE_HDR = (220, 228, 245)
    TABLE_ALT = (248, 249, 252)
    RULE_CLR  = (180, 180, 180)

    def header(self):
        self.set_fill_color(*self.PRIMARY)
        self.rect(0, 0, 210, 12, "F")
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(255, 255, 255)
        self.set_xy(0, 2)
        self.cell(210, 8, "Tool Identifier System -- Documentation", align="C")
        self.set_text_color(*self.TEXT)
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*self.MUTED)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")
        self.set_text_color(*self.TEXT)

    # ------------------------------------------------------------------ helpers
    def h1(self, text):
        self.ln(4)
        self.set_fill_color(*self.PRIMARY)
        self.rect(self.l_margin, self.get_y(), 190, 10, "F")
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(255, 255, 255)
        self.set_x(self.l_margin)
        self.cell(190, 10, s(text), ln=True)
        self.set_text_color(*self.TEXT)
        self.ln(3)

    def h2(self, text):
        self.ln(3)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*self.ACCENT)
        self.set_x(self.l_margin)
        self.cell(0, 7, s(text), ln=True)
        y = self.get_y()
        self.set_draw_color(*self.ACCENT)
        self.line(self.l_margin, y, self.l_margin + 190, y)
        self.set_draw_color(0, 0, 0)
        self.set_text_color(*self.TEXT)
        self.ln(2)

    def h3(self, text):
        self.ln(2)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*self.PRIMARY)
        self.set_x(self.l_margin)
        self.cell(0, 6, s(text), ln=True)
        self.set_text_color(*self.TEXT)
        self.ln(1)

    def rule(self):
        self.ln(2)
        y = self.get_y()
        self.set_draw_color(*self.RULE_CLR)
        self.line(self.l_margin, y, self.l_margin + 190, y)
        self.set_draw_color(0, 0, 0)
        self.ln(3)

    def _write_inline(self, text, line_h=5):
        """Write text handling **bold** and `code` spans inline."""
        segments = re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text)
        for seg in segments:
            if seg.startswith("**") and seg.endswith("**"):
                self.set_font("Helvetica", "B", 9.5)
                self.write(line_h, s(seg[2:-2]))
                self.set_font("Helvetica", "", 9.5)
            elif seg.startswith("`") and seg.endswith("`"):
                self.set_font("Courier", "", 8.5)
                self.set_text_color(*self.MUTED)
                self.write(line_h, s(seg[1:-1]))
                self.set_font("Helvetica", "", 9.5)
                self.set_text_color(*self.TEXT)
            else:
                self.write(line_h, s(seg))

    def body_line(self, text):
        self.set_font("Helvetica", "", 9.5)
        self.set_x(self.l_margin)
        self._write_inline(text)
        self.ln()

    def bullet(self, text, level=0):
        indent = 6 + level * 8
        self.set_font("Helvetica", "", 9.5)
        self.set_x(self.l_margin + indent)
        self.set_text_color(*self.MUTED)
        self.cell(5, 5, "-")
        self.set_text_color(*self.TEXT)
        self.set_x(self.l_margin + indent + 5)
        self._write_inline(text)
        self.ln()

    def code_block(self, lines):
        self.ln(1)
        h = len(lines) * 4.5 + 4
        x, y = self.l_margin, self.get_y()
        self.set_fill_color(*self.CODE_BG)
        self.rect(x, y, 190, h, "F")
        self.set_font("Courier", "", 8)
        self.set_text_color(30, 30, 30)
        self.ln(2)
        for line in lines:
            self.set_x(x + 3)
            self.cell(0, 4.5, s(line[:100]), ln=True)
        self.set_text_color(*self.TEXT)
        self.ln(2)

    def table_row(self, cells, is_header=False, alt=False):
        col_w = 190 / max(len(cells), 1)
        if is_header:
            self.set_fill_color(*self.TABLE_HDR)
            self.set_font("Helvetica", "B", 8.5)
        elif alt:
            self.set_fill_color(*self.TABLE_ALT)
            self.set_font("Helvetica", "", 8.5)
        else:
            self.set_fill_color(255, 255, 255)
            self.set_font("Helvetica", "", 8.5)
        self.set_x(self.l_margin)
        for cell in cells:
            self.cell(col_w, 6, s(str(cell).strip()[:55]), border=1, fill=True)
        self.ln()

    def blockquote(self, text):
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(*self.MUTED)
        self.set_x(self.l_margin + 8)
        self.write(5, s(text))
        self.ln()
        self.set_text_color(*self.TEXT)


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------
def parse_and_render(md_path, pdf_path):
    with open(md_path, encoding="utf-8") as f:
        lines = f.readlines()

    pdf = DocPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(10, 16, 10)
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    in_code = False
    code_lines = []
    table_row_idx = 0

    for raw in lines:
        raw = raw.rstrip("\n")
        stripped = raw.strip()

        # --- code fence ---
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_lines = []
            else:
                pdf.code_block(code_lines)
                in_code = False
            continue

        if in_code:
            code_lines.append(raw)
            continue

        # --- horizontal rule ---
        if re.match(r'^-{3,}$', stripped):
            pdf.rule()
            table_row_idx = 0
            continue

        # --- headings ---
        if stripped.startswith("#### ") or stripped.startswith("### "):
            pdf.h3(stripped.lstrip("# ").strip())
        elif stripped.startswith("## "):
            pdf.h2(stripped[3:])
        elif stripped.startswith("# "):
            pdf.h1(stripped[2:])

        # --- table ---
        elif stripped.startswith("|"):
            cells = [c.strip() for c in stripped.split("|") if c.strip()]
            if all(re.match(r'^[-: ]+$', c) for c in cells):
                # separator row — marks that next rows are data
                table_row_idx = 1
            else:
                is_hdr = (table_row_idx == 0)
                alt    = (table_row_idx % 2 == 0) and not is_hdr
                pdf.table_row(cells, is_header=is_hdr, alt=alt)
                table_row_idx = 0 if is_hdr else table_row_idx + 1

        # --- bullet ---
        elif re.match(r'^[-*+] ', stripped):
            pdf.bullet(stripped[2:], level=0)

        elif re.match(r'^\s{2,}[-*+] ', raw):
            pdf.bullet(raw.strip()[2:], level=1)

        elif re.match(r'^\d+\. ', stripped):
            pdf.bullet(re.sub(r'^\d+\. ', '', stripped), level=0)

        # --- blockquote ---
        elif stripped.startswith("> "):
            pdf.blockquote(stripped[2:])

        # --- blank ---
        elif stripped == "":
            pdf.ln(2)

        # --- paragraph ---
        else:
            pdf.body_line(stripped)

    pdf.output(pdf_path)
    print(f"PDF saved: {pdf_path}")


if __name__ == "__main__":
    parse_and_render(MD_FILE, PDF_FILE)
