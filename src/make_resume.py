"""
Generate a resume PDF from a structured payload (dict / JSON) using PyMuPDF.

Install:  pip install pymupdf
Run:      python resume_generator.py [resume_data.txt] [resume.pdf]

resume_data.txt may hold JSON or a Python-style dict (single quotes / None).
"""
import ast
import json
import sys
from pathlib import Path

import fitz  # PyMuPDF

# --------------------------------------------------------------------------
# STYLE
# --------------------------------------------------------------------------
PAGE_W, PAGE_H = fitz.paper_size("a4")  # use "letter" for US Letter
MARGIN = 42
CONTENT_W = PAGE_W - 2 * MARGIN

ACCENT = (0.12, 0.28, 0.49)   # dark blue
TEXT = (0.10, 0.10, 0.10)
MUTED = (0.38, 0.38, 0.38)

# PyMuPDF built-in fonts: helv / hebo (bold) / heit (italic)
F_REG, F_BOLD, F_ITAL = "helv", "hebo", "heit"
LINE_SPACING = 1.35

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# --------------------------------------------------------------------------
# DATA HELPERS (the payload is loosely structured, so normalise it first)
# --------------------------------------------------------------------------
def clean(value):
    """Stripped string, or '' for None / empty."""
    return "" if value is None else str(value).strip()


def as_list(value):
    """None/'' -> [], list -> list, anything else (dict, str) -> [value]."""
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return [v for v in value if v not in (None, "")]
    return [value]


def field(d, *keys):
    """First non-empty value among the given keys of dict d."""
    if not isinstance(d, dict):
        return ""
    for k in keys:
        v = d.get(k)
        if v not in (None, "", []):
            return v
    return ""


def format_date(value):
    """'022025' -> 'Feb 2025'; '2024' -> '2024'; anything else unchanged."""
    s = clean(value)
    if s.isdigit() and len(s) in (5, 6):
        s = s.zfill(6)
        month = int(s[:2])
        if 1 <= month <= 12:
            return f"{MONTHS[month - 1]} {s[2:]}"
    return s


def date_range(start, end):
    s, e = format_date(start), format_date(end)
    if s and e:
        return s if s == e else f"{s} - {e}"
    if s:
        return f"{s} - Present"   # assumption: no end date means ongoing
    return e


def load_data(path):
    raw = Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = ast.literal_eval(raw)   # handles single quotes and None
    return {str(k).lower(): v for k, v in data.items()}


