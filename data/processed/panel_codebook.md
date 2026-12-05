# A panel kódkönyve — mi az egyes oszlop, és hogyan jött ki

    `data/processed/panel_country_year.csv` · **736 sor** =
    46 ország × 22 naptári év (2006–2021) ·
    31 kolonna

    Robusztussági változat: `panel_country_year_allsources.csv`, 552 sor
    (ugyanaz a váz, 2000–2017, minden NISAT-forrás, WDI-árfolyamon USD-re
    konvertálva).

    Minden statisztika a tényleges kiírt panelből, minden darabszám a
    `panel_build_log.json`-ból származik. A felépítés részletes döntési naplója:
    `panel_build_ledger.md`.

    ---

    ## Az egység és a minta

    **Megfigyelési egység:** `iso3` × `year` — ország-év, **nem** konfliktus-év. A
    UNHCR származási országot mér, nem konfliktust.

    **A minta:** az a 46 ország, amelyben 2006–2021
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
    | 1 | `iso3` | azonosító | ISO 3166-1 alpha-3 | származtatott (névből feloldva) |
| 2 | `country` | megjelenítés | szöveg | forrásérték |
| 3 | `year` | azonosító | naptári év | a váz konstrukciója |
| 4 | `n_conflicts` | konfliktus-leíró / lehetséges mediátor | darab | számított (aggregálás) |
| 5 | `incompatibility_terr` | konfliktus-leíró / lehetséges mediátor | 0/1 | számított (aggregálás) |
| 6 | `entry_type3` | minta-jelző (időben állandó) | 0/1 | számított (aggregálás) |
| 7 | `entry_type4` | minta-jelző (időben állandó) | 0/1 | számított (aggregálás) |
| 8 | `conflict_years_elapsed` | konfliktus-leíró / kontroll | év | számított (aggregálás) |
| 9 | `ged_deaths_best` | **konfliktus-intenzitás / a hatókör alapja** | haláleset | **számított** (esemény → ország-év aggregálás) |
| 10 | `ged_deaths_cum` | konfliktus-történet / kontroll | haláleset | **számított** (kumulált összeg 1989-től) |
| 11 | `ged_deaths_civilians` | konfliktus-intenzitás | haláleset | **számított** (esemény → ország-év) |
| 12 | `ged_deaths_state_based` | konfliktus-intenzitás | haláleset | **számított** (esemény → ország-év) |
| 13 | `ged_deaths_onesided` | konfliktus-intenzitás | haláleset | **számított** (esemény → ország-év) |
| 14 | `refugees_stock` | **célváltozó-jelölt (állomány)** | fő | forrásérték (aggregálva) |
| 15 | `appl_total` | alternatív célváltozó | fő/év | forrásérték (szűrve, aggregálva) |
| 16 | `appl_G` | célváltozó-jelölt (bontás) | fő/év | forrásérték (szűrve, aggregálva) |
| 17 | `appl_U` | célváltozó-jelölt (bontás) | fő/év | forrásérték (szűrve, aggregálva) |
| 18 | `nisat_sa_usd_import` | **fő magyarázó változó** | folyó árfolyamos USD | **számított** (tükör-rekonstrukció) |
| 19 | `nisat_sa_usd_import_src` | mérési jelző | `mirror` / `none` | számított jelző |
| 20 | `nisat_sa_oecd` | magyarázó változó (beszállítói bontás) | folyó árfolyamos USD | számított (tükör + exportőr-csoport) |
| 21 | `nisat_sa_rus` | magyarázó változó (beszállítói bontás) | folyó árfolyamos USD | számított (tükör + exportőr-csoport) |
| 22 | `nisat_sa_chn` | magyarázó változó (beszállítói bontás) | folyó árfolyamos USD | számított (tükör + exportőr-csoport) |
| 23 | `nisat_sa_other` | magyarázó változó (beszállítói bontás) | folyó árfolyamos USD | számított (tükör + exportőr-csoport) |
| 24 | `sipri_tiv_import` | magyarázó változó | SIPRI TIV (millió, konstans) | **számított** (évesítés) |
| 25 | `sipri_tiv_cw` | magyarázó változó (fegyverkategória) | SIPRI TIV | számított (évesítés + kategorizálás) |
| 26 | `sipri_tiv_noncw` | magyarázó változó (fegyverkategória) | SIPRI TIV | számított (évesítés + kategorizálás) |
| 27 | `sipri_tiv_other` | magyarázó változó (fegyverkategória) | SIPRI TIV | számított (évesítés + kategorizálás) |
| 28 | `pop` | kontroll | fő | forrásérték |
| 29 | `gdppc` | kontroll | konstans 2015-es USD | forrásérték |
| 30 | `gdppc_lag1` | kontroll | konstans 2015-es USD | számított (naptári késleltetés) |
| 31 | `polity` | kontroll / lehetséges mediátor | −10 … +10 | forrásérték (kódtisztítással) |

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

    ### 1. `iso3`

**Szerep:** azonosító · **Mértékegység:** ISO 3166-1 alpha-3 · **Eredet:** származtatott (névből feloldva)

**Mi ez.** Az ország azonosítója. A panel **joinkulcsa** minden forrás felé.

**Forrás.** UCDP/PRIO ACD `location` → `src/country_iso.py`

**Hogyan jött ki.** A `location` nevet `.str.strip()` után a `to_iso3()` oldja fel. Nem a NISAT `Partner_Code`-ra és nem nyers névre joinolunk: a kód és a név mindkét irányban ütközik (Dél-Szudán két kóddal: `178` és `626`), és bármelyikre csoportosítva idősorok hasadnának ketté.

