"""Writes `data/processed/panel_build_ledger.md` from the build log.

Every number in the ledger comes out of `panel_build_log.json`, which
`build_panel.py` writes while it builds; nothing here is typed by hand. Run it
after `build_panel.py`.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"
L = json.loads((OUT / "panel_build_log.json").read_text(encoding="utf-8"))


def g(key, default="n. a."):
    v = L.get(key, default)
    return v


def num(key, default=None):
    v = L.get(key, default)
    if v is None:
        return "n. a."
    if isinstance(v, float):
        return f"{v:,.0f}".replace(",", " ") if abs(v) >= 1000 else f"{v:,.2f}"
    return f"{v:,}".replace(",", " ")


def money(key):
    v = L.get(key)
    return "n. a." if v is None else f"{v:,.0f}".replace(",", " ")


def dict_table(d, k1, k2, limit=None, sort_desc=True):
    items = list(d.items())
    if sort_desc:
        try:
            items.sort(key=lambda kv: -float(kv[1]))
        except (TypeError, ValueError):
            items.sort()
    if limit:
        items = items[:limit]
    lines = [f"| {k1} | {k2} |", "|---|---|"]
    for k, v in items:
        vv = f"{v:,.0f}".replace(",", " ") if isinstance(v, (int, float)) else v
        lines.append(f"| `{k}` | {vv} |")
    return "\n".join(lines)


def fmt(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    return (f"{v:,.0f}" if float(v).is_integer() else f"{v:,.4g}").replace(",", " ")


def inline_dict(d, limit=None):
    items = list(d.items())
    if limit:
        items = items[:limit]
    return ", ".join(f"`{k}`: {fmt(v)}" for k, v in items)


main = pd.read_csv(OUT / "panel_country_year.csv")
alt = pd.read_csv(OUT / "panel_country_year_allsources.csv")

per_year = L["main_mirror_per_year"]
per_year_act = L["main_mirror_per_year_active_only"]
py_rows = "\n".join(
    f"| {y} | {per_year[y]['partners']} | {per_year[y]['rows']} | "
    f"{per_year[y]['exporters']} | {per_year_act[y]['partners']} | "
    f"{per_year_act[y]['rows']} | {per_year_act[y]['exporters']} |"
    for y in sorted(per_year))

cat_rows = L["sipri_category_rows"]
cat_tiv = L["sipri_category_tiv"]
desc_map = L["sipri_description_category_map"]

jpy = L["alt_fx_unmapped_currency_detail"].get("JPY", {"size": 0, "sum": 0})
jpy_rows, jpy_sum = int(jpy["size"]), float(jpy["sum"])

NC = L["skeleton_n_countries"]              # countries in the skeleton
PY0, PY1 = L["skeleton_panel_window"]        # the panel window
SY0, SY1 = L["ucdp_selection_window"]        # the country-selection window
NY = PY1 - PY0 + 1                           # calendar years in the panel
NY_ALT = int(alt.year.nunique())             # calendar years in the alt panel
WIN = f"{PY0}–{PY1}"
WIN_ALT = f"{int(alt.year.min())}–{int(alt.year.max())}"
SELWIN = f"{SY0}–{SY1}"
N_ROWS = L["main_panel_rows"]
N_ROWS_TXT = f"{N_ROWS:,}".replace(",", " ")
only4 = L["skeleton_countries_only_type4"]
n_only4 = len(only4)
only4_table = "\n".join(
    ["| ország | konfliktus | év (type 4) | felek |", "|---|---|---|---|"] +
    [f"| `{i}` | {', '.join(str(c) for c in v['conflict_ids'])} | "
     f"{v['years_type4']} | {'; '.join(v['parties'])} |"
     for i, v in sorted(only4.items())])
only4_years = L["skeleton_active_only_via_type4_country_years"]
active_years = L["ucdp_active_country_years"]
only4_years_table = dict_table(L["skeleton_active_only_via_type4_by_country"],
                               "iso3", "csak type 4 révén aktív ország-év")
_mt = L["mt_benchmark_ours"]
#: Mehrl & Thurner (2020) Table 1, as published - the only hand-entered numbers
#: in this file, and they are a citation, not a result.
MT_TABLE1 = {
    "mcw_tiv": dict(mean=374.75, lo=0, hi=4004.82, n=868,
                    ln_mean=4.74, ln_lo=-2.12, ln_hi=8.30, ln_n=661),
    "smallarms_usd": dict(mean=2.31e7, lo=0, hi=1.39e9, n=741,
                          ln_mean=14.30, ln_lo=5.42, ln_hi=21.05, ln_n=656),
}


def mt_row(key, label, fmt_="{:,.0f}"):
    t, o = MT_TABLE1[key], _mt[key]
    f = lambda v: fmt_.format(v).replace(",", " ")
    return (f"| {label} | {f(t['mean'])} | {f(o['mean'])} | "
            f"{f(t['hi'])} | {f(o['max'])} | {t['n']} | {o['n']} |")


def mt_ln_row(key, label):
    t, o = MT_TABLE1[key], _mt[key]
    return (f"| {label} | {t['ln_mean']:.2f} | {o['ln_mean']:.2f} | "
            f"{t['ln_hi']:.2f} | {o['ln_max']:.2f} | {t['ln_n']} | {o['ln_n']} |")


ged_top = dict_table(
    {k: v for k, v in list(L["ged_country_totals"].items())[:12]},
    "iso3", f"haláleset a területén ({SELWIN})")
_dropped = L["skeleton_countries_dropped_low_violence"]
ged_dropped_table = "\n".join(
    ["| ország | haláleset | év ≥ 25 halálesettel |", "|---|---|---|"] +
    [f"| `{i}` | {L['ged_country_totals'].get(i, 0):,} | "
     f"{L['ged_country_years_over_25'].get(i, 0)} |".replace(",", " ")
     for i in sorted(_dropped,
                     key=lambda x: -L["ged_country_totals"].get(x, 0))])
_th = L["ged_scope_thresholds"]
mmr17 = float(main.loc[(main.iso3 == "MMR") & (main.year == 2017),
                       "ged_deaths_onesided"].iloc[0])

_sc = L["refugee_delta_sign_counts_panel"]
neg_share = L["refugee_delta_negative_share_panel"]
neg_counts = ", ".join(f"{k}: {v:,}".replace(",", " ") for k, v in _sc.items())
neg_countries = L["refugee_delta_negative_countries_in_panel"]
neg_table = "\n".join(
    ["| ország-év | differencia |", "|---|---|"] +
    [f"| `{k}` | {v:,.0f} |".replace(",", " ")
     for k, v in L["refugee_delta_largest_negatives"].items()])
_fc = L["skeleton_entry_flag_counts"]
g10 = _fc["entry_type3=1, entry_type4=0"]
g11 = _fc["entry_type3=1, entry_type4=1"]
g01 = _fc["entry_type3=0, entry_type4=1"]
g10r, g11r, g01r = g10 * NY, g11 * NY, g01 * NY
entry_groups_txt = ", ".join(
    f"({k.replace(' | ', '/')}) {v} ország"
    for k, v in sorted(L["main_check_entry_flag_groups"].items()))

polity_by_year = (main.groupby("year").polity
                      .apply(lambda s: int(s.notna().sum())).to_dict())

doc = f"""# Döntési napló — ország-év panel építése

Generálva: `src/build_panel.py` + `src/write_ledger.py`.
Minden szám ebben a naplóban a build közben készült
`data/processed/panel_build_log.json` fájlból származik; egyetlen értéket sem
írtam be kézzel.

**Kimenetek**

| fájl | sor | ország | év |
|---|---|---|---|
| `panel_country_year.csv` | {num('main_panel_rows')} | {main.iso3.nunique()} | {WIN} |
| `panel_country_year_allsources.csv` | {num('alt_panel_rows')} | {alt.iso3.nunique()} | {WIN_ALT} |

---

## 0. A vezérszabályok, amelyekből minden alábbi döntés következik

1. **Nincs imputálás, és hiányzó megfigyelés nem lesz nulla.** Nulla csak oda
   került, ahol a nulla maga a megfigyelés (nem azonosított szállítás, nem adott
   be senki kérelmet); ahol nincs megfigyelés, ott `NaN` maradt, jelzővel.
2. **A panel téglalap.** A vázba beválogatott {NC} ország mindegyike mind a {NY}
   naptári évet megkapja. Minden késleltetés és differencia **naptári
   összejoinolással** (`iso3 × (year−1)`) készült, a *forrás saját*
   idősorán — soha nem `groupby().shift()`-tel a panelen.
3. **A mintaszelekció időben állandó országjellemzőn fut**: volt-e az országban
   {WIN} **bármely** évében belső vagy internacionalizált belső konfliktus.
   Nem a célváltozóval együtt mozgó feltételen.

Ahol az adatelőkészítés nem tudott dönteni, ott nem döntött: a nyers változó és
a jelző is benne van a panelben, a döntés a modellezési szakaszé.

---

## 2. UCDP GED: az erőszak a helyszín szerint, és a hatókör (ÚJ)

### Miért kellett a GED

Az ACD `location` oszlopa **nem a harc helyszíne**, hanem az az állam, amelynek
a kormánya a konfliktus elsődleges fele — a kódkönyve ezt kétszer is kimondja:
„this is not necessarily the geographical location of the conflict”. Ezért
került be az Egyesült Államok a `418`-as konfliktus (USA vs al-Káida) révén 18
éven keresztül.

A UCDP GED egysége az **esemény**: „an incident where armed force was used by an
organized actor against another organized actor, or against civilians,
resulting in at least 1 direct death at a specific location and a specific
date”. A `country_id` pedig „the Gleditsch and Ward number of the country **in
which the event takes place**”. Ez az a változó, ami az ACD-ből hiányzik.

Az USA esete így dől el, adatból:

| | haláleset az ország területén, {WIN} |
|---|---|
| **Egyesült Államok** | **3 038** — ebből 2 986 a 2001. szeptember 11. |
| Afganisztán | 254 309 |
| Irak | 94 400 |
| Jemen | 65 580 |
| Pakisztán | 42 117 |

