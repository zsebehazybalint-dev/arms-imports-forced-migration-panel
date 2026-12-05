"""Regenerates the slim GED extract the repo ships, from the full download.

The full UCDP GED v26.1 export is 274 MB, almost all of it free-text source
fields the panel never reads. `build_ged()` uses six columns; this script writes
exactly those, gzipped, keeping every event row - so the ledger's event and
death counts come out identical whichever file is present.

Run it after dropping the full CSV into
`data/raw/UCDP Georeferenced Event Dataset/`:

    python src/make_ged_slim.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

GED_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "UCDP Georeferenced Event Dataset"
FULL = GED_DIR / "GEDEvent_v26_1.csv"
SLIM = GED_DIR / "GEDEvent_v26_1_slim.csv.gz"

#: The columns `build_panel.build_ged()` reads. Keep in sync with it.
COLUMNS = ["year", "type_of_violence", "country", "best", "deaths_civilians",
           "where_prec"]


def main() -> None:
    if not FULL.exists():
        raise SystemExit(f"missing: {FULL}\nDownload it first - see data/raw/README.md")

    full = pd.read_csv(FULL, usecols=COLUMNS, low_memory=False)
    # mtime=0 so re-running on unchanged input produces a byte-identical file
    # and does not show up as a spurious diff.
    full.to_csv(SLIM, index=False, compression={"method": "gzip", "mtime": 0})

    print(f"{len(full):,} event rows x {len(COLUMNS)} columns")
    print(f"{FULL.name}: {FULL.stat().st_size / 1e6:,.1f} MB"
          f"  ->  {SLIM.name}: {SLIM.stat().st_size / 1e6:,.2f} MB")


if __name__ == "__main__":
    main()