**Hiányzó érték.** nincs

**A panelben:** kitöltött **736 / 736** (100.0%) · értékek: `AFG` 16, `AGO` 16, `AZE` 16, `BDI` 16, `BFA` 16, `BGD` 16, `CAF` 16, `CIV` 16, `CMR` 16, `COD` 16, `COL` 16, `DZA` 16, `EGY` 16, `ERI` 16, `ETH` 16, `GIN` 16, `HTI` 16, `IDN` 16, `IND` 16, `IRN` 16, `IRQ` 16, `ISR` 16, `KEN` 16, `LBN` 16, `LBR` 16, `LBY` 16, `LKA` 16, `MLI` 16, `MMR` 16, `MOZ` 16, `NER` 16, `NGA` 16, `NPL` 16, `PAK` 16, `PHL` 16, `RUS` 16, `SDN` 16, `SOM` 16, `SSD` 16, `SYR` 16, `TCD` 16, `THA` 16, `TUR` 16, `UGA` 16, `UKR` 16, `YEM` 16 · a robusztussági panelben: igen

### 2. `country`

**Szerep:** megjelenítés · **Mértékegység:** szöveg · **Eredet:** forrásérték

**Mi ez.** Az ország neve, kizárólag olvashatóságra. Semmilyen join nem használja.

**Forrás.** UCDP/PRIO ACD `location` (a váz saját forrása)

**Hogyan jött ki.** Az `iso3`-ra eső utolsó UCDP-névalak.

**Hiányzó érték.** nincs

**A panelben:** kitöltött **736 / 736** (100.0%) · értékek: `Afghanistan` 16, `Angola` 16, `Azerbaijan` 16, `Burundi` 16, `Burkina Faso` 16, `Bangladesh` 16, `Central African Republic` 16, `Ivory Coast` 16, `Cameroon` 16, `DR Congo (Zaire)` 16, `Colombia` 16, `Algeria` 16, `Egypt` 16, `Eritrea` 16, `Ethiopia` 16, `Guinea` 16, `Haiti` 16, `Indonesia` 16, `India` 16, `Iran` 16, `Iraq` 16, `Israel` 16, `Kenya` 16, `Lebanon` 16, `Liberia` 16, `Libya` 16, `Sri Lanka` 16, `Mali` 16, `Myanmar (Burma)` 16, `Mozambique` 16, `Niger` 16, `Nigeria` 16, `Nepal` 16, `Pakistan` 16, `Philippines` 16, `Russia (Soviet Union)` 16, `Sudan` 16, `Somalia` 16, `South Sudan` 16, `Syria` 16, `Chad` 16, `Thailand` 16, `Turkey` 16, `Uganda` 16, `Ukraine` 16, `Yemen (North Yemen)` 16 · a robusztussági panelben: igen

### 3. `year`

**Szerep:** azonosító · **Mértékegység:** naptári év · **Eredet:** a váz konstrukciója

**Mi ez.** Naptári év, 2006–2021. Alsó korlát: a UNHCR kérelmi adat 2000-ben kezdődik; felső: a NISAT 2021-ben végződik.

**Forrás.** a váz konstrukciója

**Hogyan jött ki.** Minden vázországra **mind a 22 év** szerepel, hézag nélkül — a `shift()`-alapú késleltetés csak így nem romlik el.

**Hiányzó érték.** nincs

**A panelben:** kitöltött **736 / 736** (100.0%) · min 2 006 · medián 2 013.50 · max 2 021 · a robusztussági panelben: igen

### 4. `n_conflicts`

**Szerep:** konfliktus-leíró / lehetséges mediátor · **Mértékegység:** darab · **Eredet:** számított (aggregálás)

**Mi ez.** Az adott ország-évben **aktív** belső vagy internacionalizált belső konfliktusok száma.

**Forrás.** UCDP/PRIO ACD v26.1

**Hogyan jött ki.** `type_of_conflict ∈ (3, 4)` sorok `conflict_id`-jának distinct száma `iso3 × year`-re.

**Hiányzó érték.** **0**, nem `NaN`: a UCDP csak aktív konfliktus-évet listáz, tehát a „nincs sor” jelentett nulla (nyugalmi év).

**Amit tudni kell róla.** Elképzelhetően **a fegyverimport következménye is**, nem csak előzménye; ilyen változóra kontrollálni a hatás egy részét kiszűri (Wooldridge 6.3, 203. o.).

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 1 · max 5 · nulla **291** (39.5% a kitöltöttekből) · a robusztussági panelben: igen

### 5. `incompatibility_terr`

**Szerep:** konfliktus-leíró / lehetséges mediátor · **Mértékegység:** 0/1 · **Eredet:** számított (aggregálás)

**Mi ez.** 1, ha az adott ország-évben legalább egy aktív konfliktus tárgya **területi** követelés.

**Forrás.** UCDP/PRIO ACD `incompatibility`

**Hogyan jött ki.** 1, ha bármely aktív konfliktus `incompatibility`-je 1 (terület) vagy 3 (terület és kormány).

**Hiányzó érték.** **0**, ha `n_conflicts == 0`.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 0 · max 1 · nulla **465** (63.2% a kitöltöttekből) · a robusztussági panelben: igen

### 6. `entry_type3`

**Szerep:** minta-jelző (időben állandó) · **Mértékegység:** 0/1 · **Eredet:** számított (aggregálás)

**Mi ez.** 1, ha az országnak 2006–2021 között van legalább egy **belső** (3-as típusú) konfliktus-éve.