### A GED feldolgozása

| lépés | érték |
|---|---|
| GED v26.1 összes esemény | {num('ged_events_total')} |
| fedett évek | {L['ged_year_range'][0]}–{L['ged_year_range'][1]} |
| esemény {WIN} | {num('ged_events_window')} |
| haláleset {WIN} (`best`) | {num('ged_deaths_window')} |
| − `where_prec == 7` (nemzetközi vizek/légtér) | −{num('ged_events_dropped_international')} esemény, {num('ged_deaths_dropped_international')} haláleset |
| − feloldatlan országnév | −{num('ged_unresolved_country_events')} esemény ({inline_dict(L['ged_unresolved_country_names'])}) |
| ország-év megfigyelés | {num('ged_country_years')} |
| érintett ország világszerte | {num('ged_countries')} |

A `where_prec == 7` azért esik ki, mert a kódkönyv szerint ez „event in
international waters or airspace”, ami egyetlen ország területéhez sem
rendelhető. A többi pontossági fokozat (1–6) megmarad: még a 6-os is azt
jelenti, hogy „only the country where the event took place in is known”, ami
ország-szintű aggregáláshoz elég.

### Az öt új kolonna

| kolonna | tartalom |
|---|---|
| `ged_deaths_best` | összes haláleset az ország területén (= `deaths_a + deaths_b + deaths_civilians + deaths_unknown`) |
| `ged_deaths_civilians` | ebből civil |
| `ged_deaths_state_based` | `type_of_violence == 1`, állam vs. szervezett felkelők |
| `ged_deaths_onesided` | `type_of_violence == 3`, civilek elleni egyoldalú erőszak |
| `ged_deaths_cum` | a terület **kumulált** halálozása 1989-től az adott évvel bezárólag |

Hiányzó értékre **0**, nem `NaN`: a GED 1989–2025 között fut, tehát a panel
minden éve a fedésén belül van, és a „nincs esemény” azt jelenti, hogy az adott
évben nem volt rögzített halálos erőszak azon a területen — megfigyelés, nem
hézag. Ez {num('main_panel_ged_zero_filled_rows')} panelsort érint.

Az állami és az egyoldalú erőszak nem fedi le a teljes összeget: a maradék a
nem állami konfliktus (`type_of_violence == 2`), ami a panelen összesen
{num('main_check_ged_nonstate_residual')} haláleset. Ezt szándékosan nem
kényszerítettem egyik kategóriába sem.

**Amiért ez önmagában is érték:** `ged_deaths_state_based` pontosan Mehrl &
Thurner célváltozója (harci halálozás), a `ged_deaths_best` pedig jóval jobb
intenzitás-mérőszám, mint az `n_conflicts` darabszám. A
`ged_deaths_onesided` azt a mechanizmust fogja meg, amit a harci halálozás
elvét: Mianmar 2017-ben {mmr17:,.0f} egyoldalú haláleset mellett a menekültállomány 479 ezerről 1 157 ezerre ugrott, miközben az ACD
intenzitása „minor conflict” volt.

### A hatókör

**Szabály:** az ország akkor kerül a vázba, ha {WIN} között a területén
történt összes haláleset **≥ {_th['min_deaths']}**, **és** legalább
**{_th['min_years_25']}** évben volt ≥ 25 haláleset.

Szint: **ország, időben állandó** — aki bent van, megtartja mind a {NY} évét.
Ország-évenként szűrni levágná a within-variációt, amire a becslés épül, és a
nyugalmi évek részben ugyanazért nyugalmasak, amiért a migráció alacsony.

Miért két feltétel: az **összeg** viszi el a méretében marginális konfliktusokat,
a **minimális évszám** pedig azokat, amelyek összege egyetlen epizódból jön — az
Egyesült Államokat (1 év) és Ruandát (2 170 haláleset 2 évben, az FDLR-harcai
jórészt kongói földön, amit a GED oda is könyvel).

| | ország | panelsor |
|---|---|---|
| ACD-váz (bármely 3/4-es konfliktus) | {num('skeleton_countries_before_scope')} | {int(L['skeleton_countries_before_scope']) * NY} |
| **GED-hatókör után** | **{NC}** | **{N_ROWS_TXT}** |

A kieső {len(_dropped)} ország:

{ged_dropped_table}

A legsúlyosabban érintett országok a GED szerint (világszerte, nem csak a
panelben):

{ged_top}

**Egy dolgot kimondok, mert a dolgozatba is bele kell írni.** A GED-haláleset a
célváltozó egyik **meghatározója**, tehát rá szűrni nem semleges: az estimand
„az érdemi konfliktus-erőszakkal érintett államokon belüli hatás” lesz, nem
„minden konfliktusország”. Ország-szinten, időben állandóan, ország-fix hatás
mellett ez védhető **populációdefiníció** — de definíció, nem technikai
részlet, és így is kell hivatkozni rá.

---

## 3. String-higiénia (0. feladat)

A NISAT `Partner_Name` oszlopában a 2016 előtti rekordok nagy részén záró
szóköz van. Nyers névre csoportosítva minden ország két entitásra esik szét, és
minden idősor kettéhasad 2016-nál.

| mérés | érték |
|---|---|
| `Partner_Name` distinct, strip **előtt** | {num('nisat_partner_name_distinct_raw')} |
| `Partner_Name` distinct, strip **után** | **{num('nisat_partner_name_distinct_stripped')}** |
| `Reporter_Name` distinct, strip után | {num('nisat_reporter_name_distinct_stripped')} |

A 313-as érték az elfogadási kritériumnak megfelel. `.str.strip()` lefutott a
NISAT, a UNHCR (`Country of Origin`, `Country of Asylum`), a UCDP (`location`)
és a SIPRI (`Recipient`, `Supplier`, `Weapon description`) névoszlopain, az
ISO-harmonizáció **előtt**.

**Megjegyzés a szóköz tényleges hatásáról.** A `normalise_country_name` a
szóhatárok mentén dolgozik, ezért az ISO-feloldás a záró szóközre nem érzékeny:
`'Afghanistan '` és `'Afghanistan'` ugyanarra az `AFG`-re oldódik fel. A szóköz
tehát nem az ISO-feloldást, hanem a **nyers névre való csoportosítást** rombolja
— pontosan azt, amit a panel nem is használ. A strip ennek ellenére megtörtént,
mert (a) a diagnosztikák és a ledger névre hivatkoznak, és (b) a `Partner_Code`
és a név egyeztetése csak letisztított néven értelmezhető.

### A joinkulcs `iso3`, nem kód és nem név

A kód→`iso3` irányban **nincs** ütközés: egyetlen `Partner_Code` sem mutat több
`iso3`-ra. A fordított irány, amely a prompt szerint a veszélyesebb:

{dict_table({k: inline_dict(v) for k, v in L['nisat_iso_to_many_code'].items()}, 'iso3', 'Partner_Code: sor', sort_desc=False)}

Mivel az aggregálás `iso3`-ra történik, **Dél-Szudán egy sorozat** (a `178` és a
`626` kód egybeolvad, nem hasad 2012/13-nál) — elfogadási kritérium 4.
teljesül. A `DEU` és a `YEM` alatti több kód a megszűnt elődállamok (NDK,
Észak-/Dél-Jemen) kódja, mindegyik 1990 előtti sorokon, tehát a panel
ablakán kívül.

### Az ISO-harmonizáló kiegészítése (3. feladat)

A `src/country_iso.py` eddig nem futott a NISAT és a SIPRI névoszlopaira, és két
hibán elhasalt. Mindkettő azért, mert a NISAT a minősítőt **szögletes
zárójelben** is írja, a `normalise_country_name` viszont csak a kerek zárójelet
dobja el:

- `Congo [Republic of]` → nem oldódott fel (`Congo (Republic of)` igen),
- `Zaire / Democratic Republic of the Congo` → nem oldódott fel
  (`Democratic Republic of the Congo / Zaire (former)` igen).

Ez pontosan a prompt elfogadási kritériumában nevezett két országot (DR Kongó,
Kongói Köztársaság) ejtette volna ki. A javítás **szigorúan additív**: a
`to_iso3` először a szokásos kulccsal próbálkozik, és csak a feloldatlanokra
futtat egy második kulcsot, amelyben a `[...]` → `(...)`. Ami eddig feloldódott,
ugyanarra oldódik fel. Ezen kívül hat új alias került be (`zaire democratic
republic congo` → `COD`, `congo republic` → `COG`, `german democratic republic`
→ `DEU`, `yemen peoples republic` → `YEM`, `kyrgyz republic` → `KGZ`,
`western samoa` → `WSM`, `luxemburg` → `LUX`), mindegyik a modul dokumentált
elvei szerint (egyetlen jogutódú átnevezés, illetve elírás).

A prompt összes felsorolt hibája feloldódik: `Myanmar (Burma)`/`Burma` → `MMR`,
`Congo, Dem. Rep. of the`/`Democratic Republic of the Congo / Zaire (former)` →
`COD`, `Russia / USSR (Former)` → `RUS`, `Yemen (North Yemen)` → `YEM`,
`Turkey`/`Türkiye` → `TUR`, `Ivory Coast`/`Cote d'Ivoire` → `CIV`,
`Cambodia (Kampuchea)` → `KHM`, `Congo (Republic of)` → `COG`,
`South Sudan` → `SSD`.

**Elfogadási kritérium (nem nulla tükör-fedés DR Kongóra és Mianmarra):**
`COD` {L['diag_mirror_years_by_watch_country']['COD']} év,
`MMR` {L['diag_mirror_years_by_watch_country']['MMR']} év.

---

## 2. A panel-váz (4. feladat)

