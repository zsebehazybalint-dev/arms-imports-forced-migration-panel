# Fegyverimport és kényszermigráció — ország-év panelelemzés

A dolgozat empirikus részének teljes, reprodukálható kódja: a panel építésétől a
leíró ábrákon át az alapbecslésig és a robusztussági vizsgálatokig.

## Kutatási kérdés

> **Előrejelezhető-e a kényszermigráció alakulása egy konfliktusban az érintett
> kormányzati oldal fegyverimportjának szerkezetéből és méretéből?**

### Hipotézisek

| | Hipotézis | Operacionalizálás | Hol |
|---|---|---|---|
| **H₁** | **Méret:** a kormányzati kézifegyver-import volumenének növekedését a következő évben nagyobb kényszermigráció követi | `l_arms_l1` együtthatója > 0 | M1 főmodell, `03_baseline_models.ipynb` |
| **H₂** | **Szerkezet:** a polgárháborúban használható nehézfegyverzet importja erősebben jár együtt a kiáramlással, mint a kézifegyverzeté | `l_cw` vs. `l_arms_l1` | M1 főmodell, `03_baseline_models.ipynb` |

### Az M1 főmodell

Kétutas (ország + év) fix hatású panelbecslés, ország-szinten klaszterezett
standard hibákkal:

$$\log(\text{appl\_total}_{it}) = \beta_1 \log(1{+}\text{arms}_{i,t-1}) + \beta_2 \log(1{+}\text{sipri\_cw}_{it}) + \gamma_1 \log(\text{pop}_{it}) + \gamma_2 \log(\text{gdppc}_{i,t-1}) + \alpha_i + \delta_t + u_{it}$$

**Minta:** 46 ország × 16 év (2006–2021), 736 kiegyensúlyozott ország-év
megfigyelés. Az ablak 2006-ban indul, mert a UNHCR 2006-ban váltott
`Application type` kódolást, és a célváltozó előtte nincs megfigyelve.

**Célváltozók:** `appl_total` (menedékkérelmek, valódi flow — fő) és
`refugees_stock` (menekültállomány, szint — másodlagos, M2).
**Magyarázó változók:** `nisat_sa_usd_import` (NISAT kézifegyver-import,
tükör-rekonstrukció az exportőrök jelentéseiből) és `sipri_tiv_cw` /
`_noncw` / `_other` (SIPRI TIV hármas bontása).

## Könyvtárstruktúra

```
.
├── notebooks/            a futtatási sorrend, lásd alább
├── src/                  az összes számítás; a notebookok ezeket hívják
│   ├── build_panel.py       a panel építése (1 519 sor) — a döntési szabályok itt vannak
│   ├── panel_models.py      becslők, diagnosztikák, wild cluster bootstrap
│   ├── descriptives.py      a 4.1-es ábrák adatbetöltői (UN DESA, SIPRI, NISAT)
│   ├── country_iso.py       országnév → ISO3 harmonizálás hat adatforráson át
│   ├── countries.py         történelmi SIPRI-országnevek feloldása
│   ├── write_ledger.py      panel_build_ledger.md generálása a build-naplóból
│   ├── write_codebook.py    panel_codebook.md generálása
│   ├── export_xlsx.py       a panelek Excel-exportja kódkönyv-munkalappal
│   ├── make_ged_slim.py     a GED-kivonat újragyártása a teljes exportból
│   └── utils.py             set_seed(42)
├── data/
│   ├── raw/              a forrásadatok — honnan jönnek: data/raw/README.md
│   └── processed/        a legyártott panel, a döntési napló és a kódkönyv
├── reports/              a dolgozat ábrái és táblázatai
└── docs/                 a dolgozat vázlatai (hivatkozási alap a kódhoz)
    ├── kutatas_vazlat_es_elemzes.md      részletes vázlat az eredményekkel
    └── kutatas_vazlat_csak_cimsorok.md   csak a fejezetstruktúra
```

## A notebookok sorrendje és funkciója

A notebookok **sorban futtatandók**: a 02–04 a 01 által kiírt panelből dolgozik.
A `notebooks/` könyvtárból indítva minden útvonal relatív.