**Forrás.** UCDP/PRIO ACD `type_of_conflict`

**Hogyan jött ki.** Ország-szintű aggregálás a teljes ablakon. Országonként konstans.

**Hiányzó érték.** nincs

**Amit tudni kell róla.** A UCDP `location` nem azt mondja meg, hol folyik a harc, hanem hogy melyik állam kormánya a konfliktus elsődleges fele. Ezért kerül be az **USA** (`418`: USA vs al-Káida), noha a harcok Afganisztánban és Pakisztánban folytak. `entry_type3 == 0` szűréssel ez a négy ország kiesik.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 1 · max 1 · nulla **32** (4.3% a kitöltöttekből) · a robusztussági panelben: igen

### 7. `entry_type4`

**Szerep:** minta-jelző (időben állandó) · **Mértékegység:** 0/1 · **Eredet:** számított (aggregálás)

**Mi ez.** 1, ha az országnak van legalább egy **internacionalizált belső** (4-es típusú) konfliktus-éve.

**Forrás.** UCDP/PRIO ACD `type_of_conflict`

**Hogyan jött ki.** Mint az `entry_type3`. A kettő együtt három csoportra osztja a vázat; mindkettő 0 nem fordulhat elő.

**Hiányzó érték.** nincs

**Amit tudni kell róla.** A 4-es típusú konfliktus-**évek** továbbra is számítanak az `n_conflicts`-ba: Szíria 2013 vagy Ukrajna 2015 saját földön zajló, külföldi beavatkozással kísért belső háború.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 1 · max 1 · nulla **320** (43.5% a kitöltöttekből) · a robusztussági panelben: igen

### 8. `conflict_years_elapsed`

**Szerep:** konfliktus-leíró / kontroll · **Mértékegység:** év · **Eredet:** számított (aggregálás)

**Mi ez.** Hány olyan **korábbi** naptári év volt, amelyben az országban aktív 3-as vagy 4-es típusú konfliktus zajlott.

**Forrás.** UCDP/PRIO ACD v26.1, a **teljes** 1946-tól futó történet

**Hogyan jött ki.** Mehrl & Thurner (2020, 1180. o.) kontrollváltozója nyomán: „a variable indicating how many years of conflict have passed before a given observation… coded from the UCDP Armed Conflict Data”. Az ő egységük a konfliktus, ezért az ország-szintű megfelelő a korábbi aktív ország-évek száma. **Az ACD teljes történetén** számolva, nem 2000-től: az ablaknál elvágva minden régóta tartó háború nullára állna 2000-ben, és a változó az ablak műterméke lenne, nem a háború hosszának mérése.

**Hiányzó érték.** nincs (a nulla itt valódi: korábban nem volt aktív konfliktus)

**Amit tudni kell róla.** Értékkészlet a panelben 0–73 év. A legrégebben háborúzók 2021-ben: Mianmar 73, Izrael 67, India és a Fülöp-szigetek 61. Mint az `n_conflicts`, ez is **elképzelhetően a fegyverimport következménye is**, nem csak előzménye.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 18 · max 73 · nulla **21** (2.9% a kitöltöttekből) · a robusztussági panelben: igen

### 9. `ged_deaths_best`

**Szerep:** **konfliktus-intenzitás / a hatókör alapja** · **Mértékegység:** haláleset · **Eredet:** **számított** (esemény → ország-év aggregálás)

**Mi ez.** Az adott ország **területén** történt összes haláleset abban az évben (= `deaths_a + deaths_b + deaths_civilians + deaths_unknown`).

**Forrás.** UCDP GED v26.1, `GEDEvent_v26_1.csv`, `best` oszlop

**Hogyan jött ki.** A GED egysége az **esemény**: „an incident where armed force was used by an organized actor against another organized actor, or against civilians, resulting in at least 1 direct death at a specific location and a specific date”. A `country_id` pedig „the Gleditsch and Ward number of the country **in which the event takes place**” — ez az, ami az ACD-ből hiányzik (ott a `location` a kormány országa, nem a harc helyszíne). Aggregálás `iso3 × year`-re; a `where_prec == 7` (nemzetközi vizek/légtér) kiesik, mert nem rendelhető országterülethez.

**Hiányzó érték.** **0**: a GED 1989–2025 között fut, tehát a panel minden éve a fedésén belül van, és a „nincs esemény” megfigyelés, nem hézag.

**Amit tudni kell róla.** **Erre épül a hatókör.** Az ország akkor van a panelben, ha 2006–2021 között a területén ≥ 500 haláleset történt **és** legalább 3 évben volt ≥ 25. Ez vitte el az Egyesült Államokat: 3 038 haláleset amerikai földön, de 2 986 ebből a 2001. szeptember 11., tehát egyetlen érdemi éve van — miközben ugyanaz a konfliktus Afganisztánban 254 309, Irakban 94 400 halálesetet termelt.

Mivel a haláleset a célváltozó **meghatározója**, a rá épülő szűrés nem semleges: az estimand „az érdemi konfliktus-erőszakkal érintett államokon belüli hatás”. Ország-szinten, időben állandóan, fix hatás mellett védhető populációdefiníció — de definíció, és így kell hivatkozni rá.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 173.50 · max 129 516 · nulla **145** (19.7% a kitöltöttekből) · a robusztussági panelben: igen

### 10. `ged_deaths_cum`

**Szerep:** konfliktus-történet / kontroll · **Mértékegység:** haláleset · **Eredet:** **számított** (kumulált összeg 1989-től)

**Mi ez.** Az ország területén **1989 óta kumulálódott** halálozás, az adott évvel bezárólag.