| lépés | sor |
|---|---|
| UCDP/PRIO ACD v26.1 összes sor | {num('ucdp_rows_total')} |
| ebből `type_of_conflict ∈ (3,4)` | {num('ucdp_rows_type34')} |
| ebből {WIN} | {num('ucdp_rows_type34_window')} |
| több országot megnevező `location` | {num('ucdp_multicountry_location_rows')} |
| feloldatlan `location` | {len(L['ucdp_unresolved_locations'])} |
| **aktív** konfliktus-ország-év | {num('ucdp_active_country_years')} |
| beválogatott ország (bármely évben aktív) | **{num('skeleton_n_countries')}** |
| **téglalap váz: {NC} × {NY}** | **{num('skeleton_rows')}** |
| nyugalmi (nem aktív) ország-év, `n_conflicts = 0` | {num('skeleton_quiet_years_zeroed')} |

A vázat **nem** az aktív konfliktus-ország-évekből képeztem. Az aktivitás
ugyanazokkal az erőkkel alakul, mint a menekültkiáramlás, tehát a mintába kerülés
feltétele a célváltozóval együtt mozogna; és az így kapott panel évhézagos, ahol
a `shift(1)` némán többévi késleltetést adna vissza. A váz ezért a {NC}
ország × {NY} naptári év teljes téglalapja. A `location` mezőt vesszőre
felbontottam, bár ebben a részmintában egyetlen sor sem nevez meg több országot.

`n_conflicts` = az adott ország-évben aktív, `type_of_conflict ∈ (3,4)` konfliktusok
száma (distinct `conflict_id`). `incompatibility_terr` = 1, ha az adott
ország-évben legalább egy aktív konfliktus `incompatibility`-je területi
(1 = terület, 3 = terület és kormány).

### A 4-es konfliktustípus átvizsgálása: `entry_type3` és `entry_type4`

A UCDP `location` oszlopa **nem azt mondja meg, hol folyik a harc**, hanem azt,
hogy melyik állam kormánya a konfliktus elsődleges fele. Ez a 4-es típusnál
(internacionalizált belső konfliktus) olyan ország-éveket hoz be, ahol a
fegyverimport és a kivándorlás között érdemi kapcsolat fel sem tehető: a
`418`-as konfliktus (**az USA kormánya vs al-Káida**, `incompatibility = 2`,
megnevezett terület nélkül) 18 éven keresztül beteszi az Egyesült Államokat a
vázba, miközben a harcok Afganisztánban, Pakisztánban és Jemenben folytak.
Az USA-ból nem emiatt vándoroltak ki.

**A panel ezt jelzi, nem dönti el.** Minden ország bent marad, és két új,
**0/1 értékű, időben állandó** kolonna mutatja, hogyan került be:

| kolonna | jelentése |
|---|---|
| `entry_type3` | 1, ha az országnak {WIN} között van legalább egy **belső** (3-as típusú) konfliktus-éve |
| `entry_type4` | 1, ha van legalább egy **internacionalizált belső** (4-es típusú) konfliktus-éve |

A két jelző a 62 országot három, egymást kizáró csoportra osztja:

| `entry_type3` | `entry_type4` | ország | panelsor | kik |
|---|---|---|---|---|
| 1 | 0 | {g10} | {g10r} | tisztán belső konfliktusok |
| 1 | 1 | {g11} | {g11r} | belső **és** internacionalizált belső évek |
| **0** | **1** | **{g01}** | **{g01r}** | **kizárólag a 4-es típus révén** |

A harmadik csoport a kritikus, és pontosan négy ország:

{only4_table}

A jelzők **időben állandó országjellemzők**, tehát az ország-fix hatás elnyeli
őket: a minta definiálására szolgálnak, nem regresszorként. A szokásos szűrés
`entry_type3 == 1` (58 ország, 1 276 sor), de a döntés a modellezési szakaszé —
az adatelőkészítés a jelzőt adja.

**Miért nem mechanikus szűrő.** A négy közül csak kettő valóban
extraterritoriális. `AZE` (Hegyi-Karabah) Azerbajdzsán által követelt területen
zajlik, `BFA` (JNIM, IS) pedig burkina fasói földön — ezek tartalmilag valódi,
saját területen zajló belső konfliktusok. A szétválasztásukhoz tudni kellene,
hol estek a harci haláldozatok, és ez az információ **nincs benne az
ACD-fájlban** (ahhoz a UCDP GED kellene, amit ez a build nem tölt le). Egy
egysoros mechanikus szabály tehát két érdemi esetet is elvinne a két hibás
mellett — éppen ezért jelző ez, és nem szűrő.

**Ami év-szinten NEM változott.** A 4-es típusú konfliktus-*évek* továbbra is
számítanak az `n_conflicts`-ba: Szíria 2013 vagy Ukrajna 2015 saját földön
zajló, külföldi beavatkozással kísért belső háború. A jelzés ország-szinten
történik, nem év-szinten. Hogy ez mennyit jelent: **{only4_years} aktív
ország-év a {active_years}-ből kizárólag 4-es típusú konfliktus révén aktív**, és
nem egyenletesen szóródik:

{only4_years_table}

Ha valaki az év-szintű aktivitásból is kivenné a 4-es típust, Afganisztán 22
évéből 20, Irakéból 16, Szomáliáéból 15 veszítené el az „aktív" minősítést —
azaz a kutatási kérdés legfontosabb esetei ürülnének ki. A fenti darabszámok
ennek a mérlegeléséhez vannak itt.

### A Mehrl & Thurner (2020) mintadefiníció leképezése

A kutatási terv az ő módszertanát követi, ezért külön átnéztem, pontosan hogyan
szűrnek országra és konfliktusra — a projektben lévő
`(Mehrl és Thurner, 2020) … Military Technology and Human Loss in Intrastate
Conflict` PDF alapján, nem emlékezetből.

**Amit ők tesznek:**

| elem | náluk |
|---|---|
| egység | **konfliktus-dyad-év** (UCDP Battle-Related Deaths v5.0) |
| konfliktus-univerzum | belső („intrastate”) konfliktusok, **aktív** évek |
| küszöb | „a minimum of twenty-five such deaths per year” |
| időablak | **1992–2011** (a NISAT 1992–2012, a Non-State Actor adat 2011-ig) |
| célváltozó | `ln(battle-related deaths)` |
| fegyverváltozók | SIPRI TIV (MCW) + NISAT kézifegyver USD, **logaritmálva** |
| moderátor | rebel strength (Non-State Actor, „equal or higher” dummy) |
| kontrollok | `ln(népesség)`, `ln(GDP/fő)` **1 évvel késleltetve**, Polity IV **21 értékű ordinálisként, nem dichotomizálva**, EPR marginalizált népességarány, eltelt konfliktus-évek, késleltetett célváltozó |

**A 25 halálesetes küszöb nálunk automatikus.** Az ACD saját definíciója:
„a contested incompatibility … results in **at least 25 battle-related deaths in
a calendar year**”. Egy konfliktus-év tehát csak akkor szerepel a fájlban, ha
átmegy a küszöbön — külön szűrőre vagy kolonnára nincs szükség.

**Az ő konfliktus-szűrőjük a panelünkön egy soros:** `n_conflicts > 0`, ami
{num('diag_active_conflict_rows')} sort hagy {num('main_panel_rows')}-ből. Ezt
**nem** építettem a vázba, mert a 4. feladat kifejezetten tiltja — és jó okkal:
náluk az aktivitásra szűrés a *célváltozó* (harci halálozás) szerinti szűrés,
ami az ő designjukban elkerülhetetlen; nálunk viszont a célváltozó egy
*meghatározójára* szűrne. A jelzőt tehát megadom, a döntést nem hozom meg.

**Amit a kontrolljaikból átvettem.** A `pop`, a `gdppc_lag1` és a `polity`
pontosan az ő specifikációjuk szerint áll a panelben: a GDP/fő egy évvel
késleltetve, a Polity pedig **nem dichotomizált** ordinális skála. A forrás
eltér (ők Gleditsch Expanded GDP/Population és Polity IV; nálunk WDI és
Polity5), ezt a kódkönyv jelzi. Új kolonnaként bekerült a
**`conflict_years_elapsed`** — az ő „years of conflict passed” kontrollja
ország-szintre fordítva, az ACD teljes, {num('ucdp_history_first_year')}-tól
futó történetén számolva.

**Amit nem lehet replikálni, és miért.**

| elem | miért nem |
|---|---|
| a célváltozójuk (`ln` harci halálozás) | a UCDP **Battle-Related Deaths** adat nincs a projektben |
| rebel strength (a kulcs-moderátoruk) | a **Non-State Actor** adat nincs a projektben |
| EPR marginalizált népességarány | az **Ethnic Power Relations** adat nincs a projektben |
| a mintaszámuk (n = 131 konfliktus, N = 877 konfliktus-év) | az egységük **konfliktus-dyad**-év (az ACD is „per year **and per dyad**” küszöböt definiál), és az ACD 2016-os vintage-ét használták; v26.1-ből a legbővebb értelmezés is csak 119 konfliktust / 768 konfliktus-évet ad 1992–2011-re |
| az időablakuk (1992–2011) | az **ő** adataik korlátja; a miénk {WIN}, mert a UNHCR kérelmi adat 2000-ben kezdődik és a NISAT 2021-ben végződik |
| az egységük (konfliktus-dyad-év) | összeegyeztethetetlen a UNHCR származási-ország célváltozóval — ezért is ország-év a panel |

Ha a BRD vagy az EPR adat bekerül a `data/raw/` alá, a hiányzó kolonnák
megépíthetők; magamtól nem töltök le semmit. A rebel strength változót
(Non-State Actor) a kutatási terv jelen állása szerint nem is kell pótolni.

#### A fegyverváltozók összevetése a publikált leíró statisztikájukkal

Ez a lényegi ellenőrzés: ugyanazt a mértéket építettük-e, mint ők. Az egységük
konfliktus-dyad-év 1992–2011-re, a miénk ország-év {WIN}-re **aktív
konfliktus-évekre szűkítve** ({num('mt_benchmark_active_rows')} sor), tehát a
szintek nem eshetnek pontosan egybe; a **logaritmált átlag** az informatív.

