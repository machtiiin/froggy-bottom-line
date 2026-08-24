# -*- coding: utf-8 -*-
"""Excel output: one workbook per recipient role, themed from config/theme.json."""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DEFAULT_THEME = {
    "name": "screaming-frog",
    "accent": "5C941C",       # header fill, darker brand green for legible white text
    "accent_light": "75B42D",  # brand green, headings and accents
    "text": "2B2A2A",
    "muted": "949698",
    "border": "D6D6DB",
    "surface": "F8F8F8",
    "signal": "FFBC2B",        # needs a decision
    "signal_soft": "FFF3D6",
    "alert": "FF6565",         # blocking or unresolved
    "font": "Arial",
}

CREDIT = "Froggy Bottom Line · github.com/machtiiin/froggy-bottom-line"


def load_theme(path=None):
    t = dict(DEFAULT_THEME)
    if path and os.path.exists(path):
        t.update(json.load(open(path, encoding="utf-8")))
    return t


class Book:
    def __init__(self, theme, lang="en"):
        self.t = theme
        self.lang = lang
        self.wb = Workbook()
        self._first = self.wb.active
        side = Side(style="thin", color=theme.get("border", "D6D6DB"))
        self.border = Border(left=side, right=side, top=side, bottom=side)

    # ------------------------------------------------------------------ sheets
    def sheet(self, title, headers, widths):
        ws = self.wb.create_sheet(title[:31])
        ws.append(headers)
        for i, h in enumerate(headers, 1):
            c = ws.cell(1, i)
            c.font = Font(name=self.t["font"], bold=True, color="FFFFFF", size=10)
            c.fill = PatternFill("solid", fgColor=self.t["accent"])
            c.alignment = Alignment(vertical="center", wrap_text=True)
            ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
        ws.row_dimensions[1].height = 32
        ws.freeze_panes = "A2"
        return ws

    def finish(self, ws, status_col=None):
        if ws.max_row < 1:
            return
        ws.auto_filter.ref = ws.dimensions
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(vertical="top", wrap_text=True)
                c.font = Font(name=self.t["font"], size=10, color=self.t["text"])
                c.border = self.border
        if status_col and ws.max_row > 1:
            opts = "offen,erledigt,Rückfrage" if self.lang == "de" else "open,done,question"
            dv = DataValidation(type="list", formula1=f'"{opts}"', allow_blank=True)
            ws.add_data_validation(dv)
            dv.add(f"{status_col}2:{status_col}{ws.max_row}")

    def signal(self, ws, col_idx, mapping):
        """colour one column by value; call AFTER finish()"""
        for r in range(2, ws.max_row + 1):
            v = ws.cell(r, col_idx).value
            colour = mapping.get(v)
            if colour:
                ws.cell(r, col_idx).font = Font(name=self.t["font"], size=10, bold=True, color=colour)

    def shade_rows(self, ws, col_idx, value, colour=None):
        colour = colour or self.t["signal_soft"]
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, col_idx).value == value:
                for c in ws[r]:
                    c.fill = PatternFill("solid", fgColor=colour)

    # ------------------------------------------------------------------- prose
    def prose_sheet(self, title):
        ws = self.wb.create_sheet(title[:31], 0) if self.wb.sheetnames else self.wb.create_sheet(title[:31])
        ws.column_dimensions["A"].width = 3
        ws.column_dimensions["B"].width = 118
        return ws

    def line(self, ws, text="", style=""):
        ws.append(["", text])
        c = ws.cell(ws.max_row, 2)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        f = self.t["font"]
        if style == "h1":
            c.font = Font(name=f, bold=True, size=16, color=self.t.get("accent_light", self.t["accent"]))
            ws.row_dimensions[ws.max_row].height = 26
        elif style == "credit":
            c.font = Font(name=f, size=7, italic=True, color=self.t.get("muted", "949698"))
            ws.row_dimensions[ws.max_row].height = 11
        elif style == "h2":
            c.font = Font(name=f, bold=True, size=12, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=self.t["accent"])
            ws.row_dimensions[ws.max_row].height = 22
        elif style == "warn":
            c.font = Font(name=f, size=10, bold=True, color=self.t["alert"])
        elif style == "bold":
            c.font = Font(name=f, bold=True, size=10, color=self.t["text"])
        else:
            c.font = Font(name=f, size=10, color=self.t["text"])
            ws.row_dimensions[ws.max_row].height = max(14, 14 * (len(text) // 105 + 1))

    def save(self, path):
        if self._first in self.wb.worksheets and self._first.max_row == 1 and self._first.max_column == 1 \
           and self._first.cell(1, 1).value is None:
            self.wb.remove(self._first)
        self.wb.save(path)
        return path