**Forrás.** UCDP GED v26.1, a `best` oszlop kumulált összege

**Hogyan jött ki.** A kumulált összeg **teljes ország × év rácson** készül, 1989-től (a GED első éve), nem 2000-től: az ablaknál elvágva minden régóta tartó háború nullára állna 2000-ben, és a változó az ablak műterméke lenne — ugyanaz a logika, mint a `conflict_years_elapsed`-nél. A rács azért teljes, mert egy esemény nélküli év **továbbviszi** a futó összeget; nullával kitöltve a sorozat csökkenne, amit a `validate()` hibaként jelez.

**Hiányzó érték.** nincs (minden panelsorra definiált)

**Amit tudni kell róla.** Az adott év **beleszámít**. Szemléltetésül: Szíria 2000-ben 0, 2013-ra 134 556, 2021-re 405 919 — Burundi viszont már 43 023-ról indul 2000-ben, mert a kilencvenes évek polgárháborúja a kumulált összegben van.

A sorozat monoton nemcsökkenő, tehát ország-fix hatás mellett jórészt **trendet** visz be. A modellezési szakasznak érdemes ezt mérlegelnie, mielőtt év-dummykkal együtt használja.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 12 355 · max 405 919 · nulla **23** (3.1% a kitöltöttekből) · a robusztussági panelben: igen

### 11. `ged_deaths_civilians`

**Szerep:** konfliktus-intenzitás · **Mértékegység:** haláleset · **Eredet:** **számított** (esemény → ország-év)

**Mi ez.** Ebből a **civil** halálesetek száma.

**Forrás.** UCDP GED v26.1, `deaths_civilians`

**Hogyan jött ki.** Ugyanaz az aggregálás. A kódkönyv szerint állami és nem állami események esetén ez a harcok járulékos vesztesége, egyoldalú erőszaknál pedig a side_a által megölt civilek száma.

**Hiányzó érték.** **0**, mint a `ged_deaths_best`

**Amit tudni kell róla.** A kényszermigráció szempontjából ez a legközvetlenebb mechanizmus: az emberek a civilek elleni erőszak elől menekülnek, nem a csatavesztések elől.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 24 · max 23 660 · nulla **207** (28.1% a kitöltöttekből) · a robusztussági panelben: igen

### 12. `ged_deaths_state_based`

**Szerep:** konfliktus-intenzitás · **Mértékegység:** haláleset · **Eredet:** **számított** (esemény → ország-év)

**Mi ez.** A `type_of_violence == 1` események halálozása: állam vs. szervezett felkelők.

**Forrás.** UCDP GED v26.1, `type_of_violence == 1`

**Hogyan jött ki.** Ugyanaz az aggregálás, erőszaktípusra szűrve.

**Hiányzó érték.** **0**, mint a `ged_deaths_best`

**Amit tudni kell róla.** **Ez Mehrl & Thurner célváltozója** (harci halálozás), amit eddig nem tudtunk előállítani — ők a UCDP Battle-Related Deaths adatát használták, ami nincs a projektben, de a GED állami erőszak-halálozása ugyanazt a fogalmat méri ország-év szinten.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 65 · max 124 553 · nulla **221** (30.0% a kitöltöttekből) · a robusztussági panelben: igen

### 13. `ged_deaths_onesided`

**Szerep:** konfliktus-intenzitás · **Mértékegység:** haláleset · **Eredet:** **számított** (esemény → ország-év)

**Mi ez.** A `type_of_violence == 3` események halálozása: **civilek elleni egyoldalú erőszak**.

**Forrás.** UCDP GED v26.1, `type_of_violence == 3`

**Hogyan jött ki.** Ugyanaz az aggregálás, erőszaktípusra szűrve.

**Hiányzó érték.** **0**, mint a `ged_deaths_best`

**Amit tudni kell róla.** **Ez fogja meg azt, amit a harci halálozás elvét.** Mianmarnak az ACD szerint egyetlen „háborús” éve sincs (`intensity_level == 2` soha), mégis 2017-ben 1 864 egyoldalú haláleset történt, és a menekültállomány 479 ezerről 1 157 ezerre ugrott.

A `ged_deaths_state_based` és a `ged_deaths_onesided` nem adja ki a teljes összeget: a maradék a nem állami konfliktus (`type_of_violence == 2`), amit szándékosan nem kényszerítettem egyik kategóriába sem.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 9 · max 5 104 · nulla **250** (34.0% a kitöltöttekből) · a robusztussági panelben: igen

### 14. `refugees_stock`

**Szerep:** **célváltozó-jelölt (állomány)** · **Mértékegység:** fő · **Eredet:** forrásérték (aggregálva)

**Mi ez.** Az adott országból származó menekültek **világszerte mért, év végi állománya**. Állomány, nem flow — és a panel szándékosan **nem** származtat belőle flow-t.

**Forrás.** UNHCR `persons_of_concern.csv`, `Refugees` oszlop

**Hogyan jött ki.** A fájl bilaterális (származási × befogadó ország × év); a `Refugees` oszlopot `Country of Origin ISO × Year`-re összegezzük (Szíria 2012: 82 befogadó országsor → 729 011).

**Hiányzó érték.** **`NaN`**, nem 0: ha nincs sor, az állomány nem megfigyelt.

