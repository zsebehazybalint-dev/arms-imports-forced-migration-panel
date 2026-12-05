# Nyers adatok — mi van benne, és honnan jön

**A futtatáshoz szükséges összes adat benne van ebben a mappában**, a repó
klónozása után a notebookok azonnal indíthatók. Ez a dokumentum azt rögzíti,
hogy melyik fájl honnan származik, és hova kell tenni, ha valaki frissíteni
vagy újratölteni akarja.

Egyetlen fájl nem a letöltött eredeti: a **UCDP GED** (lásd lentebb).

## Könyvtárszerkezet

A kód **pontosan ezeket a neveket** keresi (`src/build_panel.py` `RAW` alatt);
hiányzó fájl esetén azonnal, a feldolgozás előtt elhasal.

```
data/raw/
├── GDP per capita (constant 2015 US$)/
│   ├── API_NY.GDP.PCAP.KD_DS2_en_csv_v2_256881.csv
│   └── Metadata_Country_API_NY.GDP.PCAP.KD_DS2_en_csv_v2_256881.csv
├── Official exchange rate (LCU per US$, period average)/
│   ├── API_PA.NUS.FCRF_DS2_en_csv_v2_256813.csv
│   └── Metadata_Country_API_PA.NUS.FCRF_DS2_en_csv_v2_256813.csv
├── Population, total/
│   ├── API_SP.POP.TOTL_DS2_en_csv_v2_257210.csv
│   └── Metadata_Country_API_SP.POP.TOTL_DS2_en_csv_v2_257210.csv
├── POLITY5_PRC_WIDEF.csv
├── Sipri/
│   └── trade-register.csv
├── UCDP Georeferenced Event Dataset/
│   └── GEDEvent_v26_1_slim.csv.gz        <- kivonat, nem az eredeti export
├── UCDP PRIO Armed Conflict Dataset/
│   └── UcdpPrioConflict_v26_1.csv
├── UN International Migrant Stock/
│   └── undesa_pd_2020_ims_stock_by_sex_destination_and_origin.xlsx
├── UNHCR_RefugeeDataFinder/
│   ├── asylum_applications.csv
│   └── persons_of_concern.csv
└── NISAT/
    ├── nisat_clean.csv.gz
    └── PROFILE.md                        (az adatprofil, generált)
```

## Letöltési helyek

### UCDP — konfliktus és erőszak

