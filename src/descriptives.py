"""Leiro elemzes (4.1) adatbetoltoi: netto fegyverkereskedelem vs. netto migracio.

A ket kvadrans-abra (SIPRI es NISAT) ugyanazt a migracios oldalt es ugyanazt a
kvadrans-logikat hasznalja, csak a fegyverkereskedelmi mertek mas. Ezek a
fuggvenyek azt a kozos reszt tartjak egy helyen, hogy a ket abra garantaltan
ugyanabbol a szambol keszuljon.

Idoablak: 2000-2020, migracios referenciaev 2020 (UN DESA 2020-as kiadas). A
NISAT `Value` nincs dollarra konvertalva, es 1999 elott az EUR-cimkezett sorok
valojaban ECU-t jelentenek -- a 2000-2020-as ablak ezt megkeruli, mert minden
sora az euro bevezetese utani.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

WINDOW_START, WINDOW_END = 2000, 2020
MIGRATION_YEAR = 2020

DESA_YEARS = [1990, 1995, 2000, 2005, 2010, 2015, 2020]
DESA_HEADER_ROW = 10

#: SIPRI `Recipient`/`Supplier` -> UN DESA 2020 orszagnev. A 2020-as kiadas meg
#: a "Turkey" nevet hasznalja (az ENSZ 2022-ben nevezte at Turkiye-re).
SIPRI_TO_UNDESA_NAME = {
    "Bolivia": "Bolivia (Plurinational State of)",
    "Bosnia-Herzegovina": "Bosnia and Herzegovina",
    "Brunei": "Brunei Darussalam",
    "Cote d'Ivoire": "Côte d'Ivoire",
    "DR Congo": "Democratic Republic of the Congo",
    "Iran": "Iran (Islamic Republic of)",
    "Laos": "Lao People's Democratic Republic",
    "Moldova": "Republic of Moldova",
    "North Korea": "Dem. People's Republic of Korea",
    "Palestine": "State of Palestine",
    "Russia": "Russian Federation",
    "Saint Vincent": "Saint Vincent and the Grenadines",
    "South Korea": "Republic of Korea",
    "Syria": "Syrian Arab Republic",
    "Taiwan": "China, Taiwan Province of China",
    "Tanzania": "United Republic of Tanzania",
    "Turkiye": "Turkey",
    "United States": "United States of America",
    "Venezuela": "Venezuela (Bolivarian Republic of)",
    "eSwatini": "Eswatini",
}

#: NISAT `Reporter_Name` -> UN DESA 2020 orszagnev. Szandekosan kimarad az
#: "European Union" (nem allam), a "Taiwan (ROC)" (a UN DESA nem publikalja) es
#: a "Caribbean Netherlands ... / Netherlands Antilles" (tobb mai terulet egy
#: tortenelmi kodba vonva).
NISAT_TO_UNDESA_NAME = {
    "Antigua & Barbuda": "Antigua and Barbuda",
    "Bolivia": "Bolivia (Plurinational State of)",
    "Bosnia-Herzegovina": "Bosnia and Herzegovina",
    "Burma": "Myanmar",
    "Cameroun": "Cameroon",
    "Cape Verde": "Cabo Verde",
    "China (PRC)": "China",
    "Congo (Republic of)": "Congo",
    "Czech Republic": "Czechia",
    "Democratic Republic of the Congo / Zaire (former)": "Democratic Republic of the Congo",
    "East Timor": "Timor-Leste",
    "Germany (Federal Republic)": "Germany",
    "Hong Kong": "China, Hong Kong SAR",
    "Iran": "Iran (Islamic Republic of)",
    "Ivory Coast": "Côte d'Ivoire",
    "Korea; South (ROK)": "Republic of Korea",
    "Laos": "Lao People's Democratic Republic",
    "Macao": "China, Macao SAR",
    "Macedonia": "North Macedonia",
    "Maldive Islands": "Maldives",
    "Micronesia (Federated States of)": "Micronesia (Fed. States of)",
    "Russia / USSR (Former)": "Russian Federation",
    "Samoa / Western Samoa (former)": "Samoa",
    "Sao Tome-Principe": "Sao Tome and Principe",
    "Serbia / Yugoslavia (former) / Serbia & Montenegro (former)": "Serbia",
    "St. Kitts-Nevis": "Saint Kitts and Nevis",
    "St. Lucia": "Saint Lucia",
    "St. Vincent and the Grenadines": "Saint Vincent and the Grenadines",
    "Surinam": "Suriname",
    "Swaziland": "Eswatini",
    "Syria": "Syrian Arab Republic",
    "Tanzania": "United Republic of Tanzania",
    "Tonga Islands": "Tonga",
    "Turks and Caicos": "Turks and Caicos Islands",
    "Venezuela": "Venezuela (Bolivarian Republic of)",
    "Vietnam": "Viet Nam",
}

#: NISAT `Currency` -> World Bank orszag a `PA.NUS.FCRF` (LCU/USD) tablaban. A
#: valutat az orszag helyett a valuta szerint keressuk: a riportor nem mindig a
#: sajat penznemeben jelent.
CURRENCY_TO_WB_COUNTRY = {
    "GBP": "United Kingdom", "SEK": "Sweden", "CHF": "Switzerland",
    "ZAR": "South Africa", "CAD": "Canada", "AUD": "Australia",
    "NOK": "Norway", "DKK": "Denmark", "THB": "Thailand", "JPY": "Japan",
    "ALL": "Albania", "INR": "India", "RUB": "Russian Federation",
    "MYR": "Malaysia", "SKK": "Slovak Republic", "EEK": "Estonia",
    "CSK": "Czechia", "EUR": "Euro area",
}

#: Az EU Tanacsa altal 1998-12-31-en rogzitett, visszavonhatatlan euro-atvaltasi
#: aranyok (regi egyseg / 1 EUR). Csak 1999 utani sorokon fordulnak elo.
LEGACY_EURO_FIXED = {
    "DEM": 1.95583, "ITL": 1936.27, "ESP": 166.386,
    "BEF": 40.3399, "NLG": 2.20371, "FIM": 5.94573,
}

QUADRANT_ORDER = [
    "Nettó exportőr, nettó bevándorlási célpont",
    "Nettó exportőr, nettó kivándorlási forrás",
    "Nettó importőr, nettó bevándorlási célpont",
    "Nettó importőr, nettó kivándorlási forrás",
]


def zscore(s: pd.Series) -> pd.Series:
    return (s - s.mean()) / s.std(ddof=0)


# ------------------------------------------------------- migracios oldal

def undesa_net_migrant_stock(path, year: int = MIGRATION_YEAR) -> pd.DataFrame:
    """Orszag-szintu netto migrans-allomany a bilateralis UN DESA matrixbol.

    A valodi oszlopfejek a 10. sorban vannak, utana celorszag x szarmazasi
    orszag parok nemenkenti es evenkenti bontasban. Az `Immigrant stock` a
    celorszag, az `Emigrant stock` a szarmazasi orszag szerinti osszegzes --
    minden partnerre, csak "Both sexes", csak a celevre.
    """
    raw = pd.read_excel(path, sheet_name="Table 1", header=None)
    body = raw.iloc[DESA_HEADER_ROW + 1:].reset_index(drop=True)

    meta = body.iloc[:, 0:7].copy()
    meta.columns = ["Index", "Destination", "Notes of destination",
                    "Destination location code", "Type of data of destination",
                    "Origin", "Origin location code"]
    meta["dest_is_country"] = meta["Type of data of destination"].notna()
    # UN DESA adatkviork: az M49 kozbenso regio "Australia/New Zealand" (kod 927)
    # adattipus-kodot kap, pedig regio.
    meta.loc[meta["Destination location code"] == 927, "dest_is_country"] = False
    meta["origin_is_country"] = pd.to_numeric(
        meta["Origin location code"], errors="coerce") < 900

    block = body.iloc[:, 7:7 + len(DESA_YEARS)].copy()   # "Both sexes"
    block.columns = DESA_YEARS
    long = pd.concat([meta, block], axis=1).melt(
        id_vars=list(meta.columns), value_vars=DESA_YEARS,
        var_name="Year", value_name="Migrants")
    long["Migrants"] = pd.to_numeric(long["Migrants"], errors="coerce")
    sel = long[long["Year"].astype(int) == year]

    immigrant = (sel[sel["dest_is_country"]]
                 .assign(Destination=lambda x: x["Destination"].str.rstrip("*").str.strip())
                 .groupby("Destination")["Migrants"].sum().rename("Immigrant stock"))
    emigrant = (sel[sel["origin_is_country"]]
                .assign(Origin=lambda x: x["Origin"].str.rstrip("*").str.strip())
                .groupby("Origin")["Migrants"].sum().rename("Emigrant stock"))

    out = (pd.concat([immigrant, emigrant], axis=1).dropna()
           .rename_axis("Country").reset_index())
    out["Net migrant stock"] = out["Immigrant stock"] - out["Emigrant stock"]
    out["Net migrant stock (z-score)"] = zscore(out["Net migrant stock"])
    return out


# --------------------------------------------------- fegyverkereskedelem

def sipri_net_trade(path, lo: int = WINDOW_START, hi: int = WINDOW_END) -> pd.DataFrame:
    """Netto SIPRI TIV-kereskedelem orszagonkent, UN DESA nevekre mappelve.

    A fajl 11 header-sort tartalmaz es cp1252 kodolasu. Az egzakt duplikatumok
    kiesnek (kulonben ugyanaz az ugylet ketszer szamolodna), a szallitasi ev
    nelkuli ugyletek is. Egy ugylet tobb szallitasi evet is felsorolhat
    ("2008;2009;2010") -- a leszallitott TIV ilyenkor egyenletesen oszlik szet.
    """
    from .countries import to_permanent_country_name

    raw = pd.read_csv(path, skiprows=11, encoding="cp1252", low_memory=False)
    df = raw.drop_duplicates()
    df = df.dropna(subset=["Year(s) of delivery"]).copy()

    years = df["Year(s) of delivery"].astype(str).str.split(";")
    df["tiv_per_year"] = df["SIPRI TIV of delivered weapons"] / years.str.len()
    df["Year(s) of delivery"] = years
    df = df.explode("Year(s) of delivery")
    df["year"] = df["Year(s) of delivery"].str.strip().astype(int)
    win = df[df["year"].between(lo, hi)].copy()

    imports = win.groupby(to_permanent_country_name(win["Recipient"]))["tiv_per_year"].sum()
    exports = win.groupby(to_permanent_country_name(win["Supplier"]))["tiv_per_year"].sum()

    out = pd.DataFrame({"Total imports": imports, "Total exports": exports}).fillna(0.0)
    out["Net trade"] = out["Total exports"] - out["Total imports"]
    out["Net trade (z-score)"] = zscore(out["Net trade"])
    out = out.rename_axis("Country (permanent name)").reset_index()
    out["Country"] = out["Country (permanent name)"].map(
        lambda n: SIPRI_TO_UNDESA_NAME.get(n, n))
    return out.drop(columns=["Country (permanent name)"])


def _wb_fx_table(path) -> pd.Series:
    fx = pd.read_csv(path, skiprows=3)
    year_cols = [c for c in fx.columns if str(c).isdigit()]
    long = fx.melt(id_vars=["Country Name"], value_vars=year_cols,
                   var_name="Year", value_name="LCU_per_USD")
    long["Year"] = long["Year"].astype(int)
    return long.set_index(["Country Name", "Year"])["LCU_per_USD"]


def nisat_net_trade(nisat_path, fx_path, lo: int = WINDOW_START,
                    hi: int = WINDOW_END) -> pd.DataFrame:
    """Netto NISAT kezifegyver-kereskedelem orszagonkent, USD-ben.

    Tisztitasi dontesek: csak `AuthOrDel == "Del"` (tenyleges szallitas); csak
    valodi orszag-partnerek (`Partner_Code >= 0`, a negativ kodok alpartnerek);
    onkereskedelem kizarva; egzakt duplikatumok torolve. A riportor sajat
    bevallott export/import szerepe szerint aggregalunk, nem bilateralis parok
    szintjen -- igy a NISAT ismert tukrozesi problemaja nem duplaz.
    """
    fx_by_country_year = _wb_fx_table(fx_path)

    def fx_rate(currency, year):
        if currency == "USD":
            return 1.0
        if currency in LEGACY_EURO_FIXED:
            return LEGACY_EURO_FIXED[currency] * fx_by_country_year.get(
                ("Euro area", year), np.nan)
        country = CURRENCY_TO_WB_COUNTRY.get(currency)
        return np.nan if country is None else fx_by_country_year.get((country, year), np.nan)

    n = pd.read_csv(nisat_path, dtype=str).drop_duplicates()
    n["value"] = pd.to_numeric(n["Value"].str.strip(), errors="coerce")
    n["partner"] = pd.to_numeric(n["Partner_Code"], errors="coerce")
    n["reporter"] = pd.to_numeric(n["Reporter_Code"], errors="coerce")
    n["year"] = pd.to_numeric(n["Year"].str.strip(), errors="coerce")
    # ~1% a sorok kozul fiskalis ev-intervallumot tart ("2005-06") -- az elso evre
    # konyveljuk; ami ezutan sem parse-olhato ("Unspecified Year"), az kiesik.
    fiscal = n["year"].isna() & n["Year"].str.match(r"^\d{4}-\d{2,4}$", na=False)
    n.loc[fiscal, "year"] = n.loc[fiscal, "Year"].str.slice(0, 4).astype(float)

    n = n[n["AuthOrDel"].eq("Del") & n["value"].notna() & n["year"].notna()
          & (n["partner"] >= 0) & (n["reporter"] != n["partner"])]
    n = n[n["year"].astype(int).between(lo, hi)].copy()
    n["year"] = n["year"].astype(int)

    n["fx"] = [fx_rate(c, y) for c, y in zip(n["Currency"], n["year"])]
    n = n[n["fx"].notna()].copy()
    n["Value_USD"] = n["value"] / n["fx"]

    exports = n[n["ImportOrExport"] == "Export"].groupby("Reporter_Name")["Value_USD"].sum()
    imports = n[n["ImportOrExport"] == "Import"].groupby("Reporter_Name")["Value_USD"].sum()

    out = pd.DataFrame({"Total exports": exports, "Total imports": imports}).fillna(0.0)
    out["Net trade"] = out["Total exports"] - out["Total imports"]
    out["Net trade (z-score)"] = zscore(out["Net trade"])
    out = out.rename_axis("NISAT_Country").reset_index()
    out["Country"] = out["NISAT_Country"].str.strip().map(
        lambda x: NISAT_TO_UNDESA_NAME.get(x, x))
    return out


# -------------------------------------------------------------- kvadransok

def classify_quadrant(x: float, y: float) -> str:
    """Kvadrans az x (netto kereskedelem) es y (netto allomany) elojele szerint."""
    if x > 0:
        return QUADRANT_ORDER[0] if y > 0 else QUADRANT_ORDER[1]
    return QUADRANT_ORDER[2] if y > 0 else QUADRANT_ORDER[3]


def quadrant_section(df: pd.DataFrame, title: str) -> str:
    q = [classify_quadrant(x, y)
         for x, y in zip(df["Net trade"], df["Net migrant stock"])]
    frame = df.assign(Quadrant=q)
    lines = [f"## {title}", ""]
    for name in QUADRANT_ORDER:
        countries = sorted(frame.loc[frame["Quadrant"] == name, "Country"])
        lines += [f"### {name} ({len(countries)} ország)", ""]
        lines += [f"- {c}" for c in countries]
        lines.append("")
    return "\n".join(lines)


def outliers(df: pd.DataFrame, threshold: float = 2.0) -> list:
    """|z-score| > threshold barmelyik tengelyen."""
    mask = ((df["Net trade (z-score)"].abs() > threshold)
            | (df["Net migrant stock (z-score)"].abs() > threshold))
    return df.loc[mask, "Country"].tolist()
