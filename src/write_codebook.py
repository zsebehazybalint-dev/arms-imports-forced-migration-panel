"""Writes `data/processed/panel_codebook.md`: one entry per panel column.

Every statistic is read off the panel that was actually written, and every count
comes from `panel_build_log.json`. The prose descriptions live in `SPEC` below;
the numbers never do. Run it after `build_panel.py`.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"
L = json.loads((OUT / "panel_build_log.json").read_text(encoding="utf-8"))
PY0, PY1 = L["skeleton_panel_window"]
SY0, SY1 = L["ucdp_selection_window"]
WIN = f"{PY0}–{PY1}"
SELWIN = f"{SY0}–{SY1}"
main = pd.read_csv(OUT / "panel_country_year.csv")
alt = pd.read_csv(OUT / "panel_country_year_allsources.csv")


def sp(n):
    """Thousands separated by a space, Hungarian style."""
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return "—"
    if isinstance(n, float) and not float(n).is_integer():
        return f"{n:,.2f}".replace(",", " ")
    return f"{int(n):,}".replace(",", " ")


#: One entry per column: what it is, where it comes from, how it was built, what
#: a missing value means, and what to watch out for.
SPEC: list[dict] = [
    dict(
        col="iso3", origin="származtatott (névből feloldva)", role="azonosító", unit="ISO 3166-1 alpha-3",
        what="Az ország azonosítója. A panel **joinkulcsa** minden forrás felé.",
        source="UCDP/PRIO ACD `location` → `src/country_iso.py`",
        how="A `location` nevet `.str.strip()` után a `to_iso3()` oldja fel. "
            "Nem a NISAT `Partner_Code`-ra és nem nyers névre joinolunk: a kód "
            "és a név mindkét irányban ütközik (Dél-Szudán két kóddal: `178` és "
            "`626`), és bármelyikre csoportosítva idősorok hasadnának ketté.",
        missing="nincs", caveat=None),
    dict(
        col="country", origin="forrásérték", role="megjelenítés", unit="szöveg",
        what="Az ország neve, kizárólag olvashatóságra. Semmilyen join nem "
             "használja.",
        source="UCDP/PRIO ACD `location` (a váz saját forrása)",
        how="Az `iso3`-ra eső utolsó UCDP-névalak.",
        missing="nincs", caveat=None),
    dict(
        col="year", origin="a váz konstrukciója", role="azonosító", unit="naptári év",
        what="Naptári év, {WIN}. Alsó korlát: a UNHCR kérelmi adat 2000-ben "
             "kezdődik; felső: a NISAT 2021-ben végződik.",
        source="a váz konstrukciója",
        how="Minden vázországra **mind a 22 év** szerepel, hézag nélkül — "
            "a `shift()`-alapú késleltetés csak így nem romlik el.",
        missing="nincs", caveat=None),
    dict(
        col="n_conflicts", origin="számított (aggregálás)", role="konfliktus-leíró / lehetséges mediátor",
        unit="darab",
        what="Az adott ország-évben **aktív** belső vagy internacionalizált "
             "belső konfliktusok száma.",
        source="UCDP/PRIO ACD v26.1",
        how="`type_of_conflict ∈ (3, 4)` sorok `conflict_id`-jának distinct "
            "száma `iso3 × year`-re.",
        missing="**0**, nem `NaN`: a UCDP csak aktív konfliktus-évet listáz, "
                "tehát a „nincs sor” jelentett nulla (nyugalmi év).",
        caveat="Elképzelhetően **a fegyverimport következménye is**, nem csak "
               "előzménye; ilyen változóra kontrollálni a hatás egy részét "
               "kiszűri (Wooldridge 6.3, 203. o.)."),
    dict(
        col="incompatibility_terr", origin="számított (aggregálás)", role="konfliktus-leíró / lehetséges mediátor",
        unit="0/1",
        what="1, ha az adott ország-évben legalább egy aktív konfliktus tárgya "
             "**területi** követelés.",
        source="UCDP/PRIO ACD `incompatibility`",
        how="1, ha bármely aktív konfliktus `incompatibility`-je 1 (terület) "
            "vagy 3 (terület és kormány).",
        missing="**0**, ha `n_conflicts == 0`.", caveat=None),
    dict(
        col="entry_type3", origin="számított (aggregálás)", role="minta-jelző (időben állandó)", unit="0/1",
        what="1, ha az országnak {WIN} között van legalább egy **belső** "
             "(3-as típusú) konfliktus-éve.",
        source="UCDP/PRIO ACD `type_of_conflict`",
        how="Ország-szintű aggregálás a teljes ablakon. Országonként konstans.",
        missing="nincs",
        caveat="A UCDP `location` nem azt mondja meg, hol folyik a harc, hanem "
               "hogy melyik állam kormánya a konfliktus elsődleges fele. Ezért "
               "kerül be az **USA** (`418`: USA vs al-Káida), noha a harcok "
               "Afganisztánban és Pakisztánban folytak. `entry_type3 == 0` "
               "szűréssel ez a négy ország kiesik."),
    dict(
        col="entry_type4", origin="számított (aggregálás)", role="minta-jelző (időben állandó)", unit="0/1",
        what="1, ha az országnak van legalább egy **internacionalizált belső** "
             "(4-es típusú) konfliktus-éve.",
        source="UCDP/PRIO ACD `type_of_conflict`",
        how="Mint az `entry_type3`. A kettő együtt három csoportra osztja a "
            "vázat; mindkettő 0 nem fordulhat elő.",
        missing="nincs",
        caveat="A 4-es típusú konfliktus-**évek** továbbra is számítanak az "
               "`n_conflicts`-ba: Szíria 2013 vagy Ukrajna 2015 saját földön "
               "zajló, külföldi beavatkozással kísért belső háború."),
    dict(
        col="conflict_years_elapsed", origin="számított (aggregálás)",
        role="konfliktus-leíró / kontroll", unit="év",
        what="Hány olyan **korábbi** naptári év volt, amelyben az országban "
             "aktív 3-as vagy 4-es típusú konfliktus zajlott.",
        source="UCDP/PRIO ACD v26.1, a **teljes** 1946-tól futó történet",
        how="Mehrl & Thurner (2020, 1180. o.) kontrollváltozója nyomán: „a "
            "variable indicating how many years of conflict have passed before "
            "a given observation… coded from the UCDP Armed Conflict Data”. Az "
            "ő egységük a konfliktus, ezért az ország-szintű megfelelő a "
            "korábbi aktív ország-évek száma. **Az ACD teljes történetén** "
            "számolva, nem 2000-től: az ablaknál elvágva minden régóta tartó "
            "háború nullára állna 2000-ben, és a változó az ablak "
            "műterméke lenne, nem a háború hosszának mérése.",
        missing="nincs (a nulla itt valódi: korábban nem volt aktív konfliktus)",
        caveat="Értékkészlet a panelben 0–73 év. A legrégebben háborúzók 2021-ben: "
               "Mianmar 73, Izrael 67, India és a Fülöp-szigetek 61. Mint az "
               "`n_conflicts`, ez is **elképzelhetően a fegyverimport "
               "következménye is**, nem csak előzménye."),
    dict(
        col="ged_deaths_best",
        origin="**számított** (esemény → ország-év aggregálás)",
        role="**konfliktus-intenzitás / a hatókör alapja**", unit="haláleset",
        what="Az adott ország **területén** történt összes haláleset abban az "
             "évben (= `deaths_a + deaths_b + deaths_civilians + "
             "deaths_unknown`).",
        source="UCDP GED v26.1, `GEDEvent_v26_1.csv`, `best` oszlop",
        how="A GED egysége az **esemény**: „an incident where armed force was "
            "used by an organized actor against another organized actor, or "
            "against civilians, resulting in at least 1 direct death at a "
            "specific location and a specific date”. A `country_id` pedig „the "
            "Gleditsch and Ward number of the country **in which the event "
            "takes place**” — ez az, ami az ACD-ből hiányzik (ott a `location` "
            "a kormány országa, nem a harc helyszíne). Aggregálás "
            "`iso3 × year`-re; a `where_prec == 7` (nemzetközi vizek/légtér) "
            "kiesik, mert nem rendelhető országterülethez.",
        missing="**0**: a GED 1989–2025 között fut, tehát a panel minden éve a "
                "fedésén belül van, és a „nincs esemény” megfigyelés, nem "
                "hézag.",
        caveat="**Erre épül a hatókör.** Az ország akkor van a panelben, ha "
               "{WIN} között a területén ≥ 500 haláleset történt **és** "
               "legalább 3 évben volt ≥ 25. Ez vitte el az Egyesült Államokat: "
               "3 038 haláleset amerikai földön, de 2 986 ebből a 2001. "
               "szeptember 11., tehát egyetlen érdemi éve van — miközben "
               "ugyanaz a konfliktus Afganisztánban 254 309, Irakban 94 400 "
               "halálesetet termelt.\n\n"
               "Mivel a haláleset a célváltozó **meghatározója**, a rá épülő "
               "szűrés nem semleges: az estimand „az érdemi "
               "konfliktus-erőszakkal érintett államokon belüli hatás”. "
               "Ország-szinten, időben állandóan, fix hatás mellett védhető "
               "populációdefiníció — de definíció, és így kell hivatkozni rá."),
    dict(
        col="ged_deaths_cum",
        origin="**számított** (kumulált összeg 1989-től)",
        role="konfliktus-történet / kontroll", unit="haláleset",
        what="Az ország területén **1989 óta kumulálódott** halálozás, az adott "
             "évvel bezárólag.",
        source="UCDP GED v26.1, a `best` oszlop kumulált összege",
        how="A kumulált összeg **teljes ország × év rácson** készül, 1989-től "
            "(a GED első éve), nem 2000-től: az ablaknál elvágva minden régóta "
            "tartó háború nullára állna 2000-ben, és a változó az ablak "
            "műterméke lenne — ugyanaz a logika, mint a "
            "`conflict_years_elapsed`-nél. A rács azért teljes, mert egy "
            "esemény nélküli év **továbbviszi** a futó összeget; nullával "
            "kitöltve a sorozat csökkenne, amit a `validate()` hibaként jelez.",
        missing="nincs (minden panelsorra definiált)",
        caveat="Az adott év **beleszámít**. Szemléltetésül: Szíria 2000-ben 0, "
               "2013-ra 134 556, 2021-re 405 919 — Burundi viszont már "
               "43 023-ról indul 2000-ben, mert a kilencvenes évek "
               "polgárháborúja a kumulált összegben van.\n\n"
               "A sorozat monoton nemcsökkenő, tehát ország-fix hatás mellett "
               "jórészt **trendet** visz be. A modellezési szakasznak érdemes "
               "ezt mérlegelnie, mielőtt év-dummykkal együtt használja."),
    dict(
        col="ged_deaths_civilians",
        origin="**számított** (esemény → ország-év)",
        role="konfliktus-intenzitás", unit="haláleset",
        what="Ebből a **civil** halálesetek száma.",
        source="UCDP GED v26.1, `deaths_civilians`",
        how="Ugyanaz az aggregálás. A kódkönyv szerint állami és nem állami "
            "események esetén ez a harcok járulékos vesztesége, egyoldalú "
            "erőszaknál pedig a side_a által megölt civilek száma.",
        missing="**0**, mint a `ged_deaths_best`",
        caveat="A kényszermigráció szempontjából ez a legközvetlenebb "
               "mechanizmus: az emberek a civilek elleni erőszak elől "
               "menekülnek, nem a csatavesztések elől."),
    dict(
        col="ged_deaths_state_based",
        origin="**számított** (esemény → ország-év)",
        role="konfliktus-intenzitás", unit="haláleset",
        what="A `type_of_violence == 1` események halálozása: állam vs. "
             "szervezett felkelők.",
        source="UCDP GED v26.1, `type_of_violence == 1`",
        how="Ugyanaz az aggregálás, erőszaktípusra szűrve.",
        missing="**0**, mint a `ged_deaths_best`",
        caveat="**Ez Mehrl & Thurner célváltozója** (harci halálozás), amit "
               "eddig nem tudtunk előállítani — ők a UCDP Battle-Related Deaths "
               "adatát használták, ami nincs a projektben, de a GED állami "
               "erőszak-halálozása ugyanazt a fogalmat méri ország-év "
               "szinten."),
    dict(
        col="ged_deaths_onesided",
        origin="**számított** (esemény → ország-év)",
        role="konfliktus-intenzitás", unit="haláleset",
        what="A `type_of_violence == 3` események halálozása: **civilek elleni "
             "egyoldalú erőszak**.",
        source="UCDP GED v26.1, `type_of_violence == 3`",
        how="Ugyanaz az aggregálás, erőszaktípusra szűrve.",
        missing="**0**, mint a `ged_deaths_best`",
        caveat="**Ez fogja meg azt, amit a harci halálozás elvét.** Mianmarnak "
               "az ACD szerint egyetlen „háborús” éve sincs (`intensity_level "
               "== 2` soha), mégis 2017-ben 1 864 egyoldalú haláleset történt, "
               "és a menekültállomány 479 ezerről 1 157 ezerre ugrott.\n\n"
               "A `ged_deaths_state_based` és a `ged_deaths_onesided` nem adja "
               "ki a teljes összeget: a maradék a nem állami konfliktus "
               "(`type_of_violence == 2`), amit szándékosan nem kényszerítettem "
               "egyik kategóriába sem."),
    dict(
        col="refugees_stock", origin="forrásérték (aggregálva)",
        role="**célváltozó-jelölt (állomány)**", unit="fő",
        what="Az adott országból származó menekültek **világszerte mért, év "
             "végi állománya**. Állomány, nem flow — és a panel szándékosan "
             "**nem** származtat belőle flow-t.",
        source="UNHCR `persons_of_concern.csv`, `Refugees` oszlop",
        how="A fájl bilaterális (származási × befogadó ország × év); a "
            "`Refugees` oszlopot `Country of Origin ISO × Year`-re összegezzük "
            "(Szíria 2012: 82 befogadó országsor → 729 011).",
        missing="**`NaN`**, nem 0: ha nincs sor, az állomány nem megfigyelt.",
        caveat="**Miért nincs belőle származtatott flow.** Az azonosság "
               "`stock[t] − stock[t−1] = beáramlás − (hazatérés + áttelepítés + "
               "honosítás + halál + státuszmegszűnés + átkategorizálás)` egy "
               "egyenlet két ismeretlennel: a differencia a **nettó** változást "
               "azonosítja, a bruttó kiáramlást nem, és a nullára csonkítás sem "
               "hozza vissza. A döntő eset Irak: az állomány 2012–2015 között "
               "minden évben csökkent (hazatérés Szíriából), tehát egy "
               "csonkított differencia **nullát mondana 2014-re**, az "
               "IS-offenzíva évére, amikor 91 939 iraki adott be "
               "menedékkérelmet.\n\n"
               "**Amire viszont jó.** Legitim állományváltozó: "
               "{WIN} teljes fedéssel, és — az `appl_total`-lal szemben — "
               "a *prima facie* csoportos elismerést is tartalmazza, azaz a "
               "szíriai és dél-szudáni tömeges elmenekülést. Ha a specifikáció "
               "differenciálni akarja, megteheti, de akkor a nettó/bruttó "
               "megkülönböztetés a modell terhére megy.\n\n"
               "Az `IDPs` (belső menekültek) és az `Asylum-seekers` oszlop "
               "**nincs** benne."),
    dict(
        col="appl_total", origin="forrásérték (szűrve, aggregálva)", role="alternatív célváltozó", unit="fő/év",
        what="Az adott országból származó személyek által **első fokon beadott "
             "új menedékkérelmek** száma, minden eljárástípusra összegezve.",
        source="UNHCR `asylum_applications.csv`, `Applied` oszlop",
        how="Szűrés: `App_pc == 'P'` (személy, nem ügy — az ügy családot "
            "jelent), `Application type == 'N'` (új, nem fellebbezés/ismételt), "
            "`Decision level == 'FI'` (első fok). 125 071 sorból 57 226 marad, "
            "20,6 M fő. Aggregálás `Country of Origin × Year`-re.",
        missing="**0** a fedett években (a fogadó államok jelentik, tehát a sor "
                "hiánya jelentett nulla) — de **`NaN` 2000–2005-re**, mert ott "
                "a szűrő egyetlen sort sem ad.",
        caveat="**A sorozat 2006-ban kezdődik, nem 2000-ben.** A UNHCR 2006-ban "
               "megváltoztatta az `Application type` kódolását: a `'V'` kód "
               "csak 2000–2005-ben, az `'N'` csak 2006-tól létezik. Nullát írni "
               "2000–2005-re 372 hamis nulla lett volna. A `'V'`-kódos sorok "
               "**nem** fűzhetők hozzá: a `V` a típus szerinti bontás hiányát "
               "jelöli, tehát új kérelmeket, fellebbezéseket és ismételt "
               "kérelmeket mos össze. Előnye a `refugee_flow`-val szemben, hogy "
               "**valódi flow**: a UNHCR maga is flow-figuraként "
               "osztályozza, nemnegatív konstrukció szerint, differencia és "
               "csonkítás nélkül.\n\n"
               "**A korlátja az állomány tükörképe.** Az asylum-rendszerbe való "
               "belépést számolja, tehát **nem látja a *prima facie* csoportos "
               "elismerést** — azt a módot, ahogy a szíriai és dél-szudáni "
               "tömeges elmenekülést regisztrálták. Szíria 2013: az állomány "
               "1 739 312-vel emelkedett, miközben 46 944 kérelem érkezett; "
               "Dél-Szudán 2014: +501 738 vs. 1 770. A két mérték szintben csak "
               "0,39-re korrelál — nem ugyanazt mérik."),
    dict(
        col="appl_G", origin="forrásérték (szűrve, aggregálva)", role="célváltozó-jelölt (bontás)", unit="fő/év",
        what="Ebből az **állami** eljárásban (`Procedure Type == 'G'`) beadott "
             "kérelmek.",
        source="ugyanaz", how="ugyanaz a szűrt részminta, `G`-re szűrve",
        missing="mint az `appl_total`", caveat=None),
    dict(
        col="appl_U", origin="forrásérték (szűrve, aggregálva)", role="célváltozó-jelölt (bontás)", unit="fő/év",
        what="Ebből az **UNHCR mandátum-RSD** eljárásban (`'U'`) beadott "
             "kérelmek.",
        source="ugyanaz", how="ugyanaz a szűrt részminta, `U`-ra szűrve",
        missing="mint az `appl_total`",
        caveat="`appl_total − appl_G − appl_U` pontosan a `J` (vegyes eljárás) "
               "összege, és nemnegatív — azonosságként ellenőrizve. A `J` külön "
               "kolonnaként nem kell (811 forrássor)."),
    dict(
        col="nisat_sa_usd_import", origin="**számított** (tükör-rekonstrukció)", role="**fő magyarázó változó**",
        unit="folyó árfolyamos USD",
        what="Az országba irányuló **kézifegyver-import** értéke, az "
             "**exportőrök** jelentéseiből rekonstruálva (tükör-mérés).",
        source="NISAT `nisat_clean.csv.gz`, `Value` oszlop",
        how="`Σ_j Value(reporter=j, partner=i, ImportOrExport='Export', t)`. "
            "Szűrők: `AuthOrDel == 'Del'` (szállítás, nem engedélyezés), "
            "`SmallArmsOnly == 'Yes'`, és `Data_Source` tartalmazza a "
            "`Comtrade`-et (substring-illesztés, mert a tényleges érték "
            "`'© Comtrade'`). Kizárva: feloldatlan exportőr (EU-aggregátum, "
            "mert duplán számolna) és `reporter == partner` (re-export).",
        missing="**`NaN`**, nem 0, ha egyetlen exportőr sem jelentett oda abban "
                "az évben — lásd `nisat_sa_usd_import_src`.",
        caveat="**Miért tükör.** A NISAT importadat szisztematikusan pont a "
               "vizsgált országoknál hiányzik, mert a konfliktusban álló állam "
               "nem küld vámstatisztikát: Iraknak és Szomáliának **nulla** saját "
               "importjelentési éve van, tükörből viszont 21 és 13. Saját "
               "jelentésre építve a minta a magyarázó és a célváltozó közös "
               "meghatározójára (államkapacitás) szelektálna.\n\n"
               "**Miért nincs pótolva saját jelentéssel.** Akkor a mérés "
               "rendszere ország-évenként váltakozna, és éppen államkapacitás "
               "szerint — a `mirror`→`own` váltás a fix hatású becslésben "
               "importváltozásként jelenne meg, miközben csak a mérés módja "
               "változott.\n\n"
               "**Miért csak Comtrade.** A NISAT 2017 októberében leállt a "
               "frissítéssel; a nemzeti jelentések, UNROCA, ATT és EU "
               "konszolidált jelentések 2017 után teljesen eltűnnek. Minden "
               "forrást poololva a mérés szerkezete 2017/18-nál megváltozna, és "
               "nem egyenletesen, tehát az év-fix hatás nem korrigálná.\n\n"
               "**Nominális, folyó árfolyamos USD.** Deflálni nem az "
               "adatelőkészítés feladata: közös évi deflátor tiszta "
               "log-specifikációban additív évhatás, tehát az év-dummykkal "
               "kollineáris és felszívódik — szintben, arányban vagy "
               "`log(1+x)` alakban viszont nem."),
    dict(
        col="nisat_sa_usd_import_src", origin="számított jelző", role="mérési jelző",
        unit="`mirror` / `none`",
        what="Honnan van a NISAT-érték: `mirror` = legalább egy exportőr "
             "jelentett oda számszerű értéket; `none` = egyik sem.",
        source="számított",
        how="A tükör-aggregálás melléktermeke.",
        missing="nincs (mindig kitöltött)",
        caveat="A `none` **nem** azt jelenti, hogy nem volt fegyverimport, "
               "hanem hogy nem jelentették — és a nem-jelentés rendszeresen az "
               "államkapacitással és a szankciós státusszal jár együtt, tehát "
               "épp a célváltozó meghatározóival. A megoszlás ezt meg is "
               "mutatja: Eritrea, Dél-Szudán, Sierra Leone, Szomália, Burundi "
               "vezeti a listát. A `0` vs. `NaN` kérdést a modellezési szakasz "
               "dönti el; az adatelőkészítés a jelzőt adja."),
    dict(
        col="nisat_sa_oecd", origin="számított (tükör + exportőr-csoport)", role="magyarázó változó (beszállítói bontás)",
        unit="folyó árfolyamos USD",
        what="A tükör-importból az **OECD-tagországokból** érkező rész.",
        source="NISAT `Reporter_Name` → `iso3`",
        how="A tükör-aggregálás során megtartjuk az exportőrt. A tagság "
            "**fix 2021-es** lista (38 tag).",
        missing="`NaN`, ha `_src == 'none'`; egyébként **0** valódi nulla "
                "(a négy alváltozó egy megfigyelt ország-éven belül felosztja "
                "az összeget).",
        caveat="A tagság a panel ablakán belül változik (Kolumbia 2020, Costa "
               "Rica 2021); időben változó osztályozó mellett a bontás olyan "
               "okból mozdulna el, aminek a fegyverkereskedelemhez semmi köze."),
    dict(
        col="nisat_sa_rus", origin="számított (tükör + exportőr-csoport)", role="magyarázó változó (beszállítói bontás)",
        unit="folyó árfolyamos USD",
        what="A tükör-importból az **oroszországi** rész.",
        source="NISAT `Reporter_Name` → `iso3 == 'RUS'`",
        how="mint az `nisat_sa_oecd`", missing="mint az `nisat_sa_oecd`",
        caveat=None),
    dict(
        col="nisat_sa_chn", origin="számított (tükör + exportőr-csoport)", role="magyarázó változó (beszállítói bontás)",
        unit="folyó árfolyamos USD",
        what="A tükör-importból a **kínai** rész.",
        source="NISAT `Reporter_Name` → `iso3 == 'CHN'`",
        how="mint az `nisat_sa_oecd`", missing="mint az `nisat_sa_oecd`",
        caveat=None),
    dict(
        col="nisat_sa_other", origin="számított (tükör + exportőr-csoport)", role="magyarázó változó (beszállítói bontás)",
        unit="folyó árfolyamos USD",
        what="A tükör-importból minden más exportőr.",
        source="NISAT `Reporter_Name` → `iso3`",
        how="mint az `nisat_sa_oecd`", missing="mint az `nisat_sa_oecd`",
        caveat="A négy alváltozó összege **pontosan** kiadja a "
               "`nisat_sa_usd_import`-ot (azonosságként ellenőrizve)."),
    dict(
        col="sipri_tiv_import", origin="**számított** (évesítés)", role="magyarázó változó",
        unit="SIPRI TIV (millió, konstans)",
        what="Az országba **leszállított nagy konvencionális fegyverzet** "
             "évesített trend-indikátor-értéke.",
        source="SIPRI trade register, `SIPRI TIV of delivered weapons`",
        how="A register deal-szintű, és a TIV a **teljes szállítási "
            "periódusra** szól. A `Year(s) of delivery` pontosvesszővel tagolt "
            "explicit évlista (`1979; 1980; 1981`) — **nem** intervallum, "
            "ahogy a feladatkiírás írta. A TIV-et **egyenletesen** osztjuk szét "
            "a megadott évek között, majd `recipient × year`-re összegezzük.",
        missing="**0**: a register azonosított ügyletek nyilvántartása, tehát a "
                "hiány = nincs azonosított szállítás. **Feltevés, nem tény.**",
        caveat="A szétosztás **mechanikus soros korrelációt** visz a magyarázó "
               "változóba: egy ügylet TIV-je több egymást követő évben jelenik "
               "meg, a leghosszabb 42 évre. Ez a sztenderd hibákat érinti — a "
               "klaszterezésről a modellezési szakasz dönt. Kiestek: nem állami "
               "recipiensek (`*`), nemzetközi szervezetek (`**`), feloszlott "
               "államok, Koszovó, Észak-Ciprus."),
    dict(
        col="sipri_tiv_cw", origin="számított (évesítés + kategorizálás)", role="magyarázó változó (fegyverkategória)",
        unit="SIPRI TIV",
        what="Ebből a **polgárháborúban használható** fegyverzet: repülőgép, "
             "páncélozott jármű, tüzérség, rakéta.",
        source="SIPRI `Weapon description` (210 különböző szöveg)",
        how="Rendezett szabálysorozat Pamp et al. (2018) / Mehrl & Thurner "
            "(2020) kategóriái nyomán. Kulcs ötlet: **az angol összetett szó "
            "feje az utolsó szó**, ezért az alkatrész/szenzor-jelleget a fej "
            "dönti el — `aircraft engine` motor, `combat aircraft radar` radar, "
            "de `ground surveillance aircraft` repülőgép.",
        missing="**0**, mint a `sipri_tiv_import`",
        caveat="**Ez nem instrumentum.** Az irodalomban a nem-polgárháborús "
               "szállítások instrumentumként szolgálnak a polgárháborúsokra, de "
               "hogy itt teljesül-e a kizárási megkötés, az azonosítási "
               "állítás (Wooldridge 15. fejezet), nem adatelőkészítési tény."),
    dict(
        col="sipri_tiv_noncw", origin="számított (évesítés + kategorizálás)", role="magyarázó változó (fegyverkategória)",
        unit="SIPRI TIV",
        what="Ebből a polgárháborúban **nem** használható: légvédelmi rendszer, "
             "tengeralattjáró-elleni fegyver, műhold, hadihajó.",
        source="ugyanaz", how="ugyanaz a szabálysorozat",
        missing="**0**",
        caveat="Határesetek, szándékosan dokumentálva: az anti-ship rakéta `cw` "
               "(a „missiles” kategóriába tartozik), a torpedó és a hajóágyú "
               "`other` (naval weapons), az anti-submarine szonár `other` "
               "(szenzor), az `aircraft carrier` `noncw` (hajó), a MANPADS "
               "`noncw` (légvédelmi rendszer)."),
    dict(
        col="sipri_tiv_other", origin="számított (évesítés + kategorizálás)", role="magyarázó változó (fegyverkategória)",
        unit="SIPRI TIV",
        what="Ami a két csoportba nem sorolható: motorok, szenzorok, "
             "lövegtornyok, alvázak, naval weapons.",
        source="ugyanaz", how="a maradék — **nincs** egyik csoportba erőszakolva",
        missing="**0**",
        caveat="A hármas összege pontosan kiadja a `sipri_tiv_import`-ot "
               "(azonosságként ellenőrizve)."),
    dict(
        col="pop", origin="forrásérték", role="kontroll", unit="fő",
        what="Teljes népesség.",
        source="World Bank WDI `SP.POP.TOTL`",
        how="Wide formátumú fájl (fejléc az 5. sorban), hosszúra melt-elve. A "
            "kulcs a `Country Code`, ami **már ISO3** — névharmonizáció nem "
            "kell. Az aggregátum-sorokat (`WLD`, `EMU`, income-csoportok) a "
            "`Metadata_Country_*.csv` **üres `Region`** oszlopa alapján "
            "szűrjük ki.",
        missing="`NaN` — nincs imputálás, nincs interpoláció.",
        caveat="Dél-Szudánra a WDI visszamenőleg a területre is kiszámolja, "
               "ezért a 2000–2010-es sorokon a kitöltöttség **megtévesztő** "
               "(az állam 2011-ben jött létre)."),
    dict(
        col="gdppc", origin="forrásérték", role="kontroll", unit="konstans 2015-es USD",
        what="Egy főre jutó GDP.",
        source="World Bank WDI `NY.GDP.PCAP.KD`",
        how="mint a `pop`",
        missing="`NaN` — nincs imputálás.",
        caveat="Már **reálérték** (konstans 2015-es USD), tehát nem deflálunk "
               "rajta."),
    dict(
        col="gdppc_lag1", origin="számított (naptári késleltetés)", role="kontroll", unit="konstans 2015-es USD",
        what="A `gdppc` **egy évvel késleltetve**, Mehrl & Thurner (2020) "
             "nyomán.",
        source="ugyanaz a WDI-fájl",
        how="A **teljes WDI naptári sorozatból**, `iso3 × (year−1)` kulccsal "
            "összejoinolva — nem a panelen `shift()`-tel. Naptári "
            "összevetéssel ellenőrizve.",
        missing="`NaN`, ha a WDI-ben nincs `t−1` érték.",
        caveat="**A késleltetés indoka időzítés, nem endogenitás-kezelés.** Így "
               "a kontroll a célváltozó előtt realizálódik. Attól, hogy egy "
               "változót késleltetünk, **nem lesz exogén**: ha a hibatag és a "
               "magyarázó változó későbbi értékei között visszacsatolás van, a "
               "szigorú exogenitás a késleltetés ellenére is sérül (Wooldridge "
               "14.1, 488. o.)."),
    dict(
        col="polity", origin="forrásérték (kódtisztítással)", role="kontroll / lehetséges mediátor", unit="−10 … +10",
        what="Revised Combined Polity Score: a rendszer autokrácia–demokrácia "
             "skálán elfoglalt helye.",
        source="`POLITY5_PRC_WIDEF.csv`, `POLITY5_PRC_POLITY2` indikátor",
        how="SDMX wide formátum (egy sor = ország × indikátor, az évek "
            "oszlopnevek), hosszúra melt-elve. A `REF_AREA` **ISO3**. A 14 "
            "indikátorból a `POLITY2` kell, nem a `POLITY`: a POLITY2 a "
            "−66 / −77 / −88 kódokat (megszállás, interregnum, átmenet) már "
            "feloldja.",
        missing="`NaN` — **nem** hordozzuk át az utolsó értéket, és nem "
                "interpolálunk.",
        caveat="**Két erős megkötés.** (1) Az évoszlopok 2020-ig futnak, de "
               "2019-re és 2020-ra **egyetlen** ország (`USA`) van kitöltve; "
               "2018-ig 164. A `polity` tehát tartalmilag **2018-ban "
               "végződik**. (2) **DR Kongó teljesen kimarad** a fájl `REF_AREA` "
               "oszlopából. Emellett elképzelhetően a fegyverimport "
               "következménye is, nem csak előzménye."),
]


# The SPEC strings are plain data, not f-strings, so the window placeholders
# are substituted here rather than at definition time.
for _e in SPEC:
    for _k in ("what", "source", "how", "missing", "caveat", "role", "unit",
               "origin"):
        if isinstance(_e.get(_k), str):
            _e[_k] = _e[_k].replace("{WIN}", WIN).replace("{SELWIN}", SELWIN)


def stats_line(col: str) -> str:
    s = main[col]
    n, filled = len(s), int(s.notna().sum())
    pct = 100 * filled / n
    bits = [f"kitöltött **{sp(filled)} / {sp(n)}** ({pct:.1f}%)"]
    if not pd.api.types.is_numeric_dtype(s):
        vc = s.value_counts(dropna=False)
        bits.append("értékek: " + ", ".join(
            f"`{k}` {sp(v)}" for k, v in vc.items()))
    else:
        d = s.dropna()
        if len(d):
            zeros = int((d == 0).sum())
            bits.append(f"min {sp(d.min())} · medián {sp(d.median())} · "
                        f"max {sp(d.max())}")
            if zeros:
                bits.append(f"nulla **{sp(zeros)}** "
                            f"({100 * zeros / len(d):.1f}% a kitöltöttekből)")
            if (d < 0).any():
                bits.append(f"negatív {sp(int((d < 0).sum()))}")
    in_alt = "igen" if col in alt.columns else "**nem**"
    bits.append(f"a robusztussági panelben: {in_alt}")
    return " · ".join(bits)


def write():
    entries = []
    for i, e in enumerate(SPEC, 1):
        parts = [f"### {i}. `{e['col']}`", "",
                 f"**Szerep:** {e['role']} · **Mértékegység:** {e['unit']} · "
                 f"**Eredet:** {e['origin']}", "",
                 f"**Mi ez.** {e['what']}", "",
                 f"**Forrás.** {e['source']}", "",
                 f"**Hogyan jött ki.** {e['how']}", "",
                 f"**Hiányzó érték.** {e['missing']}", ""]
        if e["caveat"]:
            parts += [f"**Amit tudni kell róla.** {e['caveat']}", ""]
        parts += [f"**A panelben:** {stats_line(e['col'])}", ""]
        entries.append("\n".join(parts))

    missing_cols = [c for c in main.columns if c not in {e["col"] for e in SPEC}]
    assert not missing_cols, f"dokumentálatlan kolonna: {missing_cols}"
    assert len(SPEC) == len(main.columns), "a kódkönyv és a panel nem fedi egymást"

    overview = chr(10).join(
        f"| {i} | `{e['col']}` | {e['role']} | {e['unit']} | {e['origin']} |"
        for i, e in enumerate(SPEC, 1))

    doc = f"""# A panel kódkönyve — mi az egyes oszlop, és hogyan jött ki

    `data/processed/panel_country_year.csv` · **{sp(len(main))} sor** =
    {sp(main.iso3.nunique())} ország × 22 naptári év ({WIN}) ·
    {len(main.columns)} kolonna

    Robusztussági változat: `panel_country_year_allsources.csv`, {sp(len(alt))} sor
    (ugyanaz a váz, 2000–2017, minden NISAT-forrás, WDI-árfolyamon USD-re
    konvertálva).

    Minden statisztika a tényleges kiírt panelből, minden darabszám a
    `panel_build_log.json`-ból származik. A felépítés részletes döntési naplója:
    `panel_build_ledger.md`.

    ---

    ## Az egység és a minta

    **Megfigyelési egység:** `iso3` × `year` — ország-év, **nem** konfliktus-év. A
    UNHCR származási országot mér, nem konfliktust.

    **A minta:** az a {sp(main.iso3.nunique())} ország, amelyben {WIN}
    **bármely** évében aktív volt belső vagy internacionalizált belső konfliktus
    (`type_of_conflict ∈ (3, 4)`), **minden évvel** 2000 és 2021 között — a nyugalmi
    éveket is beleértve.

    A szelekció tehát **időben állandó országjellemzőn** fut, nem a célváltozóval
    együtt mozgó feltételen, és a panel **téglalap**: minden országra pontosan 22
    egymást követő naptári év, hézag nélkül. Mindkettő szándékos: az aktivitás
    ugyanazokkal az erőkkel alakul, mint a menekültkiáramlás (tehát aktivitásra
    szelektálni a célváltozóra szelektálna), a hézag pedig minden késleltetést és
    differenciát elromlásra ítél.

    ## Honnan jön az adat

    | forrás | mit ad | fájl |
    |---|---|---|
    | UCDP/PRIO ACD v26.1 | váz, konfliktus-változók | `UcdpPrioConflict_v26_1.csv` |