**Amit tudni kell róla.** **Miért nincs belőle származtatott flow.** Az azonosság `stock[t] − stock[t−1] = beáramlás − (hazatérés + áttelepítés + honosítás + halál + státuszmegszűnés + átkategorizálás)` egy egyenlet két ismeretlennel: a differencia a **nettó** változást azonosítja, a bruttó kiáramlást nem, és a nullára csonkítás sem hozza vissza. A döntő eset Irak: az állomány 2012–2015 között minden évben csökkent (hazatérés Szíriából), tehát egy csonkított differencia **nullát mondana 2014-re**, az IS-offenzíva évére, amikor 91 939 iraki adott be menedékkérelmet.

**Amire viszont jó.** Legitim állományváltozó: 2006–2021 teljes fedéssel, és — az `appl_total`-lal szemben — a *prima facie* csoportos elismerést is tartalmazza, azaz a szíriai és dél-szudáni tömeges elmenekülést. Ha a specifikáció differenciálni akarja, megteheti, de akkor a nettó/bruttó megkülönböztetés a modell terhére megy.

Az `IDPs` (belső menekültek) és az `Asylum-seekers` oszlop **nincs** benne.

**A panelben:** kitöltött **731 / 736** (99.3%) · min 0 · medián 26 304 · max 6 848 865 · nulla **1** (0.1% a kitöltöttekből) · a robusztussági panelben: igen

### 15. `appl_total`

**Szerep:** alternatív célváltozó · **Mértékegység:** fő/év · **Eredet:** forrásérték (szűrve, aggregálva)

**Mi ez.** Az adott országból származó személyek által **első fokon beadott új menedékkérelmek** száma, minden eljárástípusra összegezve.

**Forrás.** UNHCR `asylum_applications.csv`, `Applied` oszlop

**Hogyan jött ki.** Szűrés: `App_pc == 'P'` (személy, nem ügy — az ügy családot jelent), `Application type == 'N'` (új, nem fellebbezés/ismételt), `Decision level == 'FI'` (első fok). 125 071 sorból 57 226 marad, 20,6 M fő. Aggregálás `Country of Origin × Year`-re.

**Hiányzó érték.** **0** a fedett években (a fogadó államok jelentik, tehát a sor hiánya jelentett nulla) — de **`NaN` 2000–2005-re**, mert ott a szűrő egyetlen sort sem ad.

**Amit tudni kell róla.** **A sorozat 2006-ban kezdődik, nem 2000-ben.** A UNHCR 2006-ban megváltoztatta az `Application type` kódolását: a `'V'` kód csak 2000–2005-ben, az `'N'` csak 2006-tól létezik. Nullát írni 2000–2005-re 372 hamis nulla lett volna. A `'V'`-kódos sorok **nem** fűzhetők hozzá: a `V` a típus szerinti bontás hiányát jelöli, tehát új kérelmeket, fellebbezéseket és ismételt kérelmeket mos össze. Előnye a `refugee_flow`-val szemben, hogy **valódi flow**: a UNHCR maga is flow-figuraként osztályozza, nemnegatív konstrukció szerint, differencia és csonkítás nélkül.

**A korlátja az állomány tükörképe.** Az asylum-rendszerbe való belépést számolja, tehát **nem látja a *prima facie* csoportos elismerést** — azt a módot, ahogy a szíriai és dél-szudáni tömeges elmenekülést regisztrálták. Szíria 2013: az állomány 1 739 312-vel emelkedett, miközben 46 944 kérelem érkezett; Dél-Szudán 2014: +501 738 vs. 1 770. A két mérték szintben csak 0,39-re korrelál — nem ugyanazt mérik.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 4 694.50 · max 167 083 · nulla **6** (0.8% a kitöltöttekből) · a robusztussági panelben: igen

### 16. `appl_G`

**Szerep:** célváltozó-jelölt (bontás) · **Mértékegység:** fő/év · **Eredet:** forrásérték (szűrve, aggregálva)

**Mi ez.** Ebből az **állami** eljárásban (`Procedure Type == 'G'`) beadott kérelmek.

**Forrás.** ugyanaz

**Hogyan jött ki.** ugyanaz a szűrt részminta, `G`-re szűrve

**Hiányzó érték.** mint az `appl_total`

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 3 426 · max 135 050 · nulla **6** (0.8% a kitöltöttekből) · a robusztussági panelben: igen

### 17. `appl_U`

**Szerep:** célváltozó-jelölt (bontás) · **Mértékegység:** fő/év · **Eredet:** forrásérték (szűrve, aggregálva)

**Mi ez.** Ebből az **UNHCR mandátum-RSD** eljárásban (`'U'`) beadott kérelmek.

**Forrás.** ugyanaz

**Hogyan jött ki.** ugyanaz a szűrt részminta, `U`-ra szűrve

**Hiányzó érték.** mint az `appl_total`

**Amit tudni kell róla.** `appl_total − appl_G − appl_U` pontosan a `J` (vegyes eljárás) összege, és nemnegatív — azonosságként ellenőrizve. A `J` külön kolonnaként nem kell (811 forrássor).

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 146.50 · max 80 272 · nulla **88** (12.0% a kitöltöttekből) · a robusztussági panelben: igen

### 18. `nisat_sa_usd_import`

**Szerep:** **fő magyarázó változó** · **Mértékegység:** folyó árfolyamos USD · **Eredet:** **számított** (tükör-rekonstrukció)

**Mi ez.** Az országba irányuló **kézifegyver-import** értéke, az **exportőrök** jelentéseiből rekonstruálva (tükör-mérés).

**Forrás.** NISAT `nisat_clean.csv.gz`, `Value` oszlop