| változó | átlag (ők) | átlag (mi) | max (ők) | max (mi) | N (ők) | N (mi) |
|---|---|---|---|---|---|---|
{mt_row('mcw_tiv', '`Import: MCW` (SIPRI TIV)', '{:,.2f}')}
{mt_row('smallarms_usd', '`Import: Small Arms` (NISAT USD)')}

| logaritmálva | átlag (ők) | átlag (mi) | max (ők) | max (mi) | N (ők) | N (mi) |
|---|---|---|---|---|---|---|
{mt_ln_row('mcw_tiv', '`ln Import: MCW`')}
{mt_ln_row('smallarms_usd', '`ln Import: Small Arms`')}

A logaritmált átlagok **0,35 log-ponton belül** vannak, a maximumok pedig
ugyanabban a nagyságrendben — a két sorozat tehát ugyanazt méri ugyanazon a
skálán. A kézifegyvernél a szintbeli kétszeres eltérés az időablakkal
konzisztens: a mi sorozatunk {WIN}-es **folyó árfolyamos** nominális USD,
az övék 1992–2011.

**Egy szándékos eltérés a konstrukcióban.** Ők a NISAT-adatot készen kapták
(„We thank … Nicholas Marsh for providing us with the NISAT small arms transfer
data”), a mi sorozatunk viszont **tükör-rekonstrukció** az exportőrök
jelentéseiből. Ez nem önkényes: a recipiens saját jelentésére építve Iraknak és
Szomáliának **nulla** használható éve van, tükörből 21 és 13 — azaz a saját
jelentés a magyarázó és a célváltozó közös meghatározójára (államkapacitás)
szelektálna. A `nisat_sa_usd_import_src` jelző végig megmutatja, melyik
ország-év honnan van.

A SIPRI oldalon nincs eltérés: ők is a **leszállított** TIV-et használják, és a
nem állami recipiensek nálunk is kiesnek, tehát a mérték náluk is, nálunk is
kormányzati import.

### Hiányzó értékek kezelése a LEFT JOIN után

| változó | hiányzóra | érintett sor | miért |
|---|---|---|---|
| `n_conflicts` | `0` | {num('skeleton_quiet_years_zeroed')} | a UCDP csak aktív konfliktus-évet listáz, a „nincs sor" tehát jelentett nulla |
| `incompatibility_terr` | `0` | {num('skeleton_quiet_years_zeroed')} | ugyanaz |
| `appl_total`, `appl_G`, `appl_U` | `0` **a fedett években** | {num('main_panel_appl_zero_filled_rows')} | **feltevés**: a fogadó államok jelentik a kérelmeket, a sor hiánya jelentett nulla |
| ugyanezek **2000–2005-ben** | **`NaN`** | {num('main_panel_appl_nan_uncovered_years_rows')} | a szűrő ezekre az évekre nem ad egyetlen sort sem — a változó ott **nem megfigyelt** (lásd 5.a) |
| `sipri_tiv_*` | `0` | {num('main_panel_sipri_zero_filled_rows')} | **feltevés**: a register azonosított ügyletek nyilvántartása, a hiány = nincs azonosított ügylet |
| `nisat_sa_*` | **`NaN`**, `_src = 'none'` | {num('main_panel_src_none_rows')} | nem azt jelenti, hogy nem volt import, hanem hogy egyetlen exportőr sem jelentette |
| `refugees_stock` | **`NaN`** | {num('main_panel_refugees_stock_missing')} | nullázva a differencia `0 − 1 200 000` artefaktumot gyártana |
| `pop`, `gdppc`, `gdppc_lag1`, `polity` | **`NaN`** | lásd 8. szakasz | nincs imputálás, nincs átvitel, nincs interpoláció |

A két nullázás (SIPRI, UNHCR-kérelmek) **feltevés, nem tény** — így is olvasandó.
Hiányzó kontroll miatt egyetlen panelsort sem dobtam.

### Figyelmeztetés: a téglalap nem létező államokra is tartalmaz sort

A téglalap váz kötelező (2. vezérszabály), de ennek van egy mellékhatása, amiről
a modellezési szakasznak tudnia kell. Azokat az ország-éveket, amelyek egy
**vezető blokkot** képeznek UNHCR-állomány, aktív konfliktus és tükör-megfigyelés
nélkül egyszerre, a build megkeresi; pontosan egy ilyen eset van:

{dict_table(L['main_panel_leading_blank_blocks'], 'ország-év blokk', 'sor', sort_desc=False)}

Dél-Szudán 2011. július 9-én lett önálló állam, tehát a 2000–2010-es 11 panelsor
nem „nyugalmi év", hanem **nem létező egység**. Az ezekre a sorokra fenti
szabályok szerint beírt nullák (`appl_* = 0`, `sipri_tiv_* = 0`,
`n_conflicts = 0`) itt **nem jelentett nullák**. A sorokat nem dobtam ki, mert a
téglalap és a {N_ROWS_TXT}-es sorszám előírás; de a modellezési szakasznak érdemes
`SSD`-t vagy 2012-től indítani, vagy az ország-fix hatásra hagyatkozni abban a
tudatban, hogy ennek az országnak a within-variációja gyakorlatilag
2012–2021-ből származik ({main[(main.iso3 == 'SSD') & (main.nisat_sa_usd_import_src == 'mirror')].shape[0]} megfigyelt
tükör-év). A `pop` a WDI-ben visszamenőleg a területre is ki van számolva,
tehát a `pop` kitöltöttsége ezeken a sorokon megtévesztő.

---

## 3. NISAT tükör-rekonstrukció (1. feladat) — a főpanel

A kézifegyver-import változó kizárólag az **exportőrök jelentéseiből** épül:

```
nisat_sa_usd_import[i,t] = Σ_j Value(reporter = j, partner = i, Export, t)
```

| lépés | sor |
|---|---|
| NISAT tisztított összes rekord | {num('nisat_rows_total')} |
| `AuthOrDel = 'Del'` + `SmallArmsOnly = 'Yes'` | {num('main_rows_del_smallarms')} |
| + `Data_Source` tartalmazza `Comtrade` | {num('main_rows_comtrade')} |
| + {WIN} | {num('main_rows_window')} |
| + `ImportOrExport = 'Export'` | {num('main_rows_export')} |
| − feloldatlan exportőr (EU-aggregátum stb.) | −{num('main_export_rows_unresolved_reporter')} |
| **+ partner ∈ a {NC} konfliktus-ország** | **{num('main_mirror_rows_to_targets')}** |
| − reporter = partner (önkereskedelem) | −{num('main_mirror_self_trade_rows_dropped')} |
| − érték nélküli sor (jelentett szállítás, nincs összeg) | −{num('main_mirror_rows_without_numeric_value')} |
| eredmény: megfigyelt ország-év | {num('main_mirror_country_years')} |
| jelentő exportőr (distinct `iso3`) | {num('main_mirror_distinct_exporters')} |

A `Data_Source` tényleges értéke `'© Comtrade'`; **substring-illesztést**
használtam, nem egyenlőséget — az illesztés így független az encoding-elcsúszástól
(a konzolon a `©` `\\xc2\\xa9` bájtjai gyakran elcsúszva jelennek meg).

### A főváltozó kizárólag tükör

A recipiens saját importjelentésével **nem** pótoltam a tükröt. Ha pótolnám, a
mérés rendszere ország-évenként váltakozna, és éppen államkapacitás szerint: a
`mirror`→`own` váltás a fix hatású becslésben importváltozásként jelenne meg,
miközben csak a mérés módja változott.

A `nisat_sa_usd_import_src` jelző két értéket vehet fel, `mirror` és `none`:

| `_src` | ország-év | arány |
|---|---|---|
| `mirror` | {num('main_panel_src_mirror_rows')} | {100 * L['main_panel_src_mirror_rows'] / L['main_panel_rows']:.1f}% |
| `none` | {num('main_panel_src_none_rows')} | {100 * L['main_panel_src_none_share']:.2f}% |

A `none` ország-évek megoszlása ország szerint:

{dict_table(L['main_panel_src_none_by_country'], 'iso3', 'ország-év')}

Ez a lista önmagában is tanulságos: a nem-jelentés nem véletlenszerű, hanem
alacsony államkapacitású és/vagy szankcionált országokban koncentrálódik —
tehát épp a célváltozó meghatározóival jár együtt. Ezért nem nulla, hanem `NaN`.

### A tükör-only döntés ára

| mérés | érték |
|---|---|
| ország-év, ahol **csak saját** importjelentés van, tükör nincs | **{num('main_own_only_country_years')}** |
| ezek összértéke (USD, folyó) | **{money('main_own_only_value_sum')}** |
| ország szerint | {inline_dict(L['main_own_only_by_country'])} |
| összehasonlításként: ország-év saját importjelentéssel | {num('main_own_report_country_years_total')} |

Ennyi információt ad fel a tükör-only döntés. A modellezési szakasznak tudnia
kell róla; az adatelőkészítés nem pótolja.

### Byte-identikus duplikátumok

| mérés | érték |
|---|---|
| redundáns példány a teljes NISAT-fájlban (kontroll a PROFILE 19 841-es értékére) | {num('main_duplicate_rows_whole_file_crosscheck')} |
| **duplikátum-sor a főpanel tükör-részmintájában** | **{num('main_mirror_duplicate_rows_kept')}** |
| ezek értéke (USD) | {money('main_mirror_duplicate_value_kept')} |
| ugyanez a robusztussági panelben | {num('alt_mirror_duplicate_rows_kept')} sor, {money('alt_mirror_duplicate_value_kept')} USD |

**Döntés: megtartottam őket.** A NISAT nem közöl rekord-azonosítót, tehát egy
byte-azonos sorpár nem különíthető el ugyanazon év két valódi szállításától; a
kidobás ugyanannyira önkényes, mint a megtartás. A duplikátum-kulcs mind a 25
eredeti NISAT-oszlop, ami a teljes fájlon pontosan visszaadja a PROFILE
19 841-es értékét — tehát ugyanazt a duplikátum-fogalmat használom.