| Fájl | Letöltés |
|---|---|
| `UCDP PRIO Armed Conflict Dataset/UcdpPrioConflict_v26_1.csv` | [ucdp-prio-acd-261-csv.zip](https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip) |
| `UCDP Georeferenced Event Dataset/GEDEvent_v26_1.csv` | [ged261-csv.zip](https://ucdp.uu.se/downloads/ged/ged261-csv.zip) |

Gyűjtőoldal: <https://ucdp.uu.se/downloads/>. Mindkettő ZIP; csomagolás után a
CSV-t a fenti útvonalra kell tenni. A `type_of_conflict` 3-as és 4-es
(belső, illetve internacionalizált belső) konfliktusokat az ACD-ből, az
erőszak-intenzitást a GED-ből vesszük.

#### A GED-kivonatról

A GED teljes exportja **274 MB** — a GitHub 100 MB-os fájllimitje fölött, és
szinte teljes egészében olyan szabadszöveges forrásmezőkből áll, amelyeket a
panel nem olvas. A repó ezért a `build_ged()` által **tényleg használt hat
oszlop** gzippelt projekcióját viszi:

```
year, type_of_violence, country, best, deaths_civilians, where_prec
```

Mind a **417 968 esemény-sor** megmarad, tehát a `panel_build_ledger.md` minden
esemény- és haláleset-száma azonos a két fájllal. Aki a teljes exportot
használná, egyszerűen bemásolja `GEDEvent_v26_1.csv` néven ugyanabba a mappába:
a `src/build_panel.py` azt részesíti előnyben, és a `.gitignore` nem engedi be a
verziókövetésbe. A kivonat újragyártása a teljes fájlból:

```bash
python src/make_ged_slim.py
```

### UNHCR Refugee Data Finder — célváltozók

Letöltőfelület: <https://www.unhcr.org/refugee-statistics/download/>

| Fájl | Mit kell kérni |
|---|---|
| `UNHCR_RefugeeDataFinder/asylum_applications.csv` | **Asylum applications**, minden származási és menedéket adó ország, minden év, CSV |
| `UNHCR_RefugeeDataFinder/persons_of_concern.csv` | **Persons of concern** (év végi állomány), minden ország, minden év, CSV |

A letöltés egy ZIP, amiben a fenti CSV mellett `footnotes_*.csv` és
`metadata_*.txt` is van; a kód csak a két CSV-t használja (a többi ki van
zárva a `.gitignore`-ban). A repóban lévő példány kinyerési dátuma
**2026-12-03**. A menedékkérelmi szűrő (`App_pc == 'P'`, `Application type ==
'N'`, `Decision level == 'FI'`) már a kódban fut, nem a letöltőfelületen.

### UN DESA — International Migrant Stock 2020

Gyűjtőoldal: <https://www.un.org/development/desa/pd/content/international-migrant-stock>

Közvetlen fájl:
[undesa_pd_2020_ims_stock_by_sex_destination_and_origin.xlsx](https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/undesa_pd_2020_ims_stock_by_sex_destination_and_origin.xlsx)

Szándékosan a **2020-as** kiadás, nem a 2024-es: a 4.1-es kvadráns-ábrák
migrációs referenciaéve 2020, és így vethető össze a két fegyverfogalom. A
bilaterális mátrix a `Table 1` lapon van, a valódi oszlopfejek a 10. sorban.

### SIPRI Arms Transfers Database — nehézfegyverzet (TIV)

Adatbázis: <https://armstransfers.sipri.org> · módszertan:
<https://www.sipri.org/databases/armstransfers/sources-and-methods>

A `Sipri/trade-register.csv` a **trade register** export, ezekkel a
beállításokkal (a fájl első 11 header-sora visszaigazolja):

- *Transfers of major conventional arms*, **from All countries to All countries**
- *Deals with deliveries made for the year range*: `Not specified` — `Not specified` (azaz nincs év-szűkítés; az ablakot a kód vágja)
- CSV export

A repóban lévő példány generálási dátuma **2026-11-07**. A fájl `cp1252`
kódolású, és 11 header-sor előzi meg a táblát — a kód így is olvassa.

### World Bank — World Development Indicators (kontrollváltozók)

| Fájl | Indikátor | Letöltés |
|---|---|---|
| `Population, total/API_SP.POP.TOTL_*.csv` | `SP.POP.TOTL` | [CSV](https://api.worldbank.org/v2/en/indicator/SP.POP.TOTL?downloadformat=csv) · [oldal](https://data.worldbank.org/indicator/SP.POP.TOTL) |
| `GDP per capita (constant 2015 US$)/API_NY.GDP.PCAP.KD_*.csv` | `NY.GDP.PCAP.KD` | [CSV](https://api.worldbank.org/v2/en/indicator/NY.GDP.PCAP.KD?downloadformat=csv) · [oldal](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD) |
| `Official exchange rate (LCU per US$, period average)/API_PA.NUS.FCRF_*.csv` | `PA.NUS.FCRF` | [CSV](https://api.worldbank.org/v2/en/indicator/PA.NUS.FCRF?downloadformat=csv) · [oldal](https://data.worldbank.org/indicator/PA.NUS.FCRF) |

Mindhárom letöltés ZIP, benne egy `API_*.csv` (4 header-sorral) és két
`Metadata_*.csv`. A kód az `API_*.csv`-t **és** a `Metadata_Country_*.csv`-t
olvassa: utóbbiból derül ki, mely sorok régió-aggregátumok (üres `Region`), és
ezek kiesnek (`read_wdi(..., drop_aggregates=True)`). A `Metadata_Indicator_*.csv`
nem kell. **A fájlnév végén lévő
verziószám (`_v2_256881` stb.) letöltésenként változhat** — ha más számot kapsz,
vagy nevezd át a fenti névre, vagy írd át a `src/build_panel.py`
`read_wdi(...)` hívásait (`main()` és a notebook 5. szakasza).

Az árfolyamtábla csak a robusztussági panelhez (R4) és a NISAT-kvadráns-ábrához
kell, a nem-USD értékek átváltásához.

### Polity5 — `polity` mediátorváltozó

A repóban lévő fájl nem a Center for Systemic Peace saját Excel-kiadása, hanem a
**World Bank Data360** SDMX-CSV exportja (ezért a `FREQ` / `REF_AREA` /
`INDICATOR` oszlopszerkezet és az 1776-tól futó évoszlopok):

- Adatlap és letöltés: <https://data360.worldbank.org/en/dataset/POLITY5_PRC>
- Eredeti forrás: Center for Systemic Peace, <https://www.systemicpeace.org/inscrdata.html>

A kód a `POLITY5_PRC_POLITY2` indikátort használja, és a `-66` / `-77` / `-88`
különkódokat `NaN`-ra teszi. **Figyelem:** a fájl évoszlopai 2020-ig futnak, de
a Polity5 tartalmilag 2018-ban végződik — 2019–2020-ra csak az USA van kitöltve.

### NISAT — kézifegyver-import (`nisat_sa_usd_import`)

- Forrás: [NISAT Researcher's Database](https://nisat.prio.org/Trade-Database/Researchers-Database/) (PRIO — Peace Research Institute Oslo)
- Backend, amiből a gyűjtés ment: <https://nisatapps.prio.org/Results_SQL.aspx>

A `NISAT/nisat_clean.csv.gz` **nem egy letölthető kiadás**, hanem a projekt saját
adatgyűjtésének kimenete: **1 529 322 rekord**, 25 oszlop, 206 jelentő ország,
1962–2021, 26 pénznem. A NISAT nyilvános felülete egy ASP.NET-varázsló, amely
nem ad bulk exportot és rekord-azonosítót sem, a nyers CSV-dump pedig törött
sorokat tartalmaz — ezért a gyűjtés és a javítás egy külön projektben készült:

| Lépés | Szkript (a NISAT-projektben) |
|---|---|
| ország-szintű bulk letöltés a `Results_SQL.aspx` végpontról | `scrape_nisat.py` |
| a törött CSV-sorok javítása | `code/nisat_repair.py` |
| adatprofil (a mellékelt `PROFILE.md`) | `code/profile_nisat.py` |

A kész fájl itt, a repóban van; a mellékelt **`PROFILE.md`** a teljes adatprofil
(oszloponkénti kitöltöttség, pénznemek, duplikátumok, fiskális évek, forrásonkénti
megoszlás) — a notebookok és a `panel_build_ledger.md` erre hivatkoznak.

Ha a fájl máshol van (pl. a `../NISAT/derived/` könyvtárban, ahol eredetileg
készült), a `src/build_panel.py` oda is elnéz: a repón belüli példány az első,
a szülőkönyvtárban lévő a tartalék.

## Licencek

A repó az adatokat kutatási-reprodukálhatósági célból, változatlan formában
(a GED kivételével, ahol oszlop-projekció) tartalmazza. A felhasználás a fenti
szolgáltatók saját licencfeltételei alá tartozik — újrafelhasználás vagy
továbbterjesztés előtt az adott forrás feltételeit kell megnézni. Az
eredeti letöltések mellé adott copyright- és módszertani PDF-ek
(UNHCR, UCDP) nincsenek verziózva, de a fenti linkekről elérhetők.