**Hogyan jött ki.** `Σ_j Value(reporter=j, partner=i, ImportOrExport='Export', t)`. Szűrők: `AuthOrDel == 'Del'` (szállítás, nem engedélyezés), `SmallArmsOnly == 'Yes'`, és `Data_Source` tartalmazza a `Comtrade`-et (substring-illesztés, mert a tényleges érték `'© Comtrade'`). Kizárva: feloldatlan exportőr (EU-aggregátum, mert duplán számolna) és `reporter == partner` (re-export).

**Hiányzó érték.** **`NaN`**, nem 0, ha egyetlen exportőr sem jelentett oda abban az évben — lásd `nisat_sa_usd_import_src`.

**Amit tudni kell róla.** **Miért tükör.** A NISAT importadat szisztematikusan pont a vizsgált országoknál hiányzik, mert a konfliktusban álló állam nem küld vámstatisztikát: Iraknak és Szomáliának **nulla** saját importjelentési éve van, tükörből viszont 21 és 13. Saját jelentésre építve a minta a magyarázó és a célváltozó közös meghatározójára (államkapacitás) szelektálna.

**Miért nincs pótolva saját jelentéssel.** Akkor a mérés rendszere ország-évenként váltakozna, és éppen államkapacitás szerint — a `mirror`→`own` váltás a fix hatású becslésben importváltozásként jelenne meg, miközben csak a mérés módja változott.

**Miért csak Comtrade.** A NISAT 2017 októberében leállt a frissítéssel; a nemzeti jelentések, UNROCA, ATT és EU konszolidált jelentések 2017 után teljesen eltűnnek. Minden forrást poololva a mérés szerkezete 2017/18-nál megváltozna, és nem egyenletesen, tehát az év-fix hatás nem korrigálná.

**Nominális, folyó árfolyamos USD.** Deflálni nem az adatelőkészítés feladata: közös évi deflátor tiszta log-specifikációban additív évhatás, tehát az év-dummykkal kollineáris és felszívódik — szintben, arányban vagy `log(1+x)` alakban viszont nem.

**A panelben:** kitöltött **686 / 736** (93.2%) · min 1 · medián 2 295 434 · max 204 900 475 · a robusztussági panelben: igen

### 19. `nisat_sa_usd_import_src`

**Szerep:** mérési jelző · **Mértékegység:** `mirror` / `none` · **Eredet:** számított jelző

**Mi ez.** Honnan van a NISAT-érték: `mirror` = legalább egy exportőr jelentett oda számszerű értéket; `none` = egyik sem.

**Forrás.** számított

**Hogyan jött ki.** A tükör-aggregálás melléktermeke.

**Hiányzó érték.** nincs (mindig kitöltött)

**Amit tudni kell róla.** A `none` **nem** azt jelenti, hogy nem volt fegyverimport, hanem hogy nem jelentették — és a nem-jelentés rendszeresen az államkapacitással és a szankciós státusszal jár együtt, tehát épp a célváltozó meghatározóival. A megoszlás ezt meg is mutatja: Eritrea, Dél-Szudán, Sierra Leone, Szomália, Burundi vezeti a listát. A `0` vs. `NaN` kérdést a modellezési szakasz dönti el; az adatelőkészítés a jelzőt adja.

**A panelben:** kitöltött **736 / 736** (100.0%) · értékek: `mirror` 686, `none` 50 · a robusztussági panelben: igen

### 20. `nisat_sa_oecd`

**Szerep:** magyarázó változó (beszállítói bontás) · **Mértékegység:** folyó árfolyamos USD · **Eredet:** számított (tükör + exportőr-csoport)

**Mi ez.** A tükör-importból az **OECD-tagországokból** érkező rész.

**Forrás.** NISAT `Reporter_Name` → `iso3`

**Hogyan jött ki.** A tükör-aggregálás során megtartjuk az exportőrt. A tagság **fix 2021-es** lista (38 tag).

**Hiányzó érték.** `NaN`, ha `_src == 'none'`; egyébként **0** valódi nulla (a négy alváltozó egy megfigyelt ország-éven belül felosztja az összeget).

**Amit tudni kell róla.** A tagság a panel ablakán belül változik (Kolumbia 2020, Costa Rica 2021); időben változó osztályozó mellett a bontás olyan okból mozdulna el, aminek a fegyverkereskedelemhez semmi köze.

**A panelben:** kitöltött **686 / 736** (93.2%) · min 0 · medián 1 495 691.50 · max 190 453 133 · nulla **41** (6.0% a kitöltöttekből) · a robusztussági panelben: igen

### 21. `nisat_sa_rus`

**Szerep:** magyarázó változó (beszállítói bontás) · **Mértékegység:** folyó árfolyamos USD · **Eredet:** számított (tükör + exportőr-csoport)

**Mi ez.** A tükör-importból az **oroszországi** rész.

**Forrás.** NISAT `Reporter_Name` → `iso3 == 'RUS'`

**Hogyan jött ki.** mint az `nisat_sa_oecd`

**Hiányzó érték.** mint az `nisat_sa_oecd`

**A panelben:** kitöltött **686 / 736** (93.2%) · min 0 · medián 0 · max 10 332 500 · nulla **579** (84.4% a kitöltöttekből) · a robusztussági panelben: igen

### 22. `nisat_sa_chn`

**Szerep:** magyarázó változó (beszállítói bontás) · **Mértékegység:** folyó árfolyamos USD · **Eredet:** számított (tükör + exportőr-csoport)

**Mi ez.** A tükör-importból a **kínai** rész.

**Forrás.** NISAT `Reporter_Name` → `iso3 == 'CHN'`

**Hogyan jött ki.** mint az `nisat_sa_oecd`

**Hiányzó érték.** mint az `nisat_sa_oecd`