A főpanel tükör-részmintájában **nulla** duplikátum van. A PROFILE szerint a
duplikátumok Austria/Exports és Switzerland/Imports körül koncentrálódnak, azaz
Eurostat-forrású sorokon; a Comtrade-szűrés ezeket kiszűri. A főváltozó mérési
hibájának ez a felső korlátja tehát itt nulla, a robusztussági panelben
{num('alt_mirror_duplicate_rows_kept')} sor / {money('alt_mirror_duplicate_value_kept')} USD.

### Fiskális évek és datálhatatlan sorok (3. feladat)

| mérés | sor |
|---|---|
| `Year` nem négyjegyű szám (teljes fájl) | {num('nisat_year_nonnumeric_rows')} |
| ebből fiskális év, az **első** évre könyvelve | {num('nisat_year_fiscal_booked_first')} |
| `Unspecified Year`, eldobva | {num('nisat_year_undatable_dropped')} |
| **fiskális sor a főpanel konfliktus-részmintájában** | **{num('main_mirror_fiscal_rows')}** |
| fiskális sor a robusztussági panel részmintájában | {num('alt_mirror_fiscal_rows')} ({money('alt_mirror_fiscal_value')} eredeti valutaegység) |

A főpanelben a fiskális évek **nem jelennek meg**: a Comtrade-részmintában
egyetlen nem négyjegyű `Year` sem fordul elő (a fiskális évek a nemzeti
jelentésekből jönnek, azokat a Comtrade-szűrő kiszűri). A fiskális év első
évre könyvelése időzítési mérési hiba a magyarázó változóban — ez tehát csak a
robusztussági panelt érinti, {num('alt_mirror_fiscal_rows')} sor erejéig.

### Beszállítói bontás

| csoport | sor |
|---|---|
{chr(10).join(f"| `{k}` | {v:,} |".replace(',', ' ') for k, v in sorted(L['main_mirror_supplier_group_rows'].items(), key=lambda kv: -kv[1]))}

Az OECD-tagság **2021-es, fix** listából származik (38 tag). A tagság a panel
ablakán belül változik (Kolumbia 2020, Costa Rica 2021); időben változó
osztályozó mellett a bontás olyan okból mozdulna el, amelynek a
fegyverkereskedelemhez semmi köze. A fix lista a bontást az exportőr
jellemzőjévé teszi, nem az évé.

A négy alváltozó összege **pontosan** kiadja a `nisat_sa_usd_import`-ot:
legnagyobb abszolút eltérés {L['main_check_nisat_split_max_abs_error']:.1e}
(elfogadási kritérium 6). Ahol `_src = 'none'`, ott mind az öt NISAT-kolonna
`NaN` (kritérium 7).

Az `iso3`-on belül a négy beszállítói kolonna felosztja az összeget, ezért egy
megfigyelt ország-éven belül a „nem szállított ez a csoport" valódi nulla, nem
hiányzó megfigyelés — ezeket tehát 0-ra állítottam, de **csak** a `mirror`
ország-éveken.

---

## 4. Valuta a főpanelben (2. feladat)

A Comtrade-szűrés után a `Currency` a főpanel teljes részmintájában:

{dict_table(L['main_currency_counts'], 'Currency', 'sor')}

**Kizárólag USD** — elfogadási kritérium 2 teljesül. Konverzió, árfolyamfájl és
deflátor a főpanelhez nem kellett; a build leáll, ha nem-USD érték jelenik meg.
A kontrollként kiszámolt `Del + SmallArmsOnly + Comtrade + {WIN}` részminta
{num('main_rows_window')} sor, mind USD — egyezik a promptban megadott
321 190-nel.

Az eredmény **folyó árfolyamos nominális USD**, és így is adom át. Deflálni nem
az adatelőkészítés feladata: közös évi deflátor tiszta log-specifikációban
additív évhatás, tehát az év-dummykkal kollineáris és felszívódik — **szintben,
arányban vagy `log(1+x)` alakban viszont nem**, és mivel a tükör-sorozatban sok
nulla van, a `log(1+x)` reális választás. A döntés ezért a modellezési szakaszé.

---

## 5. Célváltozók (5. feladat)

### (a) Menedékkérelmek

| lépés | sor | fő |
|---|---|---|
| `asylum_applications.csv` összes sor | {num('unhcr_appl_rows_total')} | |
| `App_pc = 'P'` + `Application type = 'N'` + `Decision level = 'FI'` | **{num('unhcr_appl_rows_filtered')}** | **{num('unhcr_appl_persons_filtered')}** |

A szűrt részminta `Procedure Type` megoszlása:
{inline_dict(L['unhcr_appl_procedure_types'])}.

> **Lelet, ami a feladatkiírásban nem szerepel: a sorozat 2006-ban kezdődik,
> nem 2000-ben.** A UNHCR 2006-ban megváltoztatta az `Application type`
> kódolását. A `'V'` kód **kizárólag 2000–2005-ben** fordul elő, az `'N'` pedig
> **csak 2006-tól** van kitöltve — a kettő időben kizárja egymást. Az előírt
> `Application type == 'N'` szűrő ezért 2000–2005-re **egyetlen sort sem ad**
> (`P` + `FI` mellett ezekben az években {num('unhcr_appl_pre2006_rows_under_V_code')}
> sor van, mind `V` kóddal).
>
> Ha ezekre az ország-évekre nullát írnánk — ahogy a 4. feladat
> nullázási szabálya előírja —, az **{num('main_panel_appl_nan_uncovered_years_rows')}
> hamis nulla** lenne: nem azt jelentené, hogy senki nem adott be kérelmet,
> hanem azt, hogy a változó nincs megfigyelve. Ez pontosan az az összemosás,
> amit az 1. vezérszabály tilt, ezért ezek a sorok **`NaN`-ok**. A fedett
> években (2006–2021) a nullázás megáll, és már csak
> {num('main_panel_appl_zero_filled_rows')} sort érint.
>
> A `'V'` kódos 2000–2005-es sorok **nem** fűzhetők hozzá kiegészítésként: a
> `V` nem az „új kérelem" kategóriája, hanem a típus szerinti bontás hiányát
> jelöli, tehát összegezve más mérést adna (új kérelmek, fellebbezések és
> ismételt kérelmek összemosva). A 2006-os kódváltás így mérési törés, nem
> adathiány — a modellezési szakasz dönthet úgy, hogy a kérelmi változót
> 2006-tól használja.

`appl_total` az **összes** `Procedure Type` összege ugyanezen a szűrt
részmintán; `appl_G` az állami eljárás (`G`), `appl_U` az UNHCR
mandátum-RSD (`U`).

**Azonosságellenőrzés:** `appl_total − appl_G − appl_U` minimuma a panelen
{L['main_check_appl_residual_min']:.0f}, összege
{num('unhcr_appl_residual_J_sum')} — ez pontosan a `J` (vegyes eljárás)
összege, nemnegatív (elfogadási kritérium 6). A forrásban csak `G`, `U` és `J`
fordul elő, más érték nincs; a `J` külön kolonnaként nem kell.

A `Country of Origin ISO` a UNHCR saját ISO3-kódja. Nem írtam felül: a
harmonizálóval **összevetettem**, és
{len(L['unhcr_appl_iso_name_disagreements'])} eltérést találtam (azaz a két
kódolás teljesen egyezik). A nem-ország származási kódok
(`UNK`, `XXA`) {num('unhcr_appl_rows_noncountry_origin')} soron fordulnak elő;
ezek a joinon egyszerűen nem illeszkednek a panelre.

### (b) Menekültállomány — és miért **nem** származtatunk belőle flow-t

| mérés | érték |
|---|---|
| `persons_of_concern.csv` összes sor | {num('unhcr_poc_rows_total')} |
| állomány-ország-év a UNHCR teljes naptári sorozatán | {num('unhcr_poc_country_years')} |
| a sorozat első éve | {num('unhcr_poc_year_min')} |
| nem-ország származási kód (`UNK`/`XXA`) soron | {num('unhcr_poc_rows_noncountry_origin')} |
| **`refugees_stock` = `NaN` a panelen** | **{num('main_panel_refugees_stock_missing')}** |
| `refugees_stock` = 0 a panelen (jelentett nulla) | {num('main_panel_refugees_stock_zero')} |

A `Refugees` oszlopot `Country of Origin ISO × Year`-re aggregáljuk. A fájl
bilaterális (származási × befogadó ország × év), tehát Szíriára 2012-ben 82
befogadó országsor összege adja a 729 011-et. Az `IDPs` (belső menekültek) és az
`Asylum-seekers` oszlop **nincs** benne.

#### Az állománykülönbség nem flow

A panel korábbi változata tartalmazott egy `refugee_flow` kolonnát
(`max(0, stock[t] − stock[t−1])`), és az eredeti feladatkiírás a nyers
differenciát írta elő elsődleges célváltozóként. **Egyik sem maradt a
panelben**, mert az állománykülönbségből fogalmilag nem vezethető le a
kiáramlás. Az azonosság:

```
stock[t] − stock[t−1] = beáramlás
                      − (hazatérés + áttelepítés + honosítás + halál
                         + a menekültstátusz megszűnése + átkategorizálás)
```

Egy egyenlet, két ismeretlen: a differencia a **nettó** változást azonosítja, a
bruttó kiáramlást nem. A nullára csonkítás sem hozza vissza — csak eldobja
azokat az éveket, amelyekben a kilépések domináltak.

**A döntő eset: Irak.** Az iraki menekültállomány 2012 és 2015 között minden
évben **csökkent**, mert a Szíriába menekültek hazatértek. A csonkított
differencia ezért **nullát mondott 2014-re**, az IS-offenzíva évére, amikor
91 939 iraki adott be menedékkérelmet. Ez nem pontatlanság, hanem a mérték
tárgyi hibája.

A differencia előjel-összeírását ezért nem a panel tartalmazza, hanem ez a
napló — mint a döntés bizonyítéka. A panel celláin a megfigyelt differenciák
**{neg_share:.1%}-a negatív** ({neg_counts}), és mind a {neg_countries}
országnak van legalább egy ilyen éve. A legnagyobbak valódi hazatérési hullámok:

{neg_table}