| # | Notebook | Dolgozatfejezet | Mit tesz | Kimenet |
|---|---|---|---|---|
| **01** | `01_panel_build.ipynb` | 3. Adatok és módszertan | Hatókör-szabály (GED), téglalap váz (UCDP/PRIO ACD), NISAT tükör-rekonstrukció, UNHCR célváltozók, SIPRI TIV hármas bontása, WDI/Polity kontrollok, validáció, napló és kódkönyv | `data/processed/panel_country_year.csv`, `panel_country_year_allsources.csv`, `panel_build_ledger.md`, `panel_codebook.md` |
| **02** | `02_descriptives_and_figures.ipynb` | 4.1. Leíró elemzés | Nettó fegyverkereskedelem × nettó migráns-állomány kvadránsok (SIPRI és NISAT, symlog); ország-év együttmozgás a 12 legtöbb halálesetet elszenvedő országban | 1–4. ábra, `reports/quadrant_countries.md` (2. melléklet) |
| **03** | `03_baseline_models.ipynb` | 4.2. Az alapbecslés | Becslőválasztás (within/between, AR(1), Mundlak–CRE, keresztmetszeti függőség), (1)–(4) specifikációs létra, **M1**, mediátor-specifikációk, megosztott lag és LRP, M2 | `reports/model_m1_coefficients.csv` (3. melléklet) |
| **04** | `04_robustness_and_power.ipynb` | 4.3. Robusztusság és előrejelző erő | $t+1$ placebo, versengő magyarázat (átbocsátási arány), a mechanizmus két láncszeme, interakciók, R1–R8 + M2, erő/MDE, **wild cluster bootstrap** | `reports/model_main_ladder.csv` (4. melléklet), `model_power.csv` (3. táblázat), `model_wild_bootstrap.csv` |

## Kimenetek és a dolgozat hivatkozásai

| Fájl | Dolgozat |
|---|---|
| `reports/net_arms_trade_vs_net_migration_absolute_symlog.png` | 1. ábra (SIPRI kvadránsok) |
| `reports/net_arms_trade_vs_net_migration_absolute_symlog_nisat.png` | 2. ábra (NISAT kvadránsok) |
| `reports/annual_panel_arms_imports_vs_displacement.png` | 3. ábra (együttmozgás, SIPRI) |
| `reports/annual_panel_small_arms_imports_vs_displacement.png` | 4. ábra (együttmozgás, NISAT) |
| `reports/quadrant_countries.md` | 2. melléklet |
| `reports/model_m1_coefficients.csv` | 3. melléklet |
| `reports/model_main_ladder.csv` | 4. melléklet |
| `reports/model_power.csv` | 3. táblázat |
| `reports/model_wild_bootstrap.csv` | a 4.3. klaszterezési fenntartás ellenőrzése |
| `data/processed/panel_build_ledger.md` | 1. melléklet (hatókör-szabály, kieső esetek) |
| `data/processed/panel_codebook.md` | 2. táblázat (adatforrások és változók) |

## Futtatás

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

**Az adatok a repóban vannak** (`data/raw/`), külön letöltés nélkül futtatható.
Honnan származnak, és hova kell tenni őket frissítés esetén:
[`data/raw/README.md`](data/raw/README.md). Ezután:

```bash
cd notebooks
jupyter lab
```

Nem interaktív, teljes újragyártás:

```bash
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 01_panel_build.ipynb 02_descriptives_and_figures.ipynb 03_baseline_models.ipynb 04_robustness_and_power.ipynb
```

A 01-es notebook helyett a panel egy lépésben is felépíthető:

```bash
python src/build_panel.py && python src/write_ledger.py && python src/write_codebook.py
```

## Módszertani vezérelvek

A kód három szabály mentén épül; ezek minden ágat meghatároznak, és a
`panel_build_ledger.md` tételesen elszámol velük.

1. **Soha nincs imputálás, és hiányzó megfigyelésből soha nem lesz nulla.**
   Nulla csak oda kerül, ahol a nulla *maga* a megfigyelés („nincs azonosított
   szállítás", „senki nem adott be kérelmet"); a nem megfigyelt érték `NaN`
   marad és jelzőt kap. A tükör-rekonstrukció hiánya nem véletlenszerű —
   alacsony államkapacitású és szankcionált országokban koncentrálódik —, ezért
   `NaN`, nem 0.