**A panelben:** kitöltött **686 / 736** (93.2%) · min 0 · medián 0 · max 624 135 · nulla **530** (77.3% a kitöltöttekből) · a robusztussági panelben: igen

### 23. `nisat_sa_other`

**Szerep:** magyarázó változó (beszállítói bontás) · **Mértékegység:** folyó árfolyamos USD · **Eredet:** számított (tükör + exportőr-csoport)

**Mi ez.** A tükör-importból minden más exportőr.

**Forrás.** NISAT `Reporter_Name` → `iso3`

**Hogyan jött ki.** mint az `nisat_sa_oecd`

**Hiányzó érték.** mint az `nisat_sa_oecd`

**Amit tudni kell róla.** A négy alváltozó összege **pontosan** kiadja a `nisat_sa_usd_import`-ot (azonosságként ellenőrizve).

**A panelben:** kitöltött **686 / 736** (93.2%) · min 0 · medián 137 705 · max 79 912 134 · nulla **136** (19.8% a kitöltöttekből) · a robusztussági panelben: igen

### 24. `sipri_tiv_import`

**Szerep:** magyarázó változó · **Mértékegység:** SIPRI TIV (millió, konstans) · **Eredet:** **számított** (évesítés)

**Mi ez.** Az országba **leszállított nagy konvencionális fegyverzet** évesített trend-indikátor-értéke.

**Forrás.** SIPRI trade register, `SIPRI TIV of delivered weapons`

**Hogyan jött ki.** A register deal-szintű, és a TIV a **teljes szállítási periódusra** szól. A `Year(s) of delivery` pontosvesszővel tagolt explicit évlista (`1979; 1980; 1981`) — **nem** intervallum, ahogy a feladatkiírás írta. A TIV-et **egyenletesen** osztjuk szét a megadott évek között, majd `recipient × year`-re összegezzük.

**Hiányzó érték.** **0**: a register azonosított ügyletek nyilvántartása, tehát a hiány = nincs azonosított szállítás. **Feltevés, nem tény.**

**Amit tudni kell róla.** A szétosztás **mechanikus soros korrelációt** visz a magyarázó változóba: egy ügylet TIV-je több egymást követő évben jelenik meg, a leghosszabb 42 évre. Ez a sztenderd hibákat érinti — a klaszterezésről a modellezési szakasz dönt. Kiestek: nem állami recipiensek (`*`), nemzetközi szervezetek (`**`), feloszlott államok, Koszovó, Észak-Ciprus.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 24.30 · max 5 418.17 · nulla **167** (22.7% a kitöltöttekből) · a robusztussági panelben: igen

### 25. `sipri_tiv_cw`

**Szerep:** magyarázó változó (fegyverkategória) · **Mértékegység:** SIPRI TIV · **Eredet:** számított (évesítés + kategorizálás)

**Mi ez.** Ebből a **polgárháborúban használható** fegyverzet: repülőgép, páncélozott jármű, tüzérség, rakéta.

**Forrás.** SIPRI `Weapon description` (210 különböző szöveg)

**Hogyan jött ki.** Rendezett szabálysorozat Pamp et al. (2018) / Mehrl & Thurner (2020) kategóriái nyomán. Kulcs ötlet: **az angol összetett szó feje az utolsó szó**, ezért az alkatrész/szenzor-jelleget a fej dönti el — `aircraft engine` motor, `combat aircraft radar` radar, de `ground surveillance aircraft` repülőgép.

**Hiányzó érték.** **0**, mint a `sipri_tiv_import`

**Amit tudni kell róla.** **Ez nem instrumentum.** Az irodalomban a nem-polgárháborús szállítások instrumentumként szolgálnak a polgárháborúsokra, de hogy itt teljesül-e a kizárási megkötés, az azonosítási állítás (Wooldridge 15. fejezet), nem adatelőkészítési tény.

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 17.62 · max 3 451.41 · nulla **182** (24.7% a kitöltöttekből) · a robusztussági panelben: igen

### 26. `sipri_tiv_noncw`

**Szerep:** magyarázó változó (fegyverkategória) · **Mértékegység:** SIPRI TIV · **Eredet:** számított (évesítés + kategorizálás)

**Mi ez.** Ebből a polgárháborúban **nem** használható: légvédelmi rendszer, tengeralattjáró-elleni fegyver, műhold, hadihajó.

**Forrás.** ugyanaz

**Hogyan jött ki.** ugyanaz a szabálysorozat

**Hiányzó érték.** **0**

**Amit tudni kell róla.** Határesetek, szándékosan dokumentálva: az anti-ship rakéta `cw` (a „missiles” kategóriába tartozik), a torpedó és a hajóágyú `other` (naval weapons), az anti-submarine szonár `other` (szenzor), az `aircraft carrier` `noncw` (hajó), a MANPADS `noncw` (légvédelmi rendszer).

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 0 · max 1 770.50 · nulla **482** (65.5% a kitöltöttekből) · a robusztussági panelben: igen

### 27. `sipri_tiv_other`

**Szerep:** magyarázó változó (fegyverkategória) · **Mértékegység:** SIPRI TIV · **Eredet:** számított (évesítés + kategorizálás)

**Mi ez.** Ami a két csoportba nem sorolható: motorok, szenzorok, lövegtornyok, alvázak, naval weapons.

**Forrás.** ugyanaz

**Hogyan jött ki.** a maradék — **nincs** egyik csoportba erőszakolva

**Hiányzó érték.** **0**

**Amit tudni kell róla.** A hármas összege pontosan kiadja a `sipri_tiv_import`-ot (azonosságként ellenőrizve).