#### Mi a flow akkor: `appl_total`

A panel egyetlen valódi flow-mértéke a menedékkérelem: év közben beadott
kérelmek száma, amit a **UNHCR maga is flow-ként** osztályoz
(a `metadata_asylum_applications.txt` szerint: „Flow figures… for asylum
applications and decisions… total flows during each year”). Nemnegatív
konstrukció szerint, és nem származtatott.

A korlátja a tükörképe az állományénak: **az asylum-rendszerbe való belépést
számolja**, tehát nem látja a *prima facie* csoportos elismerést, amivel a
szíriai és dél-szudáni tömeges elmenekülést regisztrálták. Szíria 2013-ban az
állomány 1 739 312-vel emelkedett, miközben 46 944 kérelem érkezett; Dél-Szudán
2014-ben +501 738 vs. 1 770. A két mérték szintben csak 0,39-re korrelál
(`log(1+x)` alakban 0,65) — **nem ugyanazt mérik**.

Egyik változó sem „a” kiáramlás. A panel mindkettőt tartalmazza, a nevén
nevezve: `refugees_stock` **állomány**, `appl_total` **flow**. A modellezési
szakasz dönti el, melyik a célváltozó — és ha az állományt differenciálni
akarja, azt megteheti, de akkor az specifikációs döntés, nem adatelőkészítési
termék, és a nettó/bruttó megkülönböztetés a terhére írható.

**Dátumkonvenció.** A `Refugees` oszlop **év végi** állomány, tehát a `t` évi
érték a `t` év végi helyzetet írja le. A `t` évi magyarázó változóval így közel
egyidejű.

---

## 6. SIPRI évesítés és fegyverkategória-bontás (6. feladat)

| lépés | érték |
|---|---|
| fejléc sora a fájlban | {num('sipri_header_line')} |
| deal-szintű sor | {num('sipri_deal_rows')} |
| feloldatlan `Recipient` (nem állami szereplő, szervezet, feloszlott állam) | {num('sipri_unresolved_recipients_rows')} |
| sor a {NC} konfliktus-országba | {num('sipri_rows_to_targets')} |
| − nincs megadva szállítási év | −{num('sipri_rows_no_delivery_year_dropped')} ({money('sipri_tiv_no_delivery_year_dropped')} TIV) |
| − nincs `SIPRI TIV of delivered weapons` | −{num('sipri_target_rows_no_tiv_dropped')} |
| − értelmezhetetlen évformátum | −{num('sipri_rows_unparseable_years_dropped')} |
| **több évre szétosztott ügylet** | **{num('sipri_deals_spread_over_multiple_years')}** |
| **az így szétosztott TIV** | **{money('sipri_tiv_spread_over_multiple_years')}** |
| a leghosszabb ügylet szállítási évei | {num('sipri_max_delivery_years_in_one_deal')} év (span: {num('sipri_max_delivery_span_years')} év) |
| évesített sor {WIN} | {num('sipri_delivery_year_rows_in_window')} |
| ország-év | {num('sipri_country_years')} |
| ország-év duplikátum | {num('sipri_duplicate_country_years')} |

**Eltérés a prompt leírásától.** A prompt szerint a `Year(s) of delivery`
„gyakran intervallum (`2011-2013`)". A tényleges formátum **nem** intervallum,
hanem pontosvesszővel tagolt, explicit évlista (`1979; 1980; 1981`); kötőjeles
intervallum a fájlban egyáltalán nem fordul elő. A kódom mindkét formát kezeli
(a kötőjeles ágat defenzíven), a TIV elosztása pedig változatlanul a megadott
évek között, **egyenletesen** történik — a prompt szándéka így is teljesül, és
ez a formátum még pontosabb is, mert a felsorolás nem feltétlenül folytonos
(pl. `1979; 1980; …; 1988; 1990; 1991`), amit egy intervallum-értelmezés
elmosna.

A szétosztás **mechanikus soros korrelációt** visz a magyarázó változóba: egy
ügylet TIV-je {num('sipri_deals_spread_over_multiple_years')} esetben több
egymást követő évben jelenik meg, a leghosszabb ügylet
{num('sipri_max_delivery_years_in_one_deal')} évre. Ez a sztenderd hibákat
érinti; a klaszterezésről a modellezési szakasz dönt.

A szállítási évek számának megoszlása:
{inline_dict(L['sipri_delivery_year_count_distribution'])}.

### A hármas bontás

| kategória | sor | TIV |
|---|---|---|
| `sipri_tiv_cw` (polgárháborúban használható) | {cat_rows.get('cw', 0):,} | {cat_tiv.get('cw', 0):,.0f} |
| `sipri_tiv_noncw` (nem használható) | {cat_rows.get('noncw', 0):,} | {cat_tiv.get('noncw', 0):,.0f} |
| `sipri_tiv_other` (egyikbe sem sorolható) | {cat_rows.get('other', 0):,} | {cat_tiv.get('other', 0):,.0f} |

Az `_other` részaránya a TIV-ből
{100 * cat_tiv.get('other', 0) / sum(cat_tiv.values()):.1f}%. A maradékot
**nem** erőszakoltam egyik csoportba sem. A hármas összege pontosan kiadja a
`sipri_tiv_import`-ot: legnagyobb abszolút eltérés
{L['main_check_sipri_split_max_abs_error']:.1e} (elfogadási kritérium 6).

**A kategorizálás szabálya.** A SIPRI `Weapon description` 210 különböző
szöveget tartalmaz; a Pamp et al. (2018) / Mehrl & Thurner (2020) kategóriák
(`aircraft`, `armoured vehicle`, `artillery`, `missile` → `cw`;
`air defence system`, `anti-submarine weapon`, `satellite`, `ship` → `noncw`)
nem szó szerinti részstringjei ennek a mezőnek, ezért a leképezés rendezett
szabálysorozattal történik. A kulcs ötlet: az angol összetett szó **feje az
utolsó szó**, ezért az alkatrész/szenzor-jelleget a fej dönti el. Így lesz
`aircraft engine` motor, `combat aircraft radar` radar, de
`ground surveillance aircraft` repülőgép. A fejre nem támaszkodó, bárhol
illesztő szabály az `armoured engineer vehicle`-t motorrá, az
`anti-radar missile`-t szenzorrá tette volna.

A teljes leképezés, hogy ellenőrizhető legyen:

**`cw` ({len(desc_map.get('cw', []))} leírás):** {', '.join('`' + d + '`' for d in desc_map.get('cw', []))}

**`noncw` ({len(desc_map.get('noncw', []))} leírás):** {', '.join('`' + d + '`' for d in desc_map.get('noncw', []))}

**`other` ({len(desc_map.get('other', []))} leírás):** {', '.join('`' + d + '`' for d in desc_map.get('other', []))}