# --------------------------------------------------------------------------
# BUILDER
# --------------------------------------------------------------------------
class ResumeBuilder:
    def __init__(self, data):
        self.data = data
        self.person = data.get("personal information") or {}
        self.doc = fitz.open()
        self.page = None
        self.y = 0
        self._new_page()

    # ---- low-level helpers ------------------------------------------------
    def _new_page(self):
        self.page = self.doc.new_page(width=PAGE_W, height=PAGE_H)
        self.y = MARGIN

    def _ensure_space(self, needed):
        if self.y + needed > PAGE_H - MARGIN:
            self._new_page()

    @staticmethod
    def _width(text, font, size):
        return fitz.get_text_length(text, fontname=font, fontsize=size)

    def _wrap(self, text, font, size, max_width):
        """Greedy word-wrap using real font metrics."""
        lines, current = [], ""
        for word in text.split():
            trial = word if not current else f"{current} {word}"
            if self._width(trial, font, size) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def _text(self, x, text, font=F_REG, size=10, color=TEXT):
        """Draw text with its baseline at self.y."""
        self.page.insert_text(
            (x, self.y), text, fontname=font, fontsize=size, color=color
        )

    def _paragraph(self, text, font=F_REG, size=10, color=TEXT, indent=0):
        lh = size * LINE_SPACING
        for line in self._wrap(text, font, size, CONTENT_W - indent):
            self._ensure_space(lh)
            self.y += size  # move to baseline
            self._text(MARGIN + indent, line, font, size, color)
            self.y += lh - size

    # ---- components -------------------------------------------------------
    def header(self):
        name = clean(self.person.get("Full Name")) or "Resume"
        size = 26
        self.y += size
        x = (PAGE_W - self._width(name, F_BOLD, size)) / 2
        self._text(x, name, F_BOLD, size, ACCENT)
        self.y += 8

        # Contact line: only the fields that actually have a value
        parts = [
            clean(self.person.get(k))
            for k in ("Email", "Phone Number", "Location", "LinkedIn", "GitHub")
        ]
        line = "  |  ".join(p for p in parts if p)
        if line:
            size = 10
            while self._width(line, F_REG, size) > CONTENT_W and size > 6:
                size -= 0.5          # shrink if the line is too wide
            self.y += size + 6
            x = (PAGE_W - self._width(line, F_REG, size)) / 2
            self._text(x, line, F_REG, size, MUTED)
        self.y += 10

    def section(self, title):
        self._ensure_space(40)
        self.y += 10
        self.y += 11
        self._text(MARGIN, title.upper(), F_BOLD, 11, ACCENT)
        self.y += 4
        self.page.draw_line(
            (MARGIN, self.y), (PAGE_W - MARGIN, self.y), color=ACCENT, width=0.8
        )
        self.y += 6

    def row(self, left, right="", left_font=F_BOLD, size=10.5):
        """A line with text on the left and right-aligned text (e.g. dates)."""
        self._ensure_space(size * LINE_SPACING + 4)
        self.y += size
        self._text(MARGIN, left, left_font, size, TEXT)
        if right:
            w = self._width(right, F_REG, 9.5)
            self._text(PAGE_W - MARGIN - w, right, F_REG, 9.5, MUTED)
        self.y += size * (LINE_SPACING - 1) + 1

    def bullet(self, text, size=10):
        indent = 12
        lh = size * LINE_SPACING
        lines = self._wrap(text, F_REG, size, CONTENT_W - indent)
        for i, line in enumerate(lines):
            self._ensure_space(lh)
            self.y += size
            if i == 0:
                # bullet drawn as a small circle (font-independent)
                self.page.draw_circle(
                    (MARGIN + 4, self.y - size * 0.32), 1.6, color=ACCENT, fill=ACCENT
                )
            self._text(MARGIN + indent, line, F_REG, size, TEXT)
            self.y += lh - size

    def gap(self, h=6):
        self.y += h

    # ---- sections ---------------------------------------------------------
    def summary(self):
        text = clean(self.data.get("professional summary") or self.data.get("summary"))
        if text:
            self.section("Summary")
            self._paragraph(text)

    def experience(self):
        jobs = as_list(self.data.get("employment history"))
        if not jobs:
            return
        self.section("Experience")
        for i, job in enumerate(jobs):
            title = clean(field(job, "Job Title", "Title", "Role"))
            dates = date_range(job.get("Start Date"), job.get("End Date"))
            self.row(title, dates)

            sub = ", ".join(
                p for p in (clean(job.get("Company")), clean(job.get("Location"))) if p
            )
            if sub:
                self._paragraph(sub, F_ITAL, 10, MUTED)
            self.gap(2)

            for b in as_list(field(job, "Key Contributions", "bullets")):
                self.bullet(clean(b))
            if i < len(jobs) - 1:
                self.gap(7)

    def skills(self):
        skills = self.data.get("skills")
        if not isinstance(skills, dict) or not skills:
            return
        self.section("Skills")
        size = 10
        for category, items in skills.items():
            if isinstance(items, list):
                items = ", ".join(clean(x) for x in items if clean(x))
            items = clean(items)
            if not items:
                continue
            label = f"{category}: "
            label_w = self._width(label, F_BOLD, size)
            lh = size * LINE_SPACING
            lines = self._wrap(items, F_REG, size, CONTENT_W - label_w)
            for i, line in enumerate(lines):
                self._ensure_space(lh)
                self.y += size
                if i == 0:
                    self._text(MARGIN, label, F_BOLD, size, TEXT)
                self._text(MARGIN + label_w, line, F_REG, size, TEXT)
                self.y += lh - size
            self.gap(1)

    def projects(self):
        raw = self.data.get("projects")
        # payload shape: {"Project 1": "...", "Project 2": "..."}
        items = list(raw.values()) if isinstance(raw, dict) else as_list(raw)
        items = [p for p in items if p not in (None, "")]
        if not items:
            return
        self.section("Projects")
        for p in items:
            if isinstance(p, dict):
                name = clean(field(p, "name", "Project Name", "title"))
                desc = clean(field(p, "description", "Description"))
                if name:
                    self.row(name)
                if desc:
                    self._paragraph(desc)
                self.gap(4)
            else:
                self.bullet(clean(p))

    def education(self):
        items = as_list(self.data.get("education"))
        if not items:
            return
        self.section("Education")
        for edu in items:
            degree = clean(field(edu, "Degree"))
            self.row(degree, date_range(edu.get("Start Date"), edu.get("End Date")))
            sub = ", ".join(
                p for p in (clean(edu.get("Institution")), clean(edu.get("Location"))) if p
            )
            if sub:
                self._paragraph(sub, F_ITAL, 10, MUTED)
            if edu.get("details"):
                self._paragraph(clean(edu["details"]))
            self.gap(4)

    def certifications(self):
        items = as_list(self.data.get("certifications"))
        if not items:
            return
        self.section("Certifications")
        for c in items:
            if not isinstance(c, dict):
                self.bullet(clean(c))
                continue
            name = clean(field(c, "Certification Name", "name"))
            self.row(name, format_date(c.get("Issue Date")))
            if clean(c.get("Credential ID")):
                self._paragraph(f"Credential ID: {clean(c['Credential ID'])}", F_REG, 9.5, MUTED)
            if clean(c.get("URL")):
                self._paragraph(clean(c["URL"]), F_REG, 9.5, MUTED)
            self.gap(3)

    def awards(self):
        items = as_list(self.data.get("awards and achievements"))
        if not items:
            return
        self.section("Awards & Achievements")
        for a in items:
            if isinstance(a, dict):
                desc = clean(a.get("Description"))
                date = format_date(a.get("Date"))
                self.bullet(f"{desc} ({date})" if date else desc)
            else:
                self.bullet(clean(a))

    def additional(self):
        text = clean(self.data.get("additional information"))
        if text:
            self.section("Additional Information")
            self._paragraph(text)

    # ---- output -----------------------------------------------------------
    def build(self, path):
        self.header()
        self.summary()
        self.experience()
        self.skills()
        self.projects()
        self.education()
        self.certifications()
        self.awards()
        self.additional()

        name = clean(self.person.get("Full Name"))
        self.doc.set_metadata(
            {
                "title": f"{name} - Resume" if name else "Resume",
                "author": name,
                "subject": "Resume",
            }
        )
        self.doc.save(path, garbage=4, deflate=True)
        self.doc.close()
        return path


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "resume_data.txt"
    dst = sys.argv[2] if len(sys.argv) > 2 else "resume.pdf"
    data = load_data(src)
    out = ResumeBuilder(data).build(dst)
    print(f"Saved {out}")