**A panelben:** kitöltött **736 / 736** (100.0%) · min 0 · medián 0 · max 281.60 · nulla **486** (66.0% a kitöltöttekből) · a robusztussági panelben: igen

### 28. `pop`

**Szerep:** kontroll · **Mértékegység:** fő · **Eredet:** forrásérték

**Mi ez.** Teljes népesség.

**Forrás.** World Bank WDI `SP.POP.TOTL`

**Hogyan jött ki.** Wide formátumú fájl (fejléc az 5. sorban), hosszúra melt-elve. A kulcs a `Country Code`, ami **már ISO3** — névharmonizáció nem kell. Az aggregátum-sorokat (`WLD`, `EMU`, income-csoportok) a `Metadata_Country_*.csv` **üres `Region`** oszlopa alapján szűrjük ki.

**Hiányzó érték.** `NaN` — nincs imputálás, nincs interpoláció.

**Amit tudni kell róla.** Dél-Szudánra a WDI visszamenőleg a területre is kiszámolja, ezért a 2000–2010-es sorokon a kitöltöttség **megtévesztő** (az állam 2011-ben jött létre).

**A panelben:** kitöltött **736 / 736** (100.0%) · min 2 703 502 · medián 28 705 259 · max 1 414 203 896 · a robusztussági panelben: igen

### 29. `gdppc`

**Szerep:** kontroll · **Mértékegység:** konstans 2015-es USD · **Eredet:** forrásérték

**Mi ez.** Egy főre jutó GDP.

**Forrás.** World Bank WDI `NY.GDP.PCAP.KD`

**Hogyan jött ki.** mint a `pop`

**Hiányzó érték.** `NaN` — nincs imputálás.

**Amit tudni kell róla.** Már **reálérték** (konstans 2015-es USD), tehát nem deflálunk rajta.

**A panelben:** kitöltött **715 / 736** (97.1%) · min 252.58 · medián 1 416.75 · max 40 788.24 · a robusztussági panelben: igen

### 30. `gdppc_lag1`

**Szerep:** kontroll · **Mértékegység:** konstans 2015-es USD · **Eredet:** számított (naptári késleltetés)

**Mi ez.** A `gdppc` **egy évvel késleltetve**, Mehrl & Thurner (2020) nyomán.

**Forrás.** ugyanaz a WDI-fájl

**Hogyan jött ki.** A **teljes WDI naptári sorozatból**, `iso3 × (year−1)` kulccsal összejoinolva — nem a panelen `shift()`-tel. Naptári összevetéssel ellenőrizve.

**Hiányzó érték.** `NaN`, ha a WDI-ben nincs `t−1` érték.

**Amit tudni kell róla.** **A késleltetés indoka időzítés, nem endogenitás-kezelés.** Így a kontroll a célváltozó előtt realizálódik. Attól, hogy egy változót késleltetünk, **nem lesz exogén**: ha a hibatag és a magyarázó változó későbbi értékei között visszacsatolás van, a szigorú exogenitás a késleltetés ellenére is sérül (Wooldridge 14.1, 488. o.).

**A panelben:** kitöltött **717 / 736** (97.4%) · min 250.88 · medián 1 411.69 · max 39 322.04 · a robusztussági panelben: igen

### 31. `polity`

**Szerep:** kontroll / lehetséges mediátor · **Mértékegység:** −10 … +10 · **Eredet:** forrásérték (kódtisztítással)

**Mi ez.** Revised Combined Polity Score: a rendszer autokrácia–demokrácia skálán elfoglalt helye.

**Forrás.** `POLITY5_PRC_WIDEF.csv`, `POLITY5_PRC_POLITY2` indikátor

**Hogyan jött ki.** SDMX wide formátum (egy sor = ország × indikátor, az évek oszlopnevek), hosszúra melt-elve. A `REF_AREA` **ISO3**. A 14 indikátorból a `POLITY2` kell, nem a `POLITY`: a POLITY2 a −66 / −77 / −88 kódokat (megszállás, interregnum, átmenet) már feloldja.

**Hiányzó érték.** `NaN` — **nem** hordozzuk át az utolsó értéket, és nem interpolálunk.

**Amit tudni kell róla.** **Két erős megkötés.** (1) Az évoszlopok 2020-ig futnak, de 2019-re és 2020-ra **egyetlen** ország (`USA`) van kitöltve; 2018-ig 164. A `polity` tehát tartalmilag **2018-ban végződik**. (2) **DR Kongó teljesen kimarad** a fájl `REF_AREA` oszlopából. Emellett elképzelhetően a fegyverimport következménye is, nem csak előzménye.

**A panelben:** kitöltött **560 / 736** (76.1%) · min -9 · medián 4 · max 9 · nulla **50** (8.9% a kitöltöttekből) · negatív 190 · a robusztussági panelben: igen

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
       a `refugees_stock` (állomány, 2006–2021, *prima facie* menekültekkel) és az
       `appl_total` (valódi flow, 2006-tól, csak asylum-rendszerbe belépők). A
       kettő szintben 0,39-re korrelál.
    2. **`appl_*`** — a sorozat **2006-ban kezdődik** (UNHCR kódváltás), 2000–2005
       `NaN`.
    3. **`polity`** — tartalmilag **2018-ban végződik**, és DR Kongó teljesen
       kimarad.
    4. **`nisat_sa_*`** — 50 ország-évre
       (`_src == 'none'`) `NaN`, és ezek nem véletlenszerűen szóródnak, hanem
       alacsony államkapacitású országokban.
    