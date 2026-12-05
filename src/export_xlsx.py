"""Exports both panels to Excel, keeping the filenames already in use.

Each workbook gets two sheets: the panel itself, and a `kódkönyv` sheet listing
every column with its role, unit, origin and missing-value rule - so the file is
self-documenting when it is opened outside this project. The column metadata is
imported from `write_codebook.py`, not retyped, so the two cannot drift.

Run after `build_panel.py`:  python src/export_xlsx.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data" / "processed"
sys.path.insert(0, str(HERE))

from write_codebook import SPEC  # noqa: E402

#: Panel CSV -> the workbook name already in use for it.
TARGETS = {
    "panel_country_year.csv": "panel_country_year_xlsx.xlsx",
    "panel_country_year_allsources.csv": "panel_country_year_allsources_xlsx.xlsx",
}

#: Columns held as integers in Excel, where the source is a count of people or
#: of conflicts. Money and index values keep their decimals.
INT_FORMAT = {"year", "n_conflicts", "incompatibility_terr", "entry_type3",
              "entry_type4", "refugees_stock", "appl_total", "appl_G",
              "appl_U", "pop"}


def strip_md(text: str) -> str:
    """Excel cells get plain text, not markdown."""
    out = str(text).replace("**", "").replace("`", "")
    return " ".join(out.split())


def codebook_frame(columns) -> pd.DataFrame:
    by_col = {e["col"]: e for e in SPEC}
    rows = []
    for i, col in enumerate(columns, 1):
        e = by_col[col]
        rows.append({
            "#": i,
            "kolonna": col,
            "szerep": strip_md(e["role"]),
            "mértékegység": strip_md(e["unit"]),
            "eredet": strip_md(e["origin"]),
            "mi ez": strip_md(e["what"]),
            "forrás": strip_md(e["source"]),
            "hogyan jött ki": strip_md(e["how"]),
            "hiányzó érték": strip_md(e["missing"]),
            "amit tudni kell róla": strip_md(e["caveat"]) if e["caveat"] else "",
        })
    return pd.DataFrame(rows)


def autosize(ws, df, *, max_width=70):
    from openpyxl.utils import get_column_letter
    for j, col in enumerate(df.columns, 1):
        longest = max([len(str(col))] +
                      [len(str(v)) for v in df[col].head(200)])
        ws.column_dimensions[get_column_letter(j)].width = min(
            max(10, longest + 2), max_width)


def export(csv_name: str, xlsx_name: str) -> Path:
    df = pd.read_csv(OUT / csv_name)
    cb = codebook_frame(df.columns)
    path = OUT / xlsx_name

    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        df.to_excel(xl, sheet_name="panel", index=False)
        cb.to_excel(xl, sheet_name="kódkönyv", index=False)

        ws = xl.sheets["panel"]
        ws.freeze_panes = "D2"            # iso3 / country / year stay visible
        ws.auto_filter.ref = ws.dimensions
        from openpyxl.utils import get_column_letter
        for j, col in enumerate(df.columns, 1):
            if col in INT_FORMAT:
                letter = get_column_letter(j)
                for cell in ws[letter][1:]:
                    cell.number_format = "#,##0"
        autosize(ws, df, max_width=22)

        ws2 = xl.sheets["kódkönyv"]
        ws2.freeze_panes = "C2"
        autosize(ws2, cb)
        from openpyxl.styles import Alignment
        wrap = Alignment(wrap_text=True, vertical="top")
        for row in ws2.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = wrap

    return path


if __name__ == "__main__":
    for csv_name, xlsx_name in TARGETS.items():
        df = pd.read_csv(OUT / csv_name)
        path = export(csv_name, xlsx_name)
        print(f"{xlsx_name:<44} {len(df):>5} sor x {len(df.columns)} kolonna "
              f"+ kódkönyv munkalap  ({path.stat().st_size / 1024:.0f} kB)")