2. **A panel téglalap:** minden bekerült ország mind a 16 naptári évet megkapja.
   A késleltetések csak hézagmentes panelen helyesek, ezért a becslés előtt
   `assert_rectangular` fut.
3. **A mintaválasztás időben állandó országjellemzőn áll** (volt-e 2000–2021
   között belső vagy internacionalizált belső konfliktus, ≥ 500 GED-haláleset és
   legalább 3 évben ≥ 25), nem a célváltozóval együtt mozgó feltételen.

A konfliktus-változók (`n_conflicts`, `incompatibility_terr`, `polity`,
GED-halálozás) **szándékosan kimaradnak** az M1-ből: a fegyver → erőszak →
kiáramlás lánc mediátoraiként főhatásként rájuk kontrollálva épp a vizsgált
hatást zárnánk ki. Külön specifikációként viszont becslésre kerülnek.

Minden véletlenszerűség `set_seed(42)`-vel, a wild cluster bootstrap külön
`seed=42`-vel rögzítve.

## Adatforrások

A forrásadatok a `data/raw/` könyvtárban vannak, és a
[`data/raw/README.md`](data/raw/README.md) minden fájlhoz megadja a letöltési
linket, az elvárt útvonalat és az export beállításait.

| Forrás | Mit ad | Letöltés |
|---|---|---|
| UCDP GED v26.1 | erőszak-intenzitás a helyszín szerint, hatókör-szabály | [ged261-csv.zip](https://ucdp.uu.se/downloads/ged/ged261-csv.zip) |
| UCDP/PRIO ACD v26.1 | belső és internacionalizált belső konfliktusok | [ucdp-prio-acd-261-csv.zip](https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip) |
| UNHCR Refugee Data Finder | menedékkérelmek, menekültállomány | [letöltőfelület](https://www.unhcr.org/refugee-statistics/download/) |
| UN DESA International Migrant Stock 2020 | bilaterális migráns-állomány | [xlsx](https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/undesa_pd_2020_ims_stock_by_sex_destination_and_origin.xlsx) |
| SIPRI Arms Transfers Database | nehézfegyverzet, TIV | [armstransfers.sipri.org](https://armstransfers.sipri.org) |
| NISAT (PRIO) | kézifegyver-kereskedelem | [Researcher's Database](https://nisat.prio.org/Trade-Database/Researchers-Database/) |
| World Bank WDI | népesség, GDP/fő, árfolyam | [SP.POP.TOTL](https://api.worldbank.org/v2/en/indicator/SP.POP.TOTL?downloadformat=csv) · [NY.GDP.PCAP.KD](https://api.worldbank.org/v2/en/indicator/NY.GDP.PCAP.KD?downloadformat=csv) · [PA.NUS.FCRF](https://api.worldbank.org/v2/en/indicator/PA.NUS.FCRF?downloadformat=csv) |
| Polity5 (Center for Systemic Peace) | `polity` mediátor | [World Bank Data360](https://data360.worldbank.org/en/dataset/POLITY5_PRC) |

Két fájl nem a letöltött eredeti:

- **UCDP GED** — a teljes export 274 MB (a GitHub 100 MB-os fájllimitje fölött),
  ezért a repó a `build_ged()` által tényleg olvasott hat oszlop gzippelt
  projekcióját viszi. Mind a 417 968 esemény-sor megmarad, és a legyártott panel
  **bájtra azonos** a teljes fájllal készülttel. A teljes CSV bemásolva
  elsőbbséget kap; a kivonat `python src/make_ged_slim.py`-val gyártható újra.
- **NISAT** — nincs letölthető bulk kiadás; a `data/raw/NISAT/nisat_clean.csv.gz`
  a projekt saját adatgyűjtésének kimenete (1 529 322 rekord), a mellékelt
  `PROFILE.md` adatprofillal.

A felhasználás a fenti szolgáltatók saját licencfeltételei alá tartozik.
