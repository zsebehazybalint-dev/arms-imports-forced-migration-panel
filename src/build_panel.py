"""Builds the country-year panel for the forced-migration / arms-trade report.

Two outputs plus a decision ledger:

- `data/processed/panel_country_year.csv`            main panel, 2000-2021,
  NISAT small-arms imports reconstructed from exporter reports, Comtrade only.
- `data/processed/panel_country_year_allsources.csv` robustness panel, 2000-2017,
  every NISAT data source, non-USD values converted at WDI `PA.NUS.FCRF`.
- `data/processed/panel_build_ledger.md`             every count the two builds
  produced, written straight from the numbers this script computed.

The design rules, in one place, because every branch below follows from them:

1. Never impute, and never let a missing observation become a zero. A zero goes
   in only where the zero *is* the observation (no identified shipment, nobody
   applied); a missing observation stays `NaN` and carries an indicator.
2. The panel is a rectangle: every country selected into the skeleton gets all
   22 calendar years, 2000-2021. Lags and differences are built by joining on
   `(iso3, year - 1)` over the *source's own* calendar series, never with
   `groupby().shift()` over the panel.
3. Sample selection runs on a time-constant country attribute (ever had an
   internal or internationalised internal conflict, 2000-2021), not on a
   condition that moves with the outcome.

Where the data preparation cannot decide, it does not decide: it hands over the
raw variable plus the indicator, and the modelling stage chooses.

Run from the `Adatelemzés` directory:  python src/build_panel.py
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                       # .../Adatelemzés
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def _first_existing(*candidates: Path) -> Path:
    """The first path that exists, or the last one (so the error names it)."""
    for path in candidates:
        if path.exists():
            return path
    return candidates[-1]


# The NISAT small-arms extract ships inside the repo. The fallback is the
# standalone NISAT collection project in the parent directory, which is what
# produced the file in the first place.
NISAT = _first_existing(
    RAW / "NISAT" / "nisat_clean.csv.gz",
    ROOT.parent / "NISAT" / "derived" / "nisat_clean.csv.gz",
)

# The full GED export is 274 MB, which no git host wants. The repo therefore
# carries a gzipped projection of the six columns `build_ged()` actually reads -
# same 417,968 event rows, so every count in the ledger is unchanged. Drop the
# full CSV in beside it and it takes precedence; both give identical numbers.
# `src/make_ged_slim.py` regenerates the slim file from the full download.
GED = _first_existing(
    RAW / "UCDP Georeferenced Event Dataset" / "GEDEvent_v26_1.csv",
    RAW / "UCDP Georeferenced Event Dataset" / "GEDEvent_v26_1_slim.csv.gz",
)

sys.path.insert(0, str(HERE))
from country_iso import to_iso3  # noqa: E402

# The panel window. It starts in 2006, not 2000, because the asylum-application
# series starts there: the prescribed `App_pc == 'P'` + `Application type == 'N'`
# + `Decision level == 'FI'` filter returns no rows at all for 2000-2005, since
# UNHCR used the `V` application-type code before 2006. Those country-years
# carried no observation of the outcome, so they are dropped rather than kept as
# `NaN`.
YEAR_MIN, YEAR_MAX = 2006, 2021
ALT_YEAR_MIN, ALT_YEAR_MAX = 2006, 2017

# The window the *country selection* runs on, deliberately wider than the panel
# window: a country qualifies on its whole 2000-2021 conflict record, so
# shortening the analysis window does not silently re-select the sample.
#
# The consequence is worth stating. Eight countries qualify on violence from
# before 2006 and are therefore in the panel with little or no conflict
# variation inside the analysis window: Angola, Bangladesh, Eritrea, Guinea,
# Haiti, Indonesia, Liberia, Nepal. Four of them - Eritrea, Guinea, Haiti,
# Liberia - have no active conflict year at all after 2005, while still
# reporting asylum applications (Eritrea's median is 29,723). Setting
# `SELECT_YEAR_MIN = YEAR_MIN` makes the selection window match the analysis
# window and drops those eight, leaving 38 countries.
SELECT_YEAR_MIN = 2000

# OECD membership as of 2021, held fixed on purpose: membership changes over the
# panel window (Colombia 2020, Costa Rica 2021), and a time-varying classifier
# would make the supplier split move for reasons that have nothing to do with
# arms flows. Fixing it at the end of the window keeps the split a property of
# the exporter, not of the year.
OECD_2021 = {
    "AUS", "AUT", "BEL", "CAN", "CHL", "COL", "CRI", "CZE", "DNK", "EST",
    "FIN", "FRA", "DEU", "GRC", "HUN", "ISL", "IRL", "ISR", "ITA", "JPN",
    "KOR", "LVA", "LTU", "LUX", "MEX", "NLD", "NZL", "NOR", "POL", "PRT",
    "SVK", "SVN", "ESP", "SWE", "CHE", "TUR", "GBR", "USA",
}

# Currency -> WDI country code for `PA.NUS.FCRF` (LCU per US$). `None` = the
# currency no longer existed in the 2000-2017 window, so no rate can exist.
CURRENCY_TO_WDI = {
    "USD": "__USD__",
    "EUR": "EMU",
    "CHF": "CHE",
    "SEK": "SWE",
    "NOK": "NOR",
    "ZAR": "ZAF",
    "THB": "THA",
    "INR": "IND",
    "SKK": "SVK",   # Slovakia adopted the euro in 2009; valid 2000-2008 only
    "CSK": None,    # Czechoslovak koruna, abolished 1993 -> NISAT data error
    "FIM": None,    # Finnish markka, abolished 2002 -> NISAT data error
}
SKK_LAST_YEAR = 2008

# How a country entered the skeleton is reported, not acted on: `entry_type3`
# and `entry_type4` flag it, and the modelling stage decides whom to keep.
#
# Why it needs flagging at all: UCDP's `location` is not where the fighting
# happens, it is the country whose government is a primary party to the
# conflict. For conflict 418 (Government of the USA vs al-Qaida, type 4,
# incompatibility = government, no territory named) that puts the United States
# in the skeleton for 18 of 22 years, while the fighting took place in
# Afghanistan, Pakistan and Yemen. Arms imports cannot displace a population
# through a war that is not fought on its territory, so that country-year is
# substantively empty for this design.
#
# Four countries enter the window through type 4 alone - `entry_type3 == 0`:
#
#   USA  conflict 418          2001-2019, 18 years  vs al-Qaida       extraterritorial
#   AZE  conflict 388          2005-2021,  9 years  vs Rep. of Artsakh on claimed territory
#   BFA  conflicts 360, 13840  2018-2021            vs JNIM, IS       on own territory
#   MRT  conflict 442          2010,       1 year   vs AQIM           raids into Mali
#
# Only two of the four are extraterritorial: Nagorno-Karabakh is on territory
# Azerbaijan claims, and JNIM and IS fight on Burkinabe soil. Telling them apart
# needs to know where the battle deaths fell, which the ACD file does not carry
# (that is UCDP GED, which this build does not download). A mechanical rule
# would therefore drop two substantively valid cases along with the two bad
# ones - which is precisely why this is a flag and not a filter.
#
# The flags are time-constant country attributes, so a country fixed effect
# absorbs them: they define the sample, they are not regressors. Set
# `SKELETON_REQUIRE_TYPE3 = True` to turn the flag into a filter.
SKELETON_REQUIRE_TYPE3 = False

# Scope: the study is about states where armed violence was substantial enough
# to plausibly displace people, and UCDP GED is what makes that measurable.
# GED's unit is the event - "an incident where armed force was used ... at a
# specific location and a specific date" - and its `country_id` is the
# "Gleditsch and Ward number of the country *in which the event takes place*".
# That is the variable the ACD lacks: the ACD's `location` is the government
# that is a party to the conflict, "not necessarily the geographical location of
# the conflict" (ACD codebook).
#
# The United States is the case that forced this. The ACD lists it as the
# `location` of conflict 418 (vs al-Qaida) for 18 of 22 years, while GED puts
# 3,038 deaths on US soil over the whole window - 2,986 of them on 11 September
# 2001 - against 254,309 in Afghanistan, 94,400 in Iraq, 65,580 in Yemen and
# 42,117 in Pakistan.
#
# Two conditions, because either alone lets a wrong case through:
#   - total deaths over 2000-2021 >= SCOPE_MIN_DEATHS removes countries whose
#     conflict is marginal in size (China 299, Jordan 97, Malaysia 70,
#     Tanzania 131, Mauritania 33, North Macedonia 75);
#   - at least SCOPE_MIN_YEARS_25 years with >= 25 deaths removes countries
#     whose total comes from a single episode: the United States (one year) and
#     Rwanda (2,170 deaths in two years, its FDLR fighting largely on Congolese
#     soil, which GED books to Congo).
#
# Selection is at country level and time-constant, so a country fixed effect
# absorbs it and every retained country keeps all 22 calendar years. Filtering
# country-years on activity instead would cut the within-variation the estimator
# uses, and quiet years are quiet partly for the same reasons migration is low.
#
# This is a population definition, not a technical detail: GED deaths are a
# determinant of the outcome, so the estimand becomes the effect *among states
# with substantial conflict violence*. That belongs in the write-up.
SCOPE_MIN_DEATHS = 500
SCOPE_MIN_YEARS_25 = 3

#: GED `where_prec == 7` is "event in international waters or airspace", which
#: cannot be attributed to any country's territory.
GED_DROP_WHERE_PREC = {7}

#: The NISAT columns as shipped, used as the duplicate-detection key.
NISAT_COLUMNS = [
    "Reporter_Code", "Reporter_Name", "Partner_Code", "Partner_Name",
    "ImportOrExport", "Year", "Period_Start", "Period_End", "Weapons_Type",
    "Units", "Value", "Currency", "Licenses_Issued", "Weight",
    "Licenses_Refused", "AuthOrDel", "GovtOrInd", "Data_Source", "Reliability",
    "Accuracy", "SmallArmsOnly", "Comment", "GlobalComment", "Query_Type",
    "Source_File",
]

LOG: dict[str, object] = {}


def note(key, value):
    LOG[key] = value
    return value


def strip_object_cols(df: pd.DataFrame, cols=None) -> pd.DataFrame:
    """`.str.strip()` on name-bearing columns. Task 0: trailing blanks split
    every country into two entities and every series in two at 2016."""
    cols = cols if cols is not None else [c for c in df.columns if df[c].dtype == object]
    for c in cols:
        if c in df.columns:
            df[c] = df[c].astype("string").str.strip()
    return df


# ---------------------------------------------------------------------------
# 1. UCDP GED: violence by the country where it happened
# ---------------------------------------------------------------------------
def build_ged():
    """Country-year violence totals from UCDP GED, plus the scope country set.

    Aggregated on `country` - where the event took place - not on the ACD's
    `location`, which names the government party instead. Returns the country-
    year frame and the set of countries that clear the scope thresholds.
    """
    cols = ["year", "type_of_violence", "country", "best", "deaths_civilians",
            "where_prec"]
    g = pd.read_csv(GED, usecols=cols, low_memory=False)
    note("ged_events_total", len(g))
    note("ged_year_range", [int(g.year.min()), int(g.year.max())])

    w = g.copy()
    dropped = w.where_prec.isin(GED_DROP_WHERE_PREC)
    note("ged_events_dropped_international", int(dropped.sum()))
    note("ged_deaths_dropped_international", int(w.best[dropped].sum()))
    w = w[~dropped].copy()

    w = strip_object_cols(w, ["country"])
    w["iso3"] = to_iso3(w.country)
    unres = w.loc[w.iso3.isna(), "country"].value_counts()
    note("ged_unresolved_country_events", int(w.iso3.isna().sum()))
    note("ged_unresolved_country_names", unres.to_dict())
    w = w[w.iso3.notna()].copy()

    note("ged_events_window",
         int(w.year.between(YEAR_MIN, YEAR_MAX).sum()))
    note("ged_deaths_window",
         int(w.best[w.year.between(YEAR_MIN, YEAR_MAX)].sum()))
    note("ged_selection_window", [SELECT_YEAR_MIN, YEAR_MAX])

    cy = (w.groupby(["iso3", "year"], observed=True)
            .agg(ged_deaths_best=("best", "sum"),
                 ged_deaths_civilians=("deaths_civilians", "sum"))
            .reset_index())
    for code, name in [(1, "state_based"), (3, "onesided")]:
        part = (w[w.type_of_violence == code]
                .groupby(["iso3", "year"], observed=True).best.sum()
                .rename(f"ged_deaths_{name}").reset_index())
        cy = cy.merge(part, on=["iso3", "year"], how="left")
    for c in ["ged_deaths_state_based", "ged_deaths_onesided"]:
        cy[c] = cy[c].fillna(0.0)
    # Cumulative deaths on the country's territory, counted over GED's whole
    # history (1989 onwards) and inclusive of year t. Not restarted at 2000:
    # cutting it at the window would reset every long-running war to zero in
    # 2000 and make the variable an artefact of the window rather than a measure
    # of how much violence the country has absorbed. Same treatment as
    # `conflict_years_elapsed`, which runs from the ACD's 1946.
    #
    # The cumulative sum is taken on a *complete* country x year grid, so a year
    # with no events carries the running total forward instead of dropping out.
    # Filling it with a zero downstream would make the series fall, which is
    # what `validate` checks for.
    years = range(int(cy.year.min()), int(cy.year.max()) + 1)
    grid = pd.MultiIndex.from_product(
        [sorted(cy.iso3.unique()), years], names=["iso3", "year"]
    ).to_frame(index=False)
    cy = grid.merge(cy, on=["iso3", "year"], how="left")
    flow_cols = ["ged_deaths_best", "ged_deaths_civilians",
                 "ged_deaths_state_based", "ged_deaths_onesided"]
    for c in flow_cols:
        cy[c] = cy[c].fillna(0.0)
    cy = cy.sort_values(["iso3", "year"])
    cy["ged_deaths_cum"] = (cy.groupby("iso3", observed=True)
                              .ged_deaths_best.cumsum())
    note("ged_cum_history_first_year", int(cy.year.min()))
    note("ged_grid_country_years", len(cy))

    # The window slice is what the panel joins; the scope is judged on it too.
    win = cy[cy.year.between(YEAR_MIN, YEAR_MAX)].copy()
    note("ged_country_years", len(win))
    note("ged_countries", int(win.iso3.nunique()))
    note("ged_cum_range_in_window",
         [int(win.ged_deaths_cum.min()), int(win.ged_deaths_cum.max())])

    note("ged_country_years_with_events",
         int((win.ged_deaths_best > 0).sum()))
    # The scope runs on SELECT_YEAR_MIN..YEAR_MAX, which may be wider than the
    # panel window, so that trimming the analysis window does not re-select the
    # countries.
    sel = cy[cy.year.between(SELECT_YEAR_MIN, YEAR_MAX)]
    tot = sel.groupby("iso3").ged_deaths_best.sum()
    years25 = (sel[sel.ged_deaths_best >= 25].groupby("iso3").size()
                 .reindex(tot.index).fillna(0))
    scope = set(tot.index[(tot >= SCOPE_MIN_DEATHS) &
                          (years25 >= SCOPE_MIN_YEARS_25)])
    note("ged_scope_thresholds",
         {"min_deaths": SCOPE_MIN_DEATHS, "min_years_25": SCOPE_MIN_YEARS_25})
    note("ged_scope_countries_worldwide", len(scope))
    note("ged_country_totals",
         {i: int(v) for i, v in tot.sort_values(ascending=False).items()})
    note("ged_country_years_over_25",
         {i: int(v) for i, v in years25.items()})
    return win, scope


# ---------------------------------------------------------------------------
# 2. Skeleton: UCDP/PRIO
# ---------------------------------------------------------------------------
def build_skeleton(scope=None):
    acd = pd.read_csv(RAW / "UCDP PRIO Armed Conflict Dataset" /
                      "UcdpPrioConflict_v26_1.csv", encoding="latin-1")
    acd = strip_object_cols(acd, ["location", "side_a", "side_b", "territory_name"])
    note("ucdp_rows_total", len(acd))

    internal = acd[acd.type_of_conflict.isin([3, 4])].copy()
    note("ucdp_rows_type34", len(internal))

    # Years of conflict already elapsed, after Mehrl & Thurner (2020, p. 1180):
    # "a variable indicating how many years of conflict have passed before a
    # given observation... coded from the UCDP Armed Conflict Data". Their unit
    # is the conflict, so the country-level analogue is the number of earlier
    # calendar years in which the country had an active type 3/4 conflict.
    #
    # Counted over the ACD's whole history (1946 onwards), not from 2000: cutting
    # it at the panel window would reset every long-running war to zero in 2000
    # and make the variable an artefact of the window rather than a measure of
    # how long the country has been at war.
    hist = internal.copy()
    hist["location_name"] = hist.location.astype("string").str.strip()
    hist["iso3"] = to_iso3(hist.location_name)
    hist = hist[hist.iso3.notna()]
    active_hist = hist[["iso3", "year"]].drop_duplicates()
    note("ucdp_history_first_year", int(active_hist.year.min()))
    elapsed = {}
    for iso, grp in active_hist.groupby("iso3"):
        yrs = sorted(grp.year)
        for y in range(YEAR_MIN, YEAR_MAX + 1):
            elapsed[(iso, y)] = sum(1 for v in yrs if v < y)
    win = internal[internal.year.between(SELECT_YEAR_MIN, YEAR_MAX)].copy()
    note("ucdp_rows_type34_window", len(win))
    note("ucdp_selection_window", [SELECT_YEAR_MIN, YEAR_MAX])
    note("skeleton_panel_window", [YEAR_MIN, YEAR_MAX])

    # `location` may name several countries in one field; none do in this
    # subset, but splitting costs nothing and guards future vintages.
    win["loc_parts"] = win.location.astype(str).str.split(",")
    note("ucdp_multicountry_location_rows",
         int((win.loc_parts.map(len) > 1).sum()))
    long = win.explode("loc_parts").copy()
    long["location_name"] = long.loc_parts.astype("string").str.strip()
    long["iso3"] = to_iso3(long.location_name)

    unres = long.loc[long.iso3.isna(), "location_name"].value_counts()
    note("ucdp_unresolved_locations", unres.to_dict())
    long = long[long.iso3.notna()].copy()

    # Country-level composition of the window, for the audit trail: how many
    # years each country has of each conflict type.
    comp = (long.groupby("iso3")
                .apply(lambda g: {
                    "years_total": int(g.year.nunique()),
                    "years_type3": int(g.loc[g.type_of_conflict == 3, "year"].nunique()),
                    "years_type4": int(g.loc[g.type_of_conflict == 4, "year"].nunique()),
                    "conflicts": int(g.conflict_id.nunique())},
                    include_groups=False)
                .to_dict())
    note("skeleton_country_type_composition", comp)

    host3 = {i for i, v in comp.items() if v["years_type3"] > 0}
    only4 = sorted(set(comp) - host3)
    note("skeleton_countries_only_type4", {
        i: {**comp[i], "conflict_ids": sorted(
            long.loc[long.iso3 == i, "conflict_id"].unique().tolist()),
            "parties": sorted({f"{a} vs {b}" for a, b in zip(
                long.loc[long.iso3 == i, "side_a"],
                long.loc[long.iso3 == i, "side_b"])})}
        for i in only4})

    keep = set(comp)
    if SKELETON_REQUIRE_TYPE3:
        note("skeleton_countries_dropped_only_type4", only4)
        keep &= host3
    else:
        note("skeleton_countries_dropped_only_type4", [])
    if scope is not None:
        note("skeleton_countries_dropped_low_violence",
             sorted(set(comp) - scope))
        keep &= scope
    else:
        note("skeleton_countries_dropped_low_violence", [])
    note("skeleton_countries_before_scope", len(comp))
    note("skeleton_countries_dropped_total", sorted(set(comp) - keep))
    long = long[long.iso3.isin(keep)].copy()
    comp = {i: v for i, v in comp.items() if i in keep}

    countries = sorted(long.iso3.unique())
    note("skeleton_n_countries", len(countries))

    # Display name: the UCDP spelling, the skeleton's own source.
    names = (long.sort_values("year")
                 .groupby("iso3", observed=True).location_name.last())

    # Conflict-year aggregates over active type 3/4 conflicts.
    agg = (long.groupby(["iso3", "year"], observed=True)
               .agg(n_conflicts=("conflict_id", "nunique"),
                    incompatibility_terr=("incompatibility",
                                          lambda s: int(s.isin([1, 3]).any())))
               .reset_index())
    note("ucdp_active_country_years", len(agg))

    # Among the retained countries: how many active country-years exist only
    # because of a type-4 conflict. These stay in `n_conflicts` (they are wars
    # fought on the country's own soil, with foreign intervention), but the
    # modelling stage should know how much of the activity they carry.
    t3_years = set(map(tuple, long.loc[long.type_of_conflict == 3,
                                       ["iso3", "year"]].drop_duplicates()
                       .itertuples(index=False)))
    all_years = set(map(tuple, long[["iso3", "year"]].drop_duplicates()
                        .itertuples(index=False)))
    only4_years = sorted(all_years - t3_years)
    note("skeleton_active_only_via_type4_country_years", len(only4_years))
    note("skeleton_active_only_via_type4_by_country",
         pd.Series([i for i, _ in only4_years]).value_counts().to_dict()
         if only4_years else {})

    frame = pd.MultiIndex.from_product(
        [countries, range(YEAR_MIN, YEAR_MAX + 1)], names=["iso3", "year"]
    ).to_frame(index=False)
    frame["country"] = frame.iso3.map(names)
    # How the country entered the skeleton. Time-constant by construction: the
    # value is a property of the country over the whole 2000-2021 window, not of
    # the row's year.
    frame["conflict_years_elapsed"] = [
        elapsed.get((i, y), 0) for i, y in zip(frame.iso3, frame.year)]
    note("skeleton_conflict_years_elapsed_range",
         [int(frame.conflict_years_elapsed.min()),
          int(frame.conflict_years_elapsed.max())])
    frame["entry_type3"] = frame.iso3.map(
        lambda i: int(comp[i]["years_type3"] > 0)).astype(int)
    frame["entry_type4"] = frame.iso3.map(
        lambda i: int(comp[i]["years_type4"] > 0)).astype(int)
    note("skeleton_entry_flag_countries", {
        "entry_type3=1, entry_type4=0": sorted(
            i for i, v in comp.items()
            if v["years_type3"] > 0 and v["years_type4"] == 0),
        "entry_type3=1, entry_type4=1": sorted(
            i for i, v in comp.items()
            if v["years_type3"] > 0 and v["years_type4"] > 0),
        "entry_type3=0, entry_type4=1": sorted(
            i for i, v in comp.items() if v["years_type3"] == 0),
    })
    note("skeleton_entry_flag_counts",
         {k: len(v) for k, v in LOG["skeleton_entry_flag_countries"].items()})
    note("skeleton_rows", len(frame))

    frame = frame.merge(agg, on=["iso3", "year"], how="left")
    # Quiet years are an informative zero: UCDP lists a country-year only when a
    # conflict is active, so "no row" means "no active conflict", not "unknown".
    note("skeleton_quiet_years_zeroed", int(frame.n_conflicts.isna().sum()))
    frame["n_conflicts"] = frame.n_conflicts.fillna(0).astype(int)
    frame["incompatibility_terr"] = frame.incompatibility_terr.fillna(0).astype(int)
    active = set(map(tuple, agg[["iso3", "year"]].itertuples(index=False)))
    return frame, set(countries), names, active


# ---------------------------------------------------------------------------
# 2. NISAT mirror reconstruction
# ---------------------------------------------------------------------------
def load_nisat():
    n = pd.read_csv(NISAT, dtype=str, low_memory=False)
    note("nisat_rows_total", len(n))
    note("nisat_partner_name_distinct_raw", int(n.Partner_Name.nunique()))

    name_cols = ["Reporter_Name", "Partner_Name", "Reporter_Code", "Partner_Code",
                 "ImportOrExport", "Year", "Currency", "AuthOrDel",
                 "SmallArmsOnly", "Data_Source", "Value"]
    n = strip_object_cols(n, name_cols)
    note("nisat_partner_name_distinct_stripped", int(n.Partner_Name.nunique()))
    note("nisat_reporter_name_distinct_stripped", int(n.Reporter_Name.nunique()))

    # --- Year: 0.97% of the column is not a four-digit year -----------------
    y = pd.to_numeric(n.Year, errors="coerce")
    nonnum = n.Year[y.isna()]
    note("nisat_year_nonnumeric_rows", int(len(nonnum)))
    note("nisat_year_nonnumeric_values", nonnum.value_counts().head(30).to_dict())
    fiscal = pd.to_numeric(n.Year.str.extract(r"^(\d{4})\s*[-/]")[0], errors="coerce")
    n["year"] = y.fillna(fiscal)
    n["year_is_fiscal"] = y.isna() & n.year.notna()
    note("nisat_year_fiscal_booked_first", int(n.year_is_fiscal.sum()))
    dropped = n.year.isna()
    note("nisat_year_undatable_dropped", int(dropped.sum()))
    note("nisat_year_undatable_values",
         n.Year[dropped].value_counts().head(10).to_dict())
    n = n[~dropped].copy()
    n["year"] = n.year.astype(int)

    n["value_num"] = pd.to_numeric(n.Value, errors="coerce")
    n["reporter_iso3"] = to_iso3(n.Reporter_Name)
    n["partner_iso3"] = to_iso3(n.Partner_Name)
    return n


def nisat_code_name_audit(n):
    """Task 0: the code/name relation is not 1:1 in either direction, and both
    directions destroy exactly the within-variation the estimator needs. The
    join key is `iso3`; code and name are kept for audit only."""
    sub = n[n.partner_iso3.notna()]
    by_code = (sub.groupby("Partner_Code", observed=True)
                  .agg(n_iso=("partner_iso3", "nunique"), rows=("partner_iso3", "size")))
    by_iso = (sub.groupby("partner_iso3", observed=True)
                 .agg(n_code=("Partner_Code", "nunique"), rows=("Partner_Code", "size")))
    code_multi = by_code[by_code.n_iso > 1]
    iso_multi = by_iso[by_iso.n_code > 1]
    detail_code, detail_iso = {}, {}
    for code in code_multi.index:
        s = sub[sub.Partner_Code == code]
        detail_code[str(code)] = s.partner_iso3.value_counts().to_dict()
    for iso in iso_multi.index:
        s = sub[sub.partner_iso3 == iso]
        detail_iso[str(iso)] = s.Partner_Code.value_counts().to_dict()
    note("nisat_code_to_many_iso", detail_code)
    note("nisat_iso_to_many_code", detail_iso)


def nisat_mirror(n, targets, *, comtrade_only, year_lo, year_hi, tag, fx=None,
                 active=None):
    """Mirror-side small-arms import value per (recipient iso3, year).

    `nisat_sa_usd_import[i,t] = sum_j Value(reporter=j, partner=i, Export, t)`.
    Mirror only, never patched with the recipient's own import report: switching
    measurement system between country-years - and doing it along state capacity -
    shows up as a change in imports under a fixed-effects estimator while only
    the measurement changed.
    """
    p = f"{tag}_"
    base = n[(n.AuthOrDel == "Del") & (n.SmallArmsOnly == "Yes")].copy()
    note(p + "rows_del_smallarms", len(base))
    if comtrade_only:
        # Substring match: the stored value is '© Comtrade' and equality dies on
        # any encoding slip.
        base = base[base.Data_Source.str.contains("Comtrade", na=False)].copy()
        note(p + "rows_comtrade", len(base))
    base = base[base.year.between(year_lo, year_hi)].copy()
    note(p + "rows_window", len(base))

    exp = base[base.ImportOrExport == "Export"].copy()
    note(p + "rows_export", len(exp))

    # Currency audit (task 2 / task 7) over all export rows in the window.
    note(p + "currency_counts", exp.Currency.fillna("<empty>").value_counts().to_dict())
    note(p + "currency_counts_targets",
         exp.loc[exp.partner_iso3.isin(targets), "Currency"]
            .fillna("<empty>").value_counts().to_dict())

    # Drop the EU-as-reporter aggregate and anything else whose exporter does not
    # resolve to a country: summing those on top of member reports double counts.
    bad_rep = exp.reporter_iso3.isna()
    note(p + "export_rows_unresolved_reporter", int(bad_rep.sum()))
    note(p + "export_unresolved_reporter_names",
         exp.Reporter_Name[bad_rep].value_counts().head(10).to_dict())
    exp = exp[~bad_rep].copy()

    mir = exp[exp.partner_iso3.isin(targets)].copy()
    note(p + "mirror_rows_to_targets", len(mir))
    self_trade = mir.reporter_iso3 == mir.partner_iso3
    note(p + "mirror_self_trade_rows_dropped", int(self_trade.sum()))
    note(p + "mirror_self_trade_value_dropped",
         float(mir.value_num[self_trade].sum(skipna=True)))
    mir = mir[~self_trade].copy()

    # Fiscal-year rows inside the conflict subsample: booking a fiscal year to
    # its first calendar year is a timing measurement error in the regressor.
    note(p + "mirror_fiscal_rows", int(mir.year_is_fiscal.sum()))
    note(p + "mirror_fiscal_value", float(mir.value_num[mir.year_is_fiscal].sum()))

    # Currency conversion (robustness panel only).
    if fx is not None:
        mir, fxlog = convert_to_usd(mir, fx, p)
        LOG.update(fxlog)
    else:
        nonusd = mir.Currency.ne("USD") & mir.value_num.notna()
        if int(nonusd.sum()):
            raise SystemExit(
                f"STOP: {int(nonusd.sum())} non-USD valued rows in the main "
                f"subsample - the source filter did not bite as expected: "
                f"{mir.Currency[nonusd].value_counts().to_dict()}")
        mir["value_usd"] = mir.value_num

    # Byte-identical duplicates: NISAT exposes no record id, so they cannot be
    # told apart from two genuine shipments of the same goods in the same year.
    # Dropping them would be exactly as arbitrary as keeping them, so they are
    # kept; the counts below are the upper bound on the measurement error that
    # decision puts into the regressor. The key is every original NISAT column,
    # which reproduces the profile's byte-identical figure of 19,841 redundant
    # copies over the whole file (cross-checked below).
    dup_cols = [c for c in NISAT_COLUMNS if c in mir.columns]
    dmask = mir.duplicated(subset=dup_cols, keep="first")
    note(p + "mirror_duplicate_rows_kept", int(dmask.sum()))
    note(p + "mirror_duplicate_value_kept",
         float(mir.value_usd[dmask].sum(skipna=True)))
    note(p + "duplicate_rows_whole_file_crosscheck",
         int(n.duplicated(subset=dup_cols, keep="first").sum()))

    # Rows that name a shipment but carry no number: an export was reported, the
    # value was not. They cannot enter a sum, and they must not become a zero.
    # A country-year therefore counts as `mirror` only if at least one exporter
    # reported a *numeric* value there; where rows exist but every value is
    # missing, the value is unobserved and the country-year stays `none`. The
    # task defines `none` as "no exporter reported", which those country-years
    # technically fail, but writing the alternative - a zero - would be exactly
    # the false zero rule 1 forbids. The count below makes the choice visible.
    novalue = mir.value_usd.isna()
    note(p + "mirror_rows_without_numeric_value", int(novalue.sum()))
    all_rows = set(map(tuple, mir[["partner_iso3", "year"]].drop_duplicates()
                       .itertuples(index=False)))
    valued_rows = set(map(tuple, mir.loc[~novalue, ["partner_iso3", "year"]]
                          .drop_duplicates().itertuples(index=False)))
    note(p + "mirror_country_years_rows_but_no_value",
         sorted(f"{i} {t}" for i, t in (all_rows - valued_rows)))

    valued = mir[~novalue].copy()
    valued["grp"] = np.where(
        valued.reporter_iso3.isin(OECD_2021), "oecd",
        np.where(valued.reporter_iso3 == "RUS", "rus",
                 np.where(valued.reporter_iso3 == "CHN", "chn", "other")))
    note(p + "mirror_supplier_group_rows", valued.grp.value_counts().to_dict())
    note(p + "mirror_distinct_exporters", int(valued.reporter_iso3.nunique()))

    tot = (valued.groupby(["partner_iso3", "year"], observed=True)
                 .value_usd.sum().rename("nisat_sa_usd_import").reset_index())
    split = (valued.pivot_table(index=["partner_iso3", "year"], columns="grp",
                                values="value_usd", aggfunc="sum", observed=True)
                   .reset_index())
    for g in ["oecd", "rus", "chn", "other"]:
        if g not in split.columns:
            split[g] = np.nan
    split = split.rename(columns={g: f"nisat_sa_{g}" for g in
                                 ["oecd", "rus", "chn", "other"]})
    out = tot.merge(split, on=["partner_iso3", "year"], how="outer")
    # Within an observed (i,t) the four supplier columns partition the total, so
    # a group with no shipment there is a true zero, not a missing observation.
    for g in ["oecd", "rus", "chn", "other"]:
        out[f"nisat_sa_{g}"] = out[f"nisat_sa_{g}"].fillna(0.0)
    out["nisat_sa_usd_import_src"] = "mirror"
    out = out.rename(columns={"partner_iso3": "iso3"})
    note(p + "mirror_country_years", len(out))
    note(p + "mirror_duplicate_country_years",
         int(out.duplicated(["iso3", "year"]).sum()))

    # Price of the mirror-only decision: (i,t) pairs where the recipient's own
    # import report exists but no exporter reported anything.
    own = base[(base.ImportOrExport == "Import") &
               (base.reporter_iso3.isin(targets))].copy()
    own = own[own.partner_iso3.notna() & (own.reporter_iso3 != own.partner_iso3)]
    own_ct = (own.groupby(["reporter_iso3", "year"], observed=True)
                 .value_num.sum().reset_index()
                 .rename(columns={"reporter_iso3": "iso3",
                                  "value_num": "own_value_usd"}))
    merged = own_ct.merge(out[["iso3", "year"]].assign(has_mirror=1),
                          on=["iso3", "year"], how="left")
    only_own = merged[merged.has_mirror.isna()]
    note(p + "own_only_country_years", len(only_own))
    note(p + "own_only_value_sum", float(only_own.own_value_usd.sum()))
    note(p + "own_only_by_country",
         only_own.groupby("iso3").size().sort_values(ascending=False).to_dict())
    note(p + "own_report_country_years_total", len(own_ct))

    # Diagnostic: conflict partners and reporting exporters per year.
    def per_year_table(frame):
        return (frame.groupby("year", observed=True)
                     .agg(partners=("partner_iso3", "nunique"),
                          rows=("partner_iso3", "size"),
                          exporters=("reporter_iso3", "nunique"))
                     .to_dict("index"))

    note(p + "mirror_per_year", per_year_table(valued))
    # The same table restricted to country-years with an *active* conflict. The
    # panel is deliberately not built on those (task 4), but the reference bands
    # in the task description were computed on them, so this is the comparable
    # series.
    if active is not None:
        act = valued[[(i, t) in active for i, t in
                      zip(valued.partner_iso3, valued.year)]]
        note(p + "mirror_per_year_active_only", per_year_table(act))
        note(p + "mirror_rows_active_only", len(act))
    return out


def convert_to_usd(mir, fx, p):
    """Robustness panel: convert `Value` to USD at WDI `PA.NUS.FCRF`.

    The indicator is LCU per US$, so `value_usd = value / lcu_per_usd`. No
    interpolation: a (currency, year) pair with no published rate is dropped
    and counted.
    """
    log = {}
    mir = mir.copy()
    cur = mir.Currency.fillna("")
    unmapped = ~cur.isin(CURRENCY_TO_WDI) & mir.value_num.notna()
    log[p + "fx_rows_unmapped_currency_dropped"] = int(unmapped.sum())
    log[p + "fx_unmapped_currency_detail"] = (
        mir.loc[unmapped].groupby(cur[unmapped]).value_num
           .agg(["size", "sum"]).to_dict("index"))

    dead = cur.map(lambda c: CURRENCY_TO_WDI.get(c, "X") is None)
    log[p + "fx_rows_defunct_currency_dropped"] = int(dead.sum())
    log[p + "fx_defunct_currency_detail"] = (
        mir.loc[dead].groupby(cur[dead]).value_num
           .agg(["size", "sum"]).to_dict("index"))

    skk_bad = (cur == "SKK") & (mir.year > SKK_LAST_YEAR)
    log[p + "fx_rows_skk_after_2008_dropped"] = int(skk_bad.sum())
    log[p + "fx_skk_after_2008_value"] = float(mir.value_num[skk_bad].sum())

    keep = ~(unmapped | dead | skk_bad)
    mir = mir[keep].copy()
    cur = cur[keep]

    mir["wdi_code"] = cur.map(CURRENCY_TO_WDI)
    usd = mir.wdi_code == "__USD__"
    mir = mir.merge(fx, left_on=["wdi_code", "year"],
                    right_on=["country_code", "year"], how="left")
    rate = mir.lcu_per_usd.where(~usd.values, 1.0)
    missing = rate.isna() & mir.value_num.notna()
    log[p + "fx_rows_no_rate_dropped"] = int(missing.sum())
    log[p + "fx_no_rate_detail"] = (
        mir.loc[missing].groupby(["Currency", "year"]).size()
           .sort_values(ascending=False).head(20).to_dict())
    log[p + "fx_rate_examples"] = {
        f"EUR {y}": float(fx.loc[(fx.country_code == "EMU") & (fx.year == y),
                                 "lcu_per_usd"].iloc[0])
        for y in (2010, 2021)
        if ((fx.country_code == "EMU") & (fx.year == y)).any()}
    mir = mir[~missing].copy()
    rate = rate[~missing.values]
    mir["value_usd"] = mir.value_num / rate.values
    log[p + "fx_rows_converted_nonusd"] = int((mir.wdi_code != "__USD__").sum())
    return mir, log


# ---------------------------------------------------------------------------
# 3. UNHCR
# ---------------------------------------------------------------------------
def unhcr_applications(targets):
    a = pd.read_csv(RAW / "UNHCR_RefugeeDataFinder" / "asylum_applications.csv")
    a = strip_object_cols(a, ["Country of Asylum", "Country of Origin",
                              "Country of Asylum ISO", "Country of Origin ISO",
                              "Procedure Type", "Application type",
                              "Decision level", "App_pc"])
    note("unhcr_appl_rows_total", len(a))
    f = a[(a.App_pc == "P") & (a["Application type"] == "N") &
          (a["Decision level"] == "FI")].copy()
    note("unhcr_appl_rows_filtered", len(f))
    note("unhcr_appl_persons_filtered", int(f.Applied.sum()))
    note("unhcr_appl_procedure_types", f["Procedure Type"].value_counts().to_dict())

    # UNHCR ships its own ISO3; cross-check it against the harmoniser instead of
    # replacing it, then report the disagreements.
    f["iso_from_name"] = to_iso3(f["Country of Origin"])
    mism = f[(f.iso_from_name.notna()) &
             (f.iso_from_name != f["Country of Origin ISO"])]
    note("unhcr_appl_iso_name_disagreements",
         mism.groupby(["Country of Origin", "Country of Origin ISO",
                       "iso_from_name"]).size().to_dict())
    f["iso3"] = f["Country of Origin ISO"]
    note("unhcr_appl_rows_noncountry_origin",
         int(f.iso3.isin(["UNK", "XXA"]).sum()))

    # Which calendar years the filtered subsample covers at all. UNHCR changed
    # its `Application type` coding in 2006: `V` exists only for 2000-2005 and
    # `N` only from 2006, so the prescribed `N` filter leaves 2000-2005 with no
    # rows whatsoever. A zero there would not be "nobody applied", it would be
    # "this variable is not observed" - the exact confusion rule 1 forbids, so
    # those country-years are left `NaN` instead (see `assemble`).
    note("unhcr_appl_application_type_by_year",
         {str(int(y)): d.to_dict() for y, d in
          a.assign(t=a["Application type"].fillna("<NA>"))
           .pivot_table(index="Year", columns="t", values="Applied",
                        aggfunc="size", fill_value=0).iterrows()})
    covered = sorted(int(y) for y in f.Year.unique())
    note("unhcr_appl_years_covered", covered)
    note("unhcr_appl_years_uncovered_in_window",
         [y for y in range(YEAR_MIN, YEAR_MAX + 1) if y not in covered])
    note("unhcr_appl_pre2006_rows_under_V_code",
         int(((a["Application type"] == "V") & (a.App_pc == "P") &
              (a["Decision level"] == "FI")).sum()))

    g = f[f["Procedure Type"] == "G"]
    u = f[f["Procedure Type"] == "U"]
    out = (f.groupby(["iso3", "Year"], observed=True).Applied.sum()
            .rename("appl_total").reset_index()
            .merge(g.groupby(["iso3", "Year"], observed=True).Applied.sum()
                    .rename("appl_G").reset_index(), how="outer")
            .merge(u.groupby(["iso3", "Year"], observed=True).Applied.sum()
                    .rename("appl_U").reset_index(), how="outer"))
    out = out.rename(columns={"Year": "year"})
    for c in ["appl_total", "appl_G", "appl_U"]:
        out[c] = out[c].fillna(0.0)
    resid = out.appl_total - out.appl_G - out.appl_U
    note("unhcr_appl_residual_J_min", float(resid.min()))
    note("unhcr_appl_residual_J_sum", float(resid.sum()))
    if resid.min() < 0:
        raise SystemExit("STOP: appl_total - appl_G - appl_U is negative; the "
                         "filter or the aggregation is wrong.")
    return out


def unhcr_refugee_stock(targets):
    """Year-end refugee stock by country of origin. No flow is derived from it.

    A stock difference cannot identify a flow. The accounting identity is

        stock[t] - stock[t-1] = arrivals - (returns + resettlement +
                                 naturalisation + deaths + cessation +
                                 reclassification)

    - one equation, two unknowns. The difference identifies the *net* change,
    and truncating it at zero does not recover the gross outflow either; it only
    discards the years in which exits dominated. Iraq settles the point: the
    stock fell every year from 2012 to 2015 as refugees returned from Syria, so
    a truncated difference reads **zero outflow from Iraq in 2014** - the year
    of the IS offensive, when 91,939 Iraqis lodged asylum claims.

    So this returns the stock as a stock, and nothing else. The panel's genuine
    flow measure is `appl_total`: asylum applications lodged during the year,
    which UNHCR itself classifies as a flow figure. Its limit is the mirror
    image - it counts asylum-system entries, so it misses prima facie group
    recognition, which is how most of the Syrian and South Sudanese displacement
    was registered (Syria 2013: the stock rose 1,739,312 while 46,944
    applications were lodged). Neither variable is "the" outflow; both are in
    the panel, honestly named, and the choice belongs to the modelling stage.

    The census of the difference is still logged: it is the evidence for not
    deriving a flow. The modelling stage may still difference the stock itself -
    that is a specification choice, not a data product.
    """
    p = pd.read_csv(RAW / "UNHCR_RefugeeDataFinder" / "persons_of_concern.csv")
    p = strip_object_cols(p, ["Country of Asylum", "Country of Origin",
                              "Country of Asylum ISO", "Country of Origin ISO"])
    note("unhcr_poc_rows_total", len(p))
    p["iso_from_name"] = to_iso3(p["Country of Origin"])
    mism = p[(p.iso_from_name.notna()) &
             (p.iso_from_name != p["Country of Origin ISO"])]
    note("unhcr_poc_iso_name_disagreements",
         mism.groupby(["Country of Origin", "Country of Origin ISO",
                       "iso_from_name"]).size().to_dict())
    p["iso3"] = p["Country of Origin ISO"]
    note("unhcr_poc_rows_noncountry_origin",
         int(p.iso3.isin(["UNK", "XXA"]).sum()))

    stock = (p.groupby(["iso3", "Year"], observed=True).Refugees.sum()
              .rename("refugees_stock").reset_index()
              .rename(columns={"Year": "year"}))
    note("unhcr_poc_country_years", len(stock))
    note("unhcr_poc_year_min", int(stock.year.min()))

    lag = stock.rename(columns={"refugees_stock": "stock_lag1"}).copy()
    lag["year"] = lag.year + 1
    d = stock.merge(lag, on=["iso3", "year"], how="outer")
    delta = d.refugees_stock - d.stock_lag1
    note("unhcr_delta_nan_for_missing_side",
         int((d.refugees_stock.notna() & d.stock_lag1.isna()).sum()))

    # The sign census is reported on the panel's own cells - the skeleton
    # countries over 2000-2021 - because that is the series the truncation
    # actually acts on. The same census over the whole UNHCR calendar is logged
    # alongside it for context.
    full = d.assign(delta=delta)
    panel_cells = full[full.iso3.isin(targets) &
                       full.year.between(YEAR_MIN, YEAR_MAX)]
    for label, frame in [("panel", panel_cells), ("source", full)]:
        dd = frame.delta
        obs = dd.notna()
        note(f"refugee_delta_sign_counts_{label}", {
            "positive": int((dd > 0).sum()),
            "zero": int((dd == 0).sum()),
            "negative": int((dd < 0).sum()),
            "missing": int((~obs).sum())})
        note(f"refugee_delta_negative_share_{label}",
             round(float((dd < 0).sum() / max(int(obs.sum()), 1)), 4))
    neg = panel_cells[panel_cells.delta < 0].nsmallest(10, "delta")
    note("refugee_delta_largest_negatives",
         {f"{r.iso3} {int(r.year)}": float(r.delta) for _, r in neg.iterrows()})
    note("refugee_delta_negative_countries_in_panel",
         int(panel_cells.loc[panel_cells.delta < 0, "iso3"].nunique()))
    return d[["iso3", "year", "refugees_stock"]]


# ---------------------------------------------------------------------------
# 4. SIPRI
# ---------------------------------------------------------------------------
#: Head nouns that make a description a component or a sensor rather than a
#: weapon: SIPRI's own Engines / Sensors / Other categories. English compound
#: nouns are head-final, so the last word decides - `aircraft engine` is an
#: engine, `combat aircraft radar` a radar, while `ground surveillance aircraft`
#: is an aircraft. Matching anywhere in the string instead would put
#: `armoured engineer vehicle` under engines and `anti-radar missile` under
#: sensors.
COMPONENT_HEADS = {
    "radar", "radars", "sonar", "engine", "engines", "turret", "turrets",
    "chassis", "turbofan", "turbojet", "turboprop", "turbine", "reactor",
}


def classify_weapon(desc: str) -> str:
    """Three-way split of SIPRI's `Weapon description`, after Pamp et al. (2018)
    and Mehrl & Thurner (2020): weapons usable in civil war (aircraft, armoured
    vehicles, artillery, missiles), weapons not usable (air defence systems,
    anti-submarine weapons, satellites, ships), and the remainder that fits
    neither. First rule that matches wins; the remainder stays in `_other`
    rather than being forced into a group.

    This maps the free-text field onto SIPRI's own weapon categories. It is not
    an identification claim: whether the non-civil-war split can serve as an
    instrument is a modelling question, and this script does not answer it.
    """
    d = re.sub(r"\s+", " ", str(desc).lower().strip())
    head = d.split()[-1] if d.split() else ""

    # --- satellites ---------------------------------------------------------
    if "satellite" in d:
        return "noncw"

    # --- air defence systems ------------------------------------------------
    if re.search(r"air defence|air-defence|anti-aircraft|anti-ballistic|"
                 r"coastal defence system", d):
        return "noncw"
    if "surface-to-air missile" in d and not re.search(
            r"anti-ship|air-to-ground|land-attack", d):
        return "noncw"

    # --- components, engines and sensors: decided by the head noun ----------
    if head in COMPONENT_HEADS:
        return "other"
    if head == "system" or head == "systems":
        return "other"

    # --- aircraft (fixed wing, rotary, unmanned); the carrier is a ship -----
    if "aircraft carrier" in d:
        return "noncw"
    if re.search(r"aircraft|helicopter|drone|airship|\bugv\b", d):
        return "cw"

    # --- anti-submarine warfare weapons -------------------------------------
    if "anti-submarine" in d:
        return "noncw"

    # --- ships --------------------------------------------------------------
    if re.search(r"\bship\b|\bboat\b|boat\b|\bcraft\b|submarine|frigate|"
                 r"corvette|cruiser|destroyer|minesweeper|minehunter|minelayer|"
                 r"icebreaker|\btanker\b|\btug\b|gunboat", d) and not re.search(
            r"tank destroyer|submarine-launched|anti-ship", d):
        return "noncw"

    # --- missiles and guided munitions --------------------------------------
    if re.search(r"missile|guided bomb|guided glide bomb|guided rocket|"
                 r"guided shell|loitering munition", d):
        return "cw"

    # --- armoured vehicles --------------------------------------------------
    if re.search(r"armoured|\btank\b|tank destroyer|infantry fighting vehicle|"
                 r"fire-support vehicle|light tank|training tank", d):
        return "cw"

    # --- artillery ----------------------------------------------------------
    if re.search(r"towed gun|self-propelled gun|self-propelled mortar|"
                 r"\bmortar\b|multiple rocket launcher", d):
        return "cw"

    # --- naval weapons and everything else ----------------------------------
    return "other"


def build_sipri(targets):
    path = RAW / "Sipri" / "trade-register.csv"
    with open(path, "r", encoding="latin-1") as fh:
        skip = next(i for i, line in enumerate(fh)
                    if line.startswith("Recipient,Supplier"))
    note("sipri_header_line", skip + 1)
    s = pd.read_csv(path, skiprows=skip, encoding="latin-1")
    note("sipri_deal_rows", len(s))
    s = strip_object_cols(s, ["Recipient", "Supplier", "Weapon description",
                              "Year(s) of delivery", "status"])
    s["recipient_iso3"] = to_iso3(s.Recipient)
    s["supplier_iso3"] = to_iso3(s.Supplier)
    unres = s.loc[s.recipient_iso3.isna(), "Recipient"].value_counts()
    note("sipri_unresolved_recipients_rows", int(s.recipient_iso3.isna().sum()))
    note("sipri_unresolved_recipients", unres.head(40).to_dict())

    tiv = pd.to_numeric(s["SIPRI TIV of delivered weapons"], errors="coerce")
    s["tiv"] = tiv
    note("sipri_rows_no_delivered_tiv", int(tiv.isna().sum()))

    s = s[s.recipient_iso3.isin(targets)].copy()
    note("sipri_rows_to_targets", len(s))
    noyear = s["Year(s) of delivery"].isna()
    note("sipri_rows_no_delivery_year_dropped", int(noyear.sum()))
    note("sipri_tiv_no_delivery_year_dropped", float(s.tiv[noyear].sum()))
    s = s[~noyear].copy()
    notiv = s.tiv.isna()
    note("sipri_target_rows_no_tiv_dropped", int(notiv.sum()))
    s = s[~notiv].copy()

    # `Year(s) of delivery` is a semicolon-separated list of the explicit years
    # ('1979; 1980; 1981'), not a hyphenated range; hyphenated ranges are parsed
    # too, defensively. The TIV covers the whole set of years, so it is spread
    # evenly over them: booking it to the first year manufactures spikes.
    def years_of(cell):
        out = []
        for part in str(cell).split(";"):
            part = part.strip()
            if not part:
                continue
            m = re.fullmatch(r"(\d{4})\s*-\s*(\d{4})", part)
            if m:
                out.extend(range(int(m.group(1)), int(m.group(2)) + 1))
            elif re.fullmatch(r"\d{4}", part):
                out.append(int(part))
        return out

    s["years"] = s["Year(s) of delivery"].map(years_of)
    bad = s.years.map(len) == 0
    note("sipri_rows_unparseable_years_dropped", int(bad.sum()))
    s = s[~bad].copy()

    s["n_years"] = s.years.map(len)
    multi = s.n_years > 1
    note("sipri_deals_spread_over_multiple_years", int(multi.sum()))
    note("sipri_tiv_spread_over_multiple_years", float(s.tiv[multi].sum()))
    note("sipri_max_delivery_years_in_one_deal", int(s.n_years.max()))
    note("sipri_max_delivery_span_years",
         int(max((max(y) - min(y) + 1) for y in s.years)))
    note("sipri_delivery_year_count_distribution",
         s.n_years.value_counts().sort_index().head(15).to_dict())

    s["tiv_per_year"] = s.tiv / s.n_years
    s["cat"] = s["Weapon description"].map(classify_weapon)
    note("sipri_category_rows", s.cat.value_counts().to_dict())
    note("sipri_category_tiv", s.groupby("cat").tiv.sum().round(2).to_dict())
    other_desc = (s[s.cat == "other"].groupby("Weapon description").tiv.sum()
                   .sort_values(ascending=False))
    note("sipri_other_descriptions_tiv", other_desc.round(1).head(40).to_dict())
    note("sipri_description_category_map",
         s.groupby(["cat", "Weapon description"]).size()
          .reset_index().groupby("cat")["Weapon description"]
          .apply(lambda x: sorted(x)).to_dict())

    long = s.explode("years").copy()
    long["year"] = long.years.astype(int)
    long = long[long.year.between(YEAR_MIN, YEAR_MAX)].copy()
    note("sipri_delivery_year_rows_in_window", len(long))

    tot = (long.groupby(["recipient_iso3", "year"], observed=True)
               .tiv_per_year.sum().rename("sipri_tiv_import").reset_index())
    sp = (long.pivot_table(index=["recipient_iso3", "year"], columns="cat",
                           values="tiv_per_year", aggfunc="sum", observed=True)
              .reset_index())
    for c in ["cw", "noncw", "other"]:
        if c not in sp.columns:
            sp[c] = np.nan
    sp = sp.rename(columns={"cw": "sipri_tiv_cw", "noncw": "sipri_tiv_noncw",
                            "other": "sipri_tiv_other"})
    out = tot.merge(sp, on=["recipient_iso3", "year"], how="outer")
    for c in ["sipri_tiv_cw", "sipri_tiv_noncw", "sipri_tiv_other"]:
        out[c] = out[c].fillna(0.0)
    out = out.rename(columns={"recipient_iso3": "iso3"})
    note("sipri_country_years", len(out))
    note("sipri_duplicate_country_years", int(out.duplicated(["iso3", "year"]).sum()))
    return out


# ---------------------------------------------------------------------------
# 5. WDI and Polity
# ---------------------------------------------------------------------------
def read_wdi(path: Path, value_name: str, *, drop_aggregates=True):
    df = pd.read_csv(path, skiprows=4, encoding="utf-8-sig")
    year_cols = [c for c in df.columns if re.fullmatch(r"\d{4}", str(c))]
    key = f"wdi_{value_name}"
    note(key + "_rows_raw", len(df))
    if drop_aggregates:
        meta = pd.read_csv(path.parent / ("Metadata_Country_" + path.name),
                           encoding="utf-8-sig")
        aggregates = set(meta.loc[meta.Region.isna(), "Country Code"])
        before = len(df)
        df = df[~df["Country Code"].isin(aggregates)].copy()
        note(key + "_aggregate_rows_dropped", before - len(df))
        note(key + "_aggregate_codes_dropped", sorted(aggregates))
    long = df.melt(id_vars=["Country Name", "Country Code"],
                   value_vars=year_cols, var_name="year", value_name=value_name)
    long["year"] = long.year.astype(int)
    long = long.rename(columns={"Country Code": "iso3"})
    long = long[long[value_name].notna()][["iso3", "year", value_name]]
    note(key + "_country_year_observations", len(long))
    return long


def build_fx():
    path = (RAW / "Official exchange rate (LCU per US$, period average)" /
            "API_PA.NUS.FCRF_DS2_en_csv_v2_256813.csv")
    # Aggregates are kept here on purpose: EMU *is* the euro-area row the EUR
    # conversion needs.
    fx = read_wdi(path, "lcu_per_usd", drop_aggregates=False)
    return fx.rename(columns={"iso3": "country_code"})


def build_polity(targets):
    pol = pd.read_csv(RAW / "POLITY5_PRC_WIDEF.csv", dtype=str)
    note("polity_rows_raw", len(pol))
    note("polity_indicators", pol.INDICATOR.nunique())
    sub = pol[pol.INDICATOR == "POLITY5_PRC_POLITY2"].copy()
    note("polity_rows_polity2", len(sub))
    year_cols = [c for c in pol.columns if re.fullmatch(r"\d{4}", str(c))]
    note("polity_last_year_in_file", max(int(c) for c in year_cols))
    long = sub.melt(id_vars=["REF_AREA", "REF_AREA_LABEL"], value_vars=year_cols,
                    var_name="year", value_name="polity")
    long["year"] = long.year.astype(int)
    long["polity"] = pd.to_numeric(long.polity, errors="coerce")
    long = long.rename(columns={"REF_AREA": "iso3"})
    long = long[long.polity.notna()].copy()
    special = long.polity.isin([-66, -77, -88])
    note("polity_special_codes_in_file", int(special.sum()))
    note("polity_special_codes_detail",
         long.loc[special].groupby(["iso3", "year"]).polity.first().to_dict())
    note("polity_special_codes_in_subsample",
         int((special & long.iso3.isin(targets) &
              long.year.between(YEAR_MIN, YEAR_MAX)).sum()))
    long.loc[special, "polity"] = np.nan
    note("polity_countries", int(long.iso3.nunique()))
    by_year = long.groupby("year").iso3.nunique()
    note("polity_countries_per_year_tail",
         by_year.loc[by_year.index >= 2014].to_dict())
    well_covered = by_year[by_year > 10]
    note("polity_last_well_covered_year", int(well_covered.index.max()))
    thin = by_year[(by_year.index > well_covered.index.max())]
    note("polity_thin_years_detail",
         {int(y): sorted(long.loc[long.year == y, "iso3"].unique())
          for y in thin.index})
    note("polity_missing_target_countries",
         sorted(set(targets) - set(long.iso3.unique())))
    return long[["iso3", "year", "polity"]]


# ---------------------------------------------------------------------------
# 6. Assembly
# ---------------------------------------------------------------------------
COLUMNS = ["iso3", "country", "year", "n_conflicts", "incompatibility_terr",
           "entry_type3", "entry_type4", "conflict_years_elapsed",
           "ged_deaths_best", "ged_deaths_cum", "ged_deaths_civilians",
           "ged_deaths_state_based", "ged_deaths_onesided",
           "refugees_stock", "appl_total",
           "appl_G", "appl_U", "nisat_sa_usd_import", "nisat_sa_usd_import_src",
           "nisat_sa_oecd", "nisat_sa_rus", "nisat_sa_chn", "nisat_sa_other",
           "sipri_tiv_import", "sipri_tiv_cw", "sipri_tiv_noncw",
           "sipri_tiv_other", "pop", "gdppc", "gdppc_lag1", "polity"]


def assemble(skeleton, nis, appl, poc, sipri, pop, gdppc, gdppc_lag, polity,
             tag, ged=None):
    p = f"{tag}_"
    df = skeleton.copy()
    if ged is not None:
        assert not ged.duplicated(["iso3", "year"]).any()
        df = df.merge(ged, on=["iso3", "year"], how="left")
    for other, keys in [(nis, ["iso3", "year"]), (appl, ["iso3", "year"]),
                        (poc, ["iso3", "year"]), (sipri, ["iso3", "year"]),
                        (pop, ["iso3", "year"]), (gdppc, ["iso3", "year"]),
                        (gdppc_lag, ["iso3", "year"]), (polity, ["iso3", "year"])]:
        assert not other.duplicated(keys).any(), f"duplicate keys in {other.columns}"
        df = df.merge(other, on=keys, how="left")

    # NISAT: no mirror observation stays NaN. Writing a zero here would say "no
    # arms were imported" where the data only says "no exporter reported", and
    # non-reporting travels with state capacity and sanctions status - that is,
    # with the determinants of the outcome.
    df["nisat_sa_usd_import_src"] = df.nisat_sa_usd_import_src.fillna("none")
    none_mask = df.nisat_sa_usd_import_src == "none"
    for c in ["nisat_sa_usd_import", "nisat_sa_oecd", "nisat_sa_rus",
              "nisat_sa_chn", "nisat_sa_other"]:
        df.loc[none_mask, c] = np.nan
    note(p + "panel_src_none_rows", int(none_mask.sum()))
    note(p + "panel_src_none_share", round(float(none_mask.mean()), 4))
    note(p + "panel_src_none_by_country",
         df[none_mask].groupby("iso3").size().sort_values(ascending=False).to_dict())
    note(p + "panel_src_mirror_rows", int((~none_mask).sum()))

    # Asylum applications: zero where nobody applied - but only in the years the
    # filtered source actually covers. Receiving states report applications, so
    # inside a covered year the absence of a row is a reported absence. For a
    # year the filter leaves empty (2000-2005, where UNHCR used the `V`
    # application-type code that this filter excludes) nothing is observed, and
    # the country-years stay `NaN`.
    covered = set(LOG.get("unhcr_appl_years_covered", []))
    in_covered = df.year.isin(covered)
    appl_missing = df.appl_total.isna()
    note(p + "panel_appl_zero_filled_rows",
         int((appl_missing & in_covered).sum()))
    note(p + "panel_appl_nan_uncovered_years_rows",
         int((~in_covered).sum()))
    note(p + "panel_appl_uncovered_years",
         sorted(df.loc[~in_covered, "year"].unique().tolist()))
    for c in ["appl_total", "appl_G", "appl_U"]:
        df.loc[in_covered, c] = df.loc[in_covered, c].fillna(0.0)
        df.loc[~in_covered, c] = np.nan

    # GED: zero where no event was recorded. GED covers 1989-2025, so every
    # panel year is inside its coverage, and "no event" means "no recorded
    # lethal violence on this territory that year" - an observation, not a gap.
    ged_cols = ["ged_deaths_best", "ged_deaths_cum", "ged_deaths_civilians",
                "ged_deaths_state_based", "ged_deaths_onesided"]
    if ged_cols[0] in df.columns:
        note(p + "panel_ged_zero_filled_rows", int(df.ged_deaths_best.isna().sum()))
        for c in ged_cols:
            df[c] = df[c].fillna(0.0)
        note(p + "panel_ged_zero_rows", int((df.ged_deaths_best == 0).sum()))
        note(p + "panel_ged_deaths_total", int(df.ged_deaths_best.sum()))

    # SIPRI TIV: zero where no transfer was identified (the register is a record
    # of identified deals, so absence is an identified absence).
    sipri_missing = df.sipri_tiv_import.isna()
    note(p + "panel_sipri_zero_filled_rows", int(sipri_missing.sum()))
    for c in ["sipri_tiv_import", "sipri_tiv_cw", "sipri_tiv_noncw",
              "sipri_tiv_other"]:
        df[c] = df[c].fillna(0.0)

    # POC stock and the controls keep their NaN: no imputation, no carry-forward.
    note(p + "panel_refugees_stock_missing", int(df.refugees_stock.isna().sum()))
    note(p + "panel_refugees_stock_zero", int((df.refugees_stock == 0).sum()))
    note(p + "panel_pop_missing", int(df["pop"].isna().sum()))
    note(p + "panel_gdppc_missing", int(df.gdppc.isna().sum()))
    note(p + "panel_gdppc_lag1_missing", int(df.gdppc_lag1.isna().sum()))
    note(p + "panel_polity_missing", int(df.polity.isna().sum()))
    note(p + "panel_polity_missing_2021",
         int(df.polity.isna()[df.year == 2021].sum()))
    note(p + "panel_pop_coverage", round(float(df["pop"].notna().mean()), 4))
    note(p + "panel_gdppc_coverage", round(float(df.gdppc.notna().mean()), 4))
    note(p + "panel_pop_missing_by_country",
         df[df["pop"].isna()].groupby("iso3").size().to_dict())
    note(p + "panel_gdppc_missing_by_country",
         df[df.gdppc.isna()].groupby("iso3").size().to_dict())
    note(p + "panel_polity_missing_by_country",
         df[df.polity.isna()].groupby("iso3").size().to_dict())
    note(p + "panel_active_conflict_rows", int((df.n_conflicts > 0).sum()))

    # Rectangle rows that precede the state's own existence. The rectangle is
    # required (rule 2), so they stay in; but the zeros the rules above wrote on
    # them are not reported zeros, they are rows for a unit that did not exist.
    # Detected as a *leading* block with no UNHCR stock, no active conflict and
    # no mirror observation - the signature of a country that is not yet there.
    pre = []
    for iso, grp in df.sort_values("year").groupby("iso3"):
        blank = (grp.refugees_stock.isna() & (grp.n_conflicts == 0) &
                 (grp.nisat_sa_usd_import_src == "none")).values
        k = 0
        while k < len(blank) and blank[k]:
            k += 1
        if k >= 5:                       # a long leading block, not a data gap
            pre.append((iso, int(grp.year.iloc[0]), int(grp.year.iloc[k - 1]), k))
    note(p + "panel_leading_blank_blocks",
         {f"{i} {y0}-{y1}": k for i, y0, y1, k in pre})
    return df[COLUMNS]


def validate(df, tag, *, years):
    p = f"{tag}_"
    probs = []
    n_c = df.iso3.nunique()
    if len(df) != n_c * len(years):
        probs.append(f"row count {len(df)} != {n_c} x {len(years)}")
    per = df.groupby("iso3").year.agg(["count", "min", "max", "nunique"])
    if not (per["nunique"] == len(years)).all():
        probs.append("some country does not have every calendar year")
    if df.duplicated(["iso3", "year"]).any():
        probs.append("duplicate (iso3, year)")

    resid = (df.appl_total - df.appl_G - df.appl_U).dropna()
    if (resid < -1e-9).any():
        probs.append("appl_total - appl_G - appl_U < 0")
    note(p + "check_appl_residual_min",
         float(resid.min()) if len(resid) else None)
    if df.appl_total.notna().any():
        yrs = set(df.loc[df.appl_total.notna(), "year"])
        if yrs & set(df.loc[df.appl_total.isna(), "year"]):
            probs.append("appl_total is NaN for only part of a calendar year")

    s = df[["nisat_sa_oecd", "nisat_sa_rus", "nisat_sa_chn",
            "nisat_sa_other"]].sum(axis=1, min_count=4)
    diff = (s - df.nisat_sa_usd_import).abs()
    worst = float(diff.max(skipna=True)) if diff.notna().any() else 0.0
    note(p + "check_nisat_split_max_abs_error", worst)
    if worst > 1e-6:
        probs.append(f"supplier split does not sum to the total (max {worst})")

    s2 = df[["sipri_tiv_cw", "sipri_tiv_noncw", "sipri_tiv_other"]].sum(axis=1)
    d2 = (s2 - df.sipri_tiv_import).abs().max()
    note(p + "check_sipri_split_max_abs_error", float(d2))
    if d2 > 1e-6:
        probs.append(f"TIV split does not sum to the total (max {d2})")

    for col in ["entry_type3", "entry_type4"]:
        if (df.groupby("iso3")[col].nunique() != 1).any():
            probs.append(f"{col} is not time-constant within country")
        if not df[col].isin([0, 1]).all():
            probs.append(f"{col} is not 0/1")
    if ((df.entry_type3 == 0) & (df.entry_type4 == 0)).any():
        probs.append("a country is in the skeleton with both entry flags 0")
    note(p + "check_entry_flag_groups",
         df.groupby(["entry_type3", "entry_type4"]).iso3.nunique().to_dict())

    if "ged_deaths_best" in df.columns:
        for c in ["ged_deaths_best", "ged_deaths_cum", "ged_deaths_civilians",
                  "ged_deaths_state_based", "ged_deaths_onesided"]:
            if (df[c] < 0).any() or df[c].isna().any():
                probs.append(f"{c} is negative or missing")
        # The cumulative series must never fall, and must be at least the
        # year's own deaths.
        drops = (df.sort_values(["iso3", "year"])
                   .groupby("iso3", observed=True).ged_deaths_cum.diff())
        if (drops.dropna() < -1e-6).any():
            probs.append("ged_deaths_cum decreases within a country")
        if (df.ged_deaths_cum < df.ged_deaths_best - 1e-6).any():
            probs.append("ged_deaths_cum is below the year's own deaths")
        part = df.ged_deaths_state_based + df.ged_deaths_onesided
        if (part > df.ged_deaths_best + 1e-6).any():
            probs.append("state-based + one-sided exceeds total GED deaths")
        if (df.ged_deaths_civilians > df.ged_deaths_best + 1e-6).any():
            probs.append("civilian deaths exceed total GED deaths")
        note(p + "check_ged_nonstate_residual",
             float((df.ged_deaths_best - part).sum()))

    none = df.nisat_sa_usd_import_src == "none"
    if df.loc[none, ["nisat_sa_usd_import", "nisat_sa_oecd", "nisat_sa_rus",
                     "nisat_sa_chn", "nisat_sa_other"]].notna().any().any():
        probs.append("src == 'none' rows carry a non-NaN NISAT value")

    if (df.refugees_stock.dropna() < 0).any():
        probs.append("refugees_stock is negative")
    if {"refugee_flow", "refugee_delta_raw"} & set(df.columns):
        probs.append("a flow was derived from the stock after all")

    if 2021 in years and df.loc[df.year == 2021, "polity"].notna().any():
        probs.append("polity is not NaN for 2021")
    if df.polity.isin([-66, -77, -88]).any():
        probs.append("polity still contains -66/-77/-88")

    note(p + "check_problems", probs)
    return probs


def gdppc_calendar_lag_check(df, gdppc_src, tag):
    """Acceptance criterion 10, verified by a calendar join, not by shift()."""
    src = gdppc_src.rename(columns={"gdppc": "gdppc_src"}).copy()
    src["year"] = src.year + 1
    chk = df[["iso3", "year", "gdppc_lag1"]].merge(src, on=["iso3", "year"],
                                                   how="left")
    have = chk.gdppc_src.notna()
    bad = int((chk.gdppc_lag1[have] != chk.gdppc_src[have]).sum())
    extra = int((chk.gdppc_lag1.notna() & ~have).sum())
    note(f"{tag}_check_gdppc_lag_mismatches", bad)
    note(f"{tag}_check_gdppc_lag_present_without_source", extra)
    return bad + extra


# ---------------------------------------------------------------------------
# 7. Cross-panel comparison, watch-list diagnostics, log dump
# ---------------------------------------------------------------------------
def compare_panels(main, alt):
    """Compares the two panels on the window they share.

    Their windows differ (2000-2021 vs 2000-2017), so they can only be set
    against each other on the common one.
    """
    common = main.merge(alt[["iso3", "year", "nisat_sa_usd_import",
                             "nisat_sa_usd_import_src"]],
                        on=["iso3", "year"], suffixes=("_main", "_alt"))
    note("compare_common_window_rows", len(common))
    note("compare_main_observed", int(common.nisat_sa_usd_import_main.notna().sum()))
    note("compare_alt_observed", int(common.nisat_sa_usd_import_alt.notna().sum()))
    both = common[common.nisat_sa_usd_import_main.notna() &
                  common.nisat_sa_usd_import_alt.notna()]
    note("compare_both_observed", len(both))
    note("compare_correlation_level",
         round(float(both.nisat_sa_usd_import_main.corr(
             both.nisat_sa_usd_import_alt)), 4) if len(both) > 2 else None)
    note("compare_correlation_log",
         round(float(np.log1p(both.nisat_sa_usd_import_main).corr(
             np.log1p(both.nisat_sa_usd_import_alt))), 4) if len(both) > 2 else None)
    note("compare_alt_only_rows",
         int((common.nisat_sa_usd_import_main.isna() &
              common.nisat_sa_usd_import_alt.notna()).sum()))
    note("compare_main_only_rows",
         int((common.nisat_sa_usd_import_main.notna() &
              common.nisat_sa_usd_import_alt.isna()).sum()))
    return common, both


#: The countries whose mirror coverage is the acceptance test for the whole
#: reconstruction: on the recipient's own import report they would drop out.
WATCH = ["SYR", "IRQ", "SOM", "AFG", "YEM", "COD", "MMR"]


def watch_diagnostics(main):
    note("diag_mirror_years_by_watch_country",
         {k: int(((main.iso3 == k) &
                  (main.nisat_sa_usd_import_src == "mirror")).sum())
          for k in WATCH})
    note("diag_active_conflict_rows", int((main.n_conflicts > 0).sum()))


def mehrl_thurner_benchmark(main):
    """Benchmarks the two arms variables against Mehrl & Thurner (2020, Table 1).

    Their unit is the conflict-dyad-year over 1992-2011 and ours the country-year
    over 2000-2021, so the levels cannot match exactly. What the comparison tests
    is whether the reconstruction lands on the same measure and the same scale -
    the log means are the informative part.
    """
    act = main[main.n_conflicts > 0]
    out = {}
    for key, col in [("mcw_tiv", "sipri_tiv_import"),
                     ("smallarms_usd", "nisat_sa_usd_import")]:
        v = act[col].dropna()
        pos = v[v > 0]
        out[key] = {
            "n": int(len(v)),
            "mean": float(v.mean()),
            "min": float(v.min()),
            "max": float(v.max()),
            "zeros": int((v == 0).sum()),
            "ln_n": int(len(pos)),
            "ln_mean": round(float(np.log(pos).mean()), 2),
            "ln_min": round(float(np.log(pos).min()), 2),
            "ln_max": round(float(np.log(pos).max()), 2),
        }
    note("mt_benchmark_ours", out)
    note("mt_benchmark_active_rows", int(len(act)))
    return out


def write_log():
    """Dumps `LOG` to `panel_build_log.json`, from which the ledger is written."""
    import json

    def jsonable(obj):
        if isinstance(obj, dict):
            return {(" | ".join(map(str, k)) if isinstance(k, tuple) else str(k)):
                    jsonable(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple, set)):
            return [jsonable(v) for v in obj]
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        return obj

    path = OUT / "panel_build_log.json"
    path.write_text(json.dumps(jsonable(LOG), indent=1, default=str,
                               ensure_ascii=False), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ged, scope = build_ged()
    skeleton, targets, names, active = build_skeleton(scope=scope)
    ged = ged[ged.iso3.isin(targets)].copy()

    n = load_nisat()
    nisat_code_name_audit(n)

    appl = unhcr_applications(targets)
    poc = unhcr_refugee_stock(targets)
    sipri = build_sipri(targets)

    pop = read_wdi(RAW / "Population, total" /
                   "API_SP.POP.TOTL_DS2_en_csv_v2_257210.csv", "pop")
    gdppc = read_wdi(RAW / "GDP per capita (constant 2015 US$)" /
                     "API_NY.GDP.PCAP.KD_DS2_en_csv_v2_256881.csv", "gdppc")
    gdppc_lag = gdppc.rename(columns={"gdppc": "gdppc_lag1"}).copy()
    gdppc_lag["year"] = gdppc_lag.year + 1
    polity = build_polity(targets)
    fx = build_fx()

    # --- main panel: mirror, Comtrade only, 2000-2021 -----------------------
    nis_main = nisat_mirror(n, targets, comtrade_only=True,
                            year_lo=YEAR_MIN, year_hi=YEAR_MAX, tag="main",
                            active=active)
    main = assemble(skeleton, nis_main, appl, poc, sipri, pop, gdppc,
                    gdppc_lag, polity, "main", ged=ged)
    probs = validate(main, "main", years=range(YEAR_MIN, YEAR_MAX + 1))
    probs += ["gdppc_lag1 does not match the WDI calendar value"] * \
        min(1, gdppc_calendar_lag_check(main, gdppc, "main"))

    # --- robustness panel: every source, 2000-2017, FX-converted ------------
    alt_skeleton = skeleton[skeleton.year.between(ALT_YEAR_MIN, ALT_YEAR_MAX)].copy()
    nis_alt = nisat_mirror(n, targets, comtrade_only=False,
                           year_lo=ALT_YEAR_MIN, year_hi=ALT_YEAR_MAX,
                           tag="alt", fx=fx, active=active)
    alt = assemble(alt_skeleton, nis_alt, appl, poc, sipri, pop, gdppc,
                   gdppc_lag, polity, "alt", ged=ged)
    probs_alt = validate(alt, "alt", years=range(ALT_YEAR_MIN, ALT_YEAR_MAX + 1))
    probs_alt = [p for p in probs_alt if "polity is not NaN for 2021" not in p]
    probs_alt += ["gdppc_lag1 does not match the WDI calendar value"] * \
        min(1, gdppc_calendar_lag_check(alt, gdppc, "alt"))

    compare_panels(main, alt)
    watch_diagnostics(main)
    mehrl_thurner_benchmark(main)

    main.to_csv(OUT / "panel_country_year.csv", index=False, encoding="utf-8")
    alt.to_csv(OUT / "panel_country_year_allsources.csv", index=False,
               encoding="utf-8")
    note("main_panel_rows", len(main))
    note("alt_panel_rows", len(alt))
    note("all_problems", probs + probs_alt)
    write_log()

    print(f"main panel: {len(main)} rows, {main.iso3.nunique()} countries")
    print(f"alt panel : {len(alt)} rows, {alt.iso3.nunique()} countries")
    print("PROBLEMS:", probs + probs_alt if (probs + probs_alt) else "none")


if __name__ == "__main__":
    main()