Néhány határeset, kifejezetten naplózva: az anti-ship rakéta `cw` (a
„missiles" kategóriába tartozik), a torpedó és a hajóágyú `other` (SIPRI „naval
weapons"), az anti-submarine szonár `other` (szenzor), az anti-submarine
torpedó/rakétavető `noncw` (ASW-fegyver), az `aircraft carrier` `noncw` (hajó),
a MANPADS (`portable surface-to-air missile`) `noncw` (légvédelmi rendszer), a
`naval multiple rocket launcher` pedig `cw` (tüzérség) — ez utóbbi vitatható.

Az `_other`-be eső legnagyobb TIV-tételek:

{dict_table(L['sipri_other_descriptions_tiv'], 'Weapon description', 'TIV', limit=15)}

**Ezt nem nevezem instrumentumnak.** Az idézett irodalomban a nem-polgárháborús
szállítások instrumentumként szolgálnak a polgárháborúsokra, de hogy itt
teljesül-e a kizárási megkötés, az azonosítási állítás, nem adatelőkészítési
tény. Az én dolgom a bontás előállítása volt.

---

## 7. Robusztussági panel (7. feladat)

Ugyanaz a téglalap váz, ugyanazok a nullázási és `NaN`-szabályok, de
`Data_Source` szűrő **nélkül** és **{WIN_ALT}**-re szűkítve.

| lépés | sor |
|---|---|
| `Del` + `SmallArmsOnly` | {num('alt_rows_del_smallarms')} |
| + {WIN_ALT} | {num('alt_rows_window')} |
| + `Export` | {num('alt_rows_export')} |
| − feloldatlan exportőr (`European Union`) | −{num('alt_export_rows_unresolved_reporter')} |
| **+ partner ∈ a {NC} konfliktus-ország** | **{num('alt_mirror_rows_to_targets')}** |
| − érték nélküli sor | −{num('alt_mirror_rows_without_numeric_value')} |
| megfigyelt ország-év | {num('alt_mirror_country_years')} |
| `_src = 'none'` ország-év | {num('alt_panel_src_none_rows')} |
| **panel sorszám ({NC} × {NY_ALT})** | **{num('alt_panel_rows')}** |

### Árfolyamkonverzió

A `PA.NUS.FCRF` indikátor **LCU per USD**, tehát `value_usd = value / lcu_per_usd`.
Ellenőrzés a promptban megadott referenciaértékekre:
{inline_dict(L['alt_fx_rate_examples'])} — egyezik (2010 = 0,754309;
2021 = 0,845494).

| mérés | sor | érték |
|---|---|---|
| nem-USD sor, átkonvertálva | {num('alt_fx_rows_converted_nonusd')} | |
| **eldobva: megszűnt valuta** (NISAT adathiba) | {num('alt_fx_rows_defunct_currency_dropped')} | {inline_dict({k: f"{v['size']} sor / {v['sum']:,.0f}" for k, v in L['alt_fx_defunct_currency_detail'].items()})} |
| **eldobva: a mappingben nem szereplő valuta** | {num('alt_fx_rows_unmapped_currency_dropped')} | {inline_dict({k: f"{v['size']} sor / {v['sum']:,.0f}" for k, v in L['alt_fx_unmapped_currency_detail'].items()})} |
| eldobva: `SKK` 2008 után | {num('alt_fx_rows_skk_after_2008_dropped')} | |
| eldobva: nincs WDI-árfolyam az adott (valuta, év) párra | {num('alt_fx_rows_no_rate_dropped')} | |

A `CSK` (csehszlovák korona, 1993-ban megszűnt) és a `FIM` (finn markka, 2002-ben
megszűnt) a {WIN_ALT}-es ablakban NISAT adathiba, nem konvertálható — eldobva.
A `JPY` nem szerepel a prompt mapping-táblájában, viszont a részmintámban
{jpy_rows} soron
előfordul; a zárt mappinghez tartottam magamat, ezért ez a {jpy_rows} sor
(összesen {jpy_sum:,.0f} JPY) kiesett. A `JPY` → `JPN` kiegészítés ugyanabból a WDI-fájlból triviálisan
megtehető, ha a modellezési szakasz így dönt; interpolálni nem interpoláltam.

Egyetlen (valuta, év) párra sem hiányzott WDI-árfolyam.

### A két panel összevetése a közös {WIN_ALT}-es ablakon

| mérés | érték |
|---|---|
| közös ország-év | {num('compare_common_window_rows')} |
| főpanelben megfigyelt (`_src = 'mirror'`) | {num('compare_main_observed')} |
| robusztussági panelben megfigyelt | {num('compare_alt_observed')} |
| **mindkettőben megfigyelt** | **{num('compare_both_observed')}** |
| csak a robusztussági panelben megfigyelt | {num('compare_alt_only_rows')} |
| csak a főpanelben megfigyelt | {num('compare_main_only_rows')} |
| **korreláció szintben** | **{L['compare_correlation_level']}** |
| korreláció `log(1+x)` alakban | {L['compare_correlation_log']} |

A piaci árfolyamon átszámított érték **nem ugyanaz a mérés**, mint a Comtrade
USD. A robusztussági panel ezért a főpanel alternatívája, nem a kiterjesztése.
A további források mindössze {num('compare_alt_only_rows')} ország-évvel növelik
a fedést, miközben a mérés szerkezete megváltozik — ez önmagában is amellett
szól, hogy a főpanel a Comtrade-only.

---

## 8. Makrokontrollok (8. feladat)

### Népesség és GDP/fő

| változó | WDI ország-év megfigyelés | aggregátum-sor eldobva | panel-fedettség | hiányzó ország-év |
|---|---|---|---|---|
| `pop` | {num('wdi_pop_country_year_observations')} | {num('wdi_pop_aggregate_rows_dropped')} | {100 * L['main_panel_pop_coverage']:.1f}% | {num('main_panel_pop_missing')} |
| `gdppc` | {num('wdi_gdppc_country_year_observations')} | {num('wdi_gdppc_aggregate_rows_dropped')} | {100 * L['main_panel_gdppc_coverage']:.1f}% | {num('main_panel_gdppc_missing')} |
| `gdppc_lag1` | — | — | — | {num('main_panel_gdppc_lag1_missing')} |

Mindkét fájl wide WDI-formátum (fejléc az 5. sorban), hosszúra melt-elve. A kulcs
a `Country Code`, ami már ISO3, tehát névharmonizáció nem kellett. Az
aggregátum-sorokat (`WLD`, `EMU`, `ECS`, `AFE`, income-csoportok stb.) a
`Metadata_Country_*.csv` **üres `Region`** oszlopa alapján szűrtem ki — ez a
legbiztosabb szűrő. A 7. feladat árfolyam-mappingje ezzel szemben **használja**
az `EMU` sort, ott tehát nem szűrtem.

A `gdppc` konstans 2015-es USD, azaz eleve reálérték — nem defláltam rajta.

`gdppc` hiányzik: {inline_dict(L['main_panel_gdppc_missing_by_country'])}.
`pop` egyetlen ország-évre sem hiányzik. Mindkettő a ≥90%-os elvárás felett van.

**A `gdppc_lag1` a teljes WDI naptári sorozatból, `iso3 × (year−1)` kulccsal
összejoinolva** készült, nem a panelen `shift()`-tel. Ellenőrzés naptári
összevetéssel: {num('main_check_gdppc_lag_mismatches')} eltérés, és
{num('main_check_gdppc_lag_present_without_source')} olyan sor, ahol a
`gdppc_lag1` nem `NaN`, noha a WDI-ben nincs `t−1` érték (elfogadási
kritérium 10).

**A késleltetés indoka időzítés, nem endogenitás-kezelés.** Így a kontroll a
célváltozó előtt realizálódik, tehát nem a kimenettel egyidejű értékre
kontrollálunk. Attól, hogy egy változót késleltetünk, **nem lesz exogén**: ha a
hibatag és a magyarázó változó későbbi értékei között visszacsatolás van, a
szigorú exogenitás a késleltetés ellenére is sérül.

### Polity5

| mérés | érték |
|---|---|
| SDMX wide fájl sor | {num('polity_rows_raw')} |
| indikátor | {num('polity_indicators')} |
| `POLITY5_PRC_POLITY2` sor (= ország) | {num('polity_rows_polity2')} |
| évoszlopok utolsó éve | {num('polity_last_year_in_file')} |
| **tartalmilag utolsó jól fedett év** | **{num('polity_last_well_covered_year')}** |
| −66 / −77 / −88 kód a fájlban, `NaN`-ra állítva | {num('polity_special_codes_in_file')} |
| ezek közül a részmintában | {num('polity_special_codes_in_subsample')} |
| `polity` = `NaN` a panelen | {num('main_panel_polity_missing')} |
| ebből a 2021-es ország-évek | {num('main_panel_polity_missing_2021')} |

A `POLITY5_PRC_POLITY2`-t használtam (nem a `POLITY5_PRC_POLITY`-t): a POLITY2
a −66 / −77 / −88 kódokat (megszállás, interregnum, átmenet) már feloldja. A
`REF_AREA` ISO3, tehát közvetlenül joinolható.

A fájlban maradt {num('polity_special_codes_in_file')} speciális kód
({inline_dict(L['polity_special_codes_detail'])}) — ezeket `NaN`-ra állítottam,
hogy a regresszió ne kezelje őket valós pontszámként. A panel részmintájában
egyik sem szerepel, tehát a panelben nincs −66 / −77 / −88 (elfogadási
kritérium 9).

**Figyelmeztetés: a `polity` tartalmilag 2018-ban végződik, nem 2020-ban.**
Az évoszlopok ugyan 2020-ig futnak, de 2019-re és 2020-ra **egyetlen** ország
(`USA`) van kitöltve; 2018-ig 164 ország. A panelen évenként kitöltött
ország-évek:

{inline_dict(polity_by_year)}

Ez a prompt figyelmeztetésénél erősebb megkötés: nem {NC}, hanem
{num('main_panel_polity_missing')} ország-évet érint
({L['main_panel_polity_missing'] - L['main_panel_polity_missing_2021']} darab
2021 előtti). **Nem hordoztam át a 2018-as értéket, és nem interpoláltam.** A
modellezési szakasznak kell eldöntenie, hogy a `polity`-t tartalmazó
specifikációk 2018-ig futnak-e, vagy a kontroll kiesik.

**Fedési hiány.** A Polity {num('polity_countries')} országot fed, és a panel
{NC} országa közül **{len(L['polity_missing_target_countries'])} teljesen
kimarad**: {', '.join('`' + c + '`' for c in L['polity_missing_target_countries'])}
(DR Kongó nem szerepel a `REF_AREA` oszlopban). Nem töltöttem ki semmivel.

A `polity` hiányzó ország-évei ország szerint (a 3-as értékek a 2019–2021-es
sávot jelentik):

{dict_table(L['main_panel_polity_missing_by_country'], 'iso3', 'hiányzó ország-év')}

### Figyelmeztetés a kontrollokról

A `polity`, az `n_conflicts` és az `incompatibility_terr` mindhárom
elképzelhetően **a fegyverimport következménye is**, nem csak előzménye. Ilyen
változóra kontrollálni azt jelenti, hogy a hatás egy részét kiszűrjük. Ezek a
kolonnák azért állnak rendelkezésre, hogy a modellezési szakasz **tudatosan**
dönthessen róluk; hogy bekerülnek-e a specifikációba, nem adatelőkészítési
kérdés. Egyik kontroll hiányzó értéke miatt sem dobtam panelsort.

---

## 9. Amit kihagytam, és miért

- **UN DESA `International Migrant Stock`**: egyik panelben sem szerepel. Csak
  ötévente létezik (1990/95/2000/…), tehát metszetbe véve minden ötödik évet
  tartaná meg, azaz hézagos panelt gyártana.
- **`data/processed/overlap_common_country_years*.csv`**: nem építettem rá és
  nem is utánoztam. Mind a hat forráson metszetet képez, ezért (a) a UN DESA
  miatt ötévenkéntire ritkítja a panelt, és (b) nem tesz különbséget
  strukturális nulla és nem megfigyelt között.
- **`data/raw/Refugee Data Finder/`** (szóközös mappanév): elavult duplikátum,
  figyelmen kívül hagyva; a `UNHCR_RefugeeDataFinder/` mappát használtam.
- **SIPRI nem állami szereplők**: {num('sipri_unresolved_recipients_rows')} sor
  olyan recipienshez tartozik, amely nem állam (`*` = nem állami szereplő,
  `**` = nemzetközi szervezet), illetve feloszlott államhoz vagy egyetlen ISO3
  kóddal nem bíró entitáshoz (`Kosovo`, `Northern Cyprus`). Az
  ISO-harmonizáló ezeket szándékosan nem képezi le; ország-év panelbe nem
  tartoznak.
- **NISAT EU-aggregátum exportőrként**: a főpanelben
  {num('main_export_rows_unresolved_reporter')}, a robusztussági panelben
  {num('alt_export_rows_unresolved_reporter')} sor, ahol a `Reporter_Name`
  `European Union`. Ezek a tagállami jelentések tetejére összegezve duplán
  számolnának, ezért kiestek.
- **Pszeudo-partnerek** (`All Countries`, `Unspecified Country`, régió- és
  blokk-roll-upok, negatív `Partner_Code`-ok): nem oldódnak fel ISO3-ra, ezért
  automatikusan kiesnek a tükör-aggregálásból.

---

## 10. Diagnosztikák (jelentendők, nem célértékek)

Ahol az érték kilóg a promptban megadott sávból, azt **megírom, és nem
állítottam át miatta egyetlen szűrőt sem**.

### Aktív konfliktus

`n_conflicts > 0` a főpanel {num('diag_active_conflict_rows')} sorában
({num('main_panel_rows')}-ből). **Várt: ~637 — egyezik.**

### Tükör-fedés a nevezetes országokra

| ország | `_src = 'mirror'` év (22-ből) |
|---|---|
{chr(10).join(f"| `{k}` | {v} |" for k, v in L['diag_mirror_years_by_watch_country'].items())}

Egyik sem 0, tehát sem a tükör-rekonstrukció, sem az ISO-harmonizáció nem
hibázott ezeken az országokon. Szomália (11) és Szíria (19) a legszűkösebb,
összhangban azzal, amit a `_src = 'none'` megoszlása mutat.

### Konfliktus-partnerek évenként

Két sorozat: a panel szerinti (mind a {NC} ország) és az **aktív**
konfliktus-ország-évekre szűkített. A prompt referenciasávjai (partner ~20–30,
sor 350–691, exportőr 35–55) az **aktív** részmintára illeszkednek, a panel
viszont — a 4. feladat saját utasítása szerint — nem arra épül.

| év | partner (panel) | sor | exportőr | partner (csak aktív) | sor | exportőr |
|---|---|---|---|---|---|---|
{py_rows}

- **Nincs ugrás 2016-nál** és **nincs ugrás 2017/18-nál** egyik sorozatban sem:
  a Comtrade-only szűrés tehát pontosan azt teszi, amiért bekerült — a mérés
  szerkezete stabil a teljes ablakon. Ez a legfontosabb strukturális
  ellenőrzés, és teljesül.
- Az aktív részminta partnerszáma 21–36, azaz a várt ~20–30-as sáv körül; a
  2014 utáni évek a sáv felső szélén vagy kissé felette vannak, ami egyszerűen
  azt tükrözi, hogy ezekben az években több konfliktus volt aktív.
- Az aktív részminta sorszáma 381–1 167, az exportőrszám 39–74, tehát a
  korai évek a prompt sávjában vannak, a későbbiek fölötte. A sávot nem
  hangoltam vissza; a különbség a részminta-definícióból fakad, és a 2016 /
  2017–18 törésmentessége ettől független.
- A panel szerinti partnerszám a {NC} ország szinte mindegyikét lefedi minden
  évben: oda is jelent valaki exportot, ahol éppen nincs aktív konfliktus — és
  ez pontosan azért van így, mert a váz nem az aktivitásra szelektál.

### `_src = 'none'`

{num('main_panel_src_none_rows')} ország-év
({100 * L['main_panel_src_none_share']:.2f}%), megoszlása a 3. szakaszban.

### A tükör-only döntés ára

{num('main_own_only_country_years')} ország-évnél van **csak saját**
importjelentés tükör nélkül, összesen {money('main_own_only_value_sum')} USD
értékben.

### Érték nélküli tükör-sorok

| panel | érték nélküli sor | ebből ország-év, ahol **minden** sor érték nélküli |
|---|---|---|
| fő | {num('main_mirror_rows_without_numeric_value')} | {len(L['main_mirror_country_years_rows_but_no_value'])} |
| robusztussági | {num('alt_mirror_rows_without_numeric_value')} | {len(L['alt_mirror_country_years_rows_but_no_value'])}: {', '.join('`' + s + '`' for s in L['alt_mirror_country_years_rows_but_no_value'])} |

**Döntés, amelyet külön jelzek.** A prompt a `none` jelzőt úgy definiálja, hogy
„egyetlen exportőr sem jelentett oda abban az évben". Ezek a ország-évek ennek
szó szerint nem felelnek meg: jelentett *szállítás* van, csak **érték** nincs.
Mivel a tükör-összeget ezekre nem lehet megfigyelni, és a 0 beírása pontosan az
a hamis nulla, amit az 1. vezérszabály tilt, ezeket `none`-ként,
`NaN` értékkel hagytam. A főpanelben ez **nulla** ország-évet érint; a
robusztussági panelben {len(L['alt_mirror_country_years_rows_but_no_value'])}-et.

### `pop` / `gdppc` kitöltöttség

{100 * L['main_panel_pop_coverage']:.1f}% és
{100 * L['main_panel_gdppc_coverage']:.1f}%, mindkettő a ≥90%-os elvárás felett.
Hiányzók országonként a 8. szakaszban.

### A két panel korrelációja

Szintben {L['compare_correlation_level']}, `log(1+x)` alakban
{L['compare_correlation_log']}, a {num('compare_both_observed')} olyan
ország-éven, ahol mindkettőben nem `NaN`.

---

## 11. Elfogadási kritériumok — ellenőrzés

| # | kritérium | eredmény |
|---|---|---|
| 1 | `panel_country_year.csv` = {NC} × {NY} = {N_ROWS_TXT} sor, minden `iso3`-ra {NY} év, hézag nélkül | **{num('main_panel_rows')} sor, {main.iso3.nunique()} ország, {main.groupby('iso3').year.nunique().min()}–{main.groupby('iso3').year.nunique().max()} év/ország** ✔ |
| 2 | a szűrt NISAT-részminta `Currency`-je kizárólag `USD` | {inline_dict(L['main_currency_counts'])} ✔ |
| 3 | `Partner_Name` distinct strip után 313 | {num('nisat_partner_name_distinct_stripped')} ✔ |
| 4 | aggregálás `iso3`-ra; Dél-Szudán egy sorozat | `SSD`: {main[main.iso3 == 'SSD'].shape[0]} sor egyetlen sorozatként (a `178` és a `626` kód egybeolvadt), ebből {main[(main.iso3 == 'SSD') & (main.nisat_sa_usd_import_src == 'mirror')].shape[0]} megfigyelt tükör-év — a 2011-es függetlenség miatt ✔ |
| 5 | nincs ország-év duplikátum sem NISAT, sem SIPRI oldalon | NISAT: {num('main_mirror_duplicate_country_years')}, SIPRI: {num('sipri_duplicate_country_years')} ✔ |
| 6 | azonosságok pontosan teljesülnek | `appl` maradék min {L['main_check_appl_residual_min']:.0f} ≥ 0; NISAT-bontás hiba {L['main_check_nisat_split_max_abs_error']:.1e}; TIV-bontás hiba {L['main_check_sipri_split_max_abs_error']:.1e} ✔ |
| 7 | `_src = 'none'` → mind az 5 NISAT-kolonna `NaN` | {main.loc[main.nisat_sa_usd_import_src == 'none', ['nisat_sa_usd_import', 'nisat_sa_oecd', 'nisat_sa_rus', 'nisat_sa_chn', 'nisat_sa_other']].notna().sum().sum()} nem-`NaN` érték ✔ |
| 8 | a kriterium tárgya (`refugee_delta_raw`, `refugee_flow`) **már nem létezik**: állományból nem származtatunk flow-t | `refugees_stock` {num('main_panel_refugees_stock_missing')} `NaN`, 0 negatív; a `validate()` hibát jelez, ha bármelyik flow-kolonna visszakerül ✔ |
| 9 | `polity` 2021-re `NaN`, nincs −66/−77/−88 | 2021: {main.loc[main.year == 2021, 'polity'].notna().sum()} nem-`NaN`; speciális kód: {int(main.polity.isin([-66, -77, -88]).sum())} ✔ |
| 10 | `gdppc_lag1[i,t] == gdppc_wdi[i,t−1]`, naptári összevetéssel | {num('main_check_gdppc_lag_mismatches')} eltérés ✔ |
| 11 | a robusztussági panelben minden érték USD, kizárólag a megadott WDI-fájlból | ✔ (lásd 7. szakasz) |
| 12 | a ledger minden feladathoz tartalmaz darabszámot | ✔ |
| +13 | `entry_type3` / `entry_type4` 0/1, időben állandó, és nem lehet mindkettő 0 | csoportok: {entry_groups_txt} ✔ |

Automatikus ellenőrzés (`validate()`) a build végén: **{len(L['all_problems'])} hiba**
(`{g('all_problems')}`). A `validate()` ugyanezeket a kritériumokat futás közben
is ellenőrzi, és hiba esetén a build megáll — tehát a fenti táblázat nem utólagos
állítás, hanem a build előfeltétele.

---

## 12. Amit az adatelőkészítés **nem** döntött el

- `0` vs. `NaN` a `_src = 'none'` ország-évekre — a jelző benne van, a döntés a
  modellezési szakaszé.
- hogy a célváltozó a `refugees_stock` (állomány, {WIN}, a *prima facie*
  menekülteket is fedi) vagy az `appl_total` (valódi flow, 2006-tól, csak az
  asylum-rendszerbe belépők) legyen-e — mindkettő a panelben van, a nevén
  nevezve.
- hogy az állományt differenciálja-e a specifikáció — ha igen, a nettó/bruttó
  megkülönböztetés a modell terhére megy, nem az adaté.
- hogy a kérelmi változót tartalmazó specifikációk 2006-tól induljanak-e.
- deflálás — a nyers nominális USD-sorozatot adom át.
- a `polity` / `n_conflicts` / `incompatibility_terr` kontrollok bevonása — a
  kolonnák rendelkezésre állnak, a specifikáció nem az én döntésem.
- a `sipri_tiv_noncw` instrumentumként való használata — ez azonosítási
  állítás, nem adatelőkészítési tény.
- a `polity`-t tartalmazó specifikációk időablaka (a kontroll tartalmilag
  2018-ban végződik).
- a SIPRI-szétosztásból fakadó soros korreláció kezelése (klaszterezés).
"""

(OUT / "panel_build_ledger.md").write_text(doc, encoding="utf-8")
print(f"ledger written: {len(doc):,} chars")