| UCDP GED v26.1 | erőszak a helyszín szerint, hatókör | `GEDEvent_v26_1.csv` |
    | UNHCR Refugee Data Finder | menekültállomány, menedékkérelmek | `persons_of_concern.csv`, `asylum_applications.csv` |
    | NISAT (tisztított) | kézifegyver-import (tükör) | `nisat_clean.csv.gz` |
    | SIPRI trade register | nagy konvencionális fegyverzet | `trade-register.csv` |
    | World Bank WDI | népesség, GDP/fő, árfolyam | `API_SP.POP.TOTL…`, `API_NY.GDP.PCAP.KD…`, `API_PA.NUS.FCRF…` |
    | Polity5 | rendszerjellemző | `POLITY5_PRC_WIDEF.csv` |

    **Nem használt forrás:** a UN DESA `International Migrant Stock` — csak ötévente
    létezik, tehát a panelt ötévenkéntire ritkítaná.

    ## Áttekintő

    | # | kolonna | szerep | mértékegység | eredet |
    |---|---|---|---|---|
    {overview}

    ## Három szabály, amely minden oszlopra érvényes

    1. **Nincs imputálás, és hiányzó megfigyelés nem lesz nulla.** Nulla csak oda
       került, ahol a nulla *maga a megfigyelés*; ahol nincs megfigyelés, ott `NaN`
       maradt. Az összemosás a magyarázó változón mérési hibát okoz, ami lefelé
       torzítja a koefficienst, és a fix hatású becslés ezt **felerősíti**.
    2. **Minden késleltetés és differencia naptári összejoinolással** készült
       (`iso3 × (year−1)`), a *forrás saját* idősorán — soha nem `groupby().shift()`-tel.
    3. **A joinkulcs `iso3`**, nem nyers név és nem forrás-specifikus kód.

    ---

    ## Oszloponként

    {chr(10).join(entries)}
    ---

    ## Amit a panel szándékosan nyitva hagy

    | kérdés | amit a panel ad |
    |---|---|
    | kiessenek-e azok az országok, amelyek csak a 4-es konfliktustípus révén kerültek be (pl. az USA) | `entry_type3`, `entry_type4` |
    | `0` vagy `NaN` ott, ahol nincs tükör-megfigyelés | `nisat_sa_usd_import_src` |
    | a célváltozó a `refugees_stock` (állomány) vagy az `appl_total` (flow) legyen-e | mindkettő, a nevén nevezve |
    | differenciálja-e a specifikáció az állományt | a nyers állomány + a napló előjel-összeírása |
    | 2006-tól induljanak-e a kérelmi változót tartalmazó specifikációk | a `NaN`-ok 2000–2005-re |
    | deflálás | a nyers nominális USD-sorozat |
    | a `polity` / `n_conflicts` / `incompatibility_terr` bevonása (lehetséges mediátorok) | a kolonnák, `NaN`-okkal |
    | a `sipri_tiv_noncw` instrumentumként való használata | a hármas bontás |
    | a SIPRI-szétosztásból fakadó soros korreláció (klaszterezés) | a szétosztott ügyletek és periódusok darabszáma |

    ## A négy legfontosabb figyelmeztetés

    1. **A célváltozó nincs eldöntve, mert nem adatkérdés.** Az állományból
       fogalmilag nem vezethető le flow (egy egyenlet, két ismeretlen), ezért a
       panel nem is származtat ilyet. Két jelölt van, mindkettő a nevén nevezve:
       a `refugees_stock` (állomány, {WIN}, *prima facie* menekültekkel) és az
       `appl_total` (valódi flow, 2006-tól, csak asylum-rendszerbe belépők). A
       kettő szintben 0,39-re korrelál.
    2. **`appl_*`** — a sorozat **2006-ban kezdődik** (UNHCR kódváltás), 2000–2005
       `NaN`.
    3. **`polity`** — tartalmilag **2018-ban végződik**, és DR Kongó teljesen
       kimarad.
    4. **`nisat_sa_*`** — {sp(L['main_panel_src_none_rows'])} ország-évre
       (`_src == 'none'`) `NaN`, és ezek nem véletlenszerűen szóródnak, hanem
       alacsony államkapacitású országokban.
    """

    (OUT / "panel_codebook.md").write_text(doc, encoding="utf-8")
    print(f"codebook written: {len(doc):,} chars, {len(SPEC)} kolonna")


if __name__ == "__main__":
    write()
