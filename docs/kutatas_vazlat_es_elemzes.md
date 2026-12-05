# Kutatási vázlat

**Végleges kutatási kérdés:**  
*Előrejelezhető-e a kényszermigráció alakulása egy konfliktusban az érintett kormányzati oldal fegyverimportjának szerkezetéből és méretéből?*

**Formai keretek:**  
* **Karakterminimum:** 17 000 karakter.
* **Kötelező sablonelemek:** Fedőlap, Absztrakt, Tartalomjegyzék, Ábra-/Táblázatjegyzék, Bevezetés, Törzsszöveg, Összefoglalás, Irodalomjegyzék, Mellékletek, LLM-nyilatkozat.

---

## Absztrakt *(150 szó ±10%, legutoljára írandó)*
* Szigorúan csak: cél/kutatási kérdés → elméleti keret → adat és módszertan → eredmények → konklúzió.
* Hivatkozás nem lehet benne, és nem kerül a tartalomjegyzékbe.
* Jelen idő, E/3, egységes szám/személy az egész dolgozatban.

---

## 1. Bevezetés *(1–2 oldal, egybefüggő szöveg, 3–4 bekezdés)*

* **1. bekezdés – Felütés és szakpolitikai relevancia:**  
  * Kapaszkodó a jegyzetekből: *„Nem sok dologgal tudnak az államok dolgozni, amikor egy másik állam stabilizációját vagy migrációját kell szabályozni – de a saját hadiipari szereplőikkel tudnak.”*
  * Konkrét számfelütés a panelből: Szíria 2006–2021 között 405 910 konfliktusos haláleset és 2013-ban 1,74 millió fős menekültállomány-növekedés mellett 46 944 elsőfokú menedékkérelmet produkált – már maga a mérés is a probléma része.
* **2. bekezdés – A kutatási kérdés és a kutatási rés:**  
  * A végleges kutatási kérdés szó szerinti megfogalmazása (a **méret** és a **szerkezet** elkülönítésével).
  * A rés megnevezése: a szakirodalomban nincs olyan tanulmány, amely a fegyverkereskedelmi hálózatelemzést és a kényszermigráció-kutatást ország-év panelen kapcsolja össze (Pavlov, 2025 régiós szinten és hiányos adatokkal dolgozik).
* **3. bezdés – Módszertan, fő eredmények és külső érvényességi korlát:**  
  * 46 konfliktussal érintett ország × 16 év (2006–2021, 736 ország-év), kétutas fix hatású panelbecslés.
  * Kétarcú fő eredmény: a kézifegyver-import mérete (`l_arms_l1`) nullához közeli / enyhén negatív ($b = -0,0290$; $p = 0,054$), a polgárháborúban használható nehézfegyverzet (`l_cw`) viszont pozitív és szignifikáns ($b = +0,0569$; $p = 0,031$).
  * Kulcskorlát rögzítése itt (nem lábjegyzetben): az `appl_total` a szíriai kiáramlás kb. 10%-át, a dél-szudáninak kb. 2%-át fogja meg.
* **4. bekezdés – Folyósított tartalomjegyzék (roadmap):**  
  * A dolgozat felépítésének tömör ismertetése folyó szövegben.

---

## 2. Elméleti háttér és szakirodalmi áttekintés
*Forrásbázis: `irodalom/Absztraktok.md` (37 tétel), `jegyzetek/Fegyverek és migránsok.one`, `questions.md`.*

### 2.1. Hálózati és konfliktusdinamikai alapok: a fegyverimport mint strukturált beavatkozás
* **Fegyverkereskedelmi hálózatok:** Kinsella (2003) (nem piac, hanem decentralizálódott hálózat); Thurner és mtsai (2018) (TERGM, 1950–2013, 182 ország: útfüggőség, magas váltási költség, triadikus záródás, erős koncentráció és aszimmetria – a kapcsolatok ~95%-a egyirányú, az országok ~80%-a nem exportál); Pamp és mtsai (2021) (hálózati Heckman-szelekció). Ez indokolja, hogy a fegyverimport szerkezete nem véletlenszerű.
* **Migrációs hálózatok és a kutatási rés:** Danchev és Porter (térbeli, időbeli, multiplex migrációs hálózatok); Fagiolo és Mastrorillo (2014) (kereskedelem és migráció kapcsolata). A két hálózati réteget még nem illesztették ugyanazokra az országcsomópontokra.
* **Fegyverimport → erőszak (feltételes hatás):** Mehrl és Thurner (2020) (a hatás a felek erőviszonyaitól függ: erős/paritásban lévő felkelők ellen a nehézfegyver 1%-os növekedése 0,55%-kal, a kézifegyveré 0,25%-kal emeli a halálozást; gyenge felkelők ellen nincs hatás); Moore (2012) és Wood és mtsai (2012) (a külső fegyverátadások megbillentik az erőegyensúlyt és növelik a civilek elleni erőszakot).

### 2.2. A kiindulási ellentmondás: nehézfegyver vs. kézifegyver és a kényszermigráció meghatározói
* **A fegyvertípusok ellentétes hatása:**  
  * Pamp és mtsai (2018): a hagyományos nehézfegyver-import növeli a polgárháború kitörésének kockázatát (*coercive capacity*).  
  * Mehltretter (2021): a kézifegyver-import (146 ország, 1993–2014) nem növeli, sőt csökkentheti a konfliktuskockázatot, mert erősíti az államkapacitást és az elrettentést.
* **A kényszermigráció konfliktusspecifikus meghatározói:**  
  * Erdal és mtsai (2023) szisztematikus áttekintése (42 kvantitatív tanulmány): a polgárháborúk 10-ből 8 elemzésben növelik az elvándorlást (a nemzetközi háborúk hatása 6-ból 5-ben nem szignifikáns → ezért szűrünk `type_of_conflict ∈ (3,4)`-re); az állami elnyomás mind a 7 elemzésben pozitív; a halálos áldozatok 15-ből 9-ben pozitívak; nemlineáris küszöbhatás (Bohra-Mishra és Massey) és kétlépcsős folyamat (vágy + képesség, *involuntary immobility*).  
  * Hulme (2005) (a belső menekültek és a határon átlépők eltérő jogi kezelése) és Turkoglu (2021) (célország-választás).

### 2.3. A kutatási rés és a hipotézisek
* **1. táblázat – A hipotézisrendszer áttekintése:**

| Hipotézis | Dimenzió | Állítás | Elméleti alap | Empirikus teszt |
| :--- | :--- | :--- | :--- | :--- |
| **$H_1$** | **Méret** | A kormányzati kézifegyver-import volumenének növekedését a következő évben nagyobb kényszermigráció követi. | Pamp és mtsai (2018), Mehrl és Thurner (2020) | M1 főmodell, `l_arms_l1` |
| **$H_2$** | **Szerkezet** | A polgárháborúban használható nehézfegyverzet importja erősebben jár együtt a kiáramlással, mint a kézifegyvereké. | Pamp és mtsai (2018) vs. Mehltretter (2021) | M1 főmodell, `l_cw` vs. `l_arms_l1` |

---

## 3. Adatok és módszertan
*Forrásbázis: `panel_codebook.md` (31 változó), `panel_build_ledger.md`, `src/panel_models.py`, `notebooks/10_panel_models.ipynb`.*

### 3.1. Adatforrások, minta és a megfigyelési egység
* **2. táblázat – A panel adatforrásai és a kinyert változók:**

| Forrás | Mit ad a panelhez |
| :--- | :--- |
| **UCDP/PRIO ACD v26.1** | A minta váza, konfliktus-változók (`type_of_conflict ∈ (3,4)`) |
| **UCDP GED v26.1** | Eseményszintű erőszak és halálozás a helyszín szerint |
| **UNHCR Refugee Data Finder** | Menekültállomány (`refugees_stock`), elsőfokú menedékkérelmek (`appl_total`) |
| **NISAT (tisztított)** | Kézifegyver-import (`nisat_sa_usd_import`), tükör-rekonstrukció |
| **SIPRI Trade Register** | Nagy konvencionális fegyverzet (`sipri_tiv_cw`, `_noncw`, `_other`) |
| **World Bank WDI** | Népesség, GDP/fő, árfolyamok |
| **Polity5** | Politikai rendszerjellemzők |

* *Kimaradt forrás:* UN DESA International Migrant Stock (csak ötévente érhető el, ezért csak a 4.1-es leíró ábráknál szerepel).
* **Megfigyelési egység és mintavételi hatókör:**  
  * Egység: `iso3 × year` (ország-év, nem konfliktus-év). Téglalap alakú, kiegyensúlyozott panel: **46 ország × 16 év (2006–2021) = 736 megfigyelés**.
  * Hatókör-szabály *(részletesen lásd: 1. melléklet)*: az ország akkor kerül be, ha 2006–2021 között aktív volt benne belső vagy internacionalizált belső konfliktus, területén $\ge 500$ GED-haláleset történt, és legalább 3 évben $\ge 25$ haláleset (ez szűri ki pl. az Egyesült Államokat 9/11 miatt).
  * Estimand megnevezése: *„az érdemi konfliktus-erőszakkal érintett 46 államon belüli hatás”*.

### 3.2. A változók operacionalizálása és a mérési szabályok
* **Célváltozók (`appl_total` vs. `refugees_stock`):**  
  * Elsődleges (M1): `appl_total` – első fokon beadott új menedékkérelmek (`App_pc == 'P'`, `Application type == 'N'`, `Decision level == 'FI'`; 57 226 sor, 20,6 millió fő). Valódi áramlási (flow) mutató; 2006-ban indul az UNHCR kódolásváltása (V → N) miatt.
  * Másodlagos (M2): `refugees_stock` – év végi menekültállomány (tartalmazza a *prima facie* csoportos elismeréseket).
  * Miért nincs származtatott flow ($\text{stock}_t - \text{stock}_{t-1}$): egy egyenlet két ismeretlennel (pl. Irakban 2014-ben a szíriai hazatérések miatt csökkent az állomány, miközben 91 939 iraki adott be menedékkérelmet). A két mutató szintkorrelációja mindössze $0,39$.
* **Fő magyarázó változók (méret és szerkezet):**  
  * *Kézifegyver-import (méret):* `nisat_sa_usd_import` tükör-méréssel rekonstruálva az exportőrök Comtrade-jelentéseiből ($\sum_j \text{Export}_{j \to i, t}$). Indok: Iraknak és Szomáliának 0 saját importjelentése van, tükörből viszont 21 és 13; a csak-Comtrade szűrés elkerüli a NISAT 2017-es leállásából fakadó törést.
  * *Nehézfegyver-kategóriák (szerkezet):* `sipri_tiv_cw` (polgárháborúban használható: repülőgép, páncélozott jármű, tüzérség, rakéta), `_noncw` (pl. MANPADS, stratégiai légvédelem – csak R7 replikációs kontrollként szerepel, nem instrumentumként) és `_other` (pl. torpedó). A TIV az explicit szállítási évek között egyenletesen kerül szétosztásra.
* **Mérési szabályok és nem véletlenszerű adathiány:**  
  * Nincs imputálás (a hiányzó érték nem lesz nulla), a késleltetések naptári joinnal (`iso3 × (year−1)`) készülnek, a kulcs mindenhol az `iso3` kód.
  * 50 ország-évre nincs tükör-megfigyelés (`_src == 'none'`), ezek Eritreában (15 év), Dél-Szudánban (10), Burundiban és Szomáliában (6-6) koncentrálódnak.

### 3.3. A becslési stratégia
* **Fő specifikáció (M1 egyenlet):**
  $$\log(\text{appl\_total}_{it}) = \beta_1 \log(1{+}\text{arms}_{i,t-1}) + \beta_2 \log(1{+}\text{sipri\_cw}_{it}) + \gamma_1 \log(\text{pop}_{it}) + \gamma_2 \log(\text{gdppc}_{i,t-1}) + \alpha_i + \delta_t + u_{it}$$
* **Modellválasztási döntések (folyó szövegben indokolva):**
  * **Becslő és dinamika:** Kétutas (ország + év) fix hatású (FE) panelmodell. A véletlen hatású modellt Mundlak–Chamberlain korrelált random hatás (CRE) teszttel vetjük el (amely nem igényel homoszkedaszticitást). Az első differenciálás (FD) helyett azért a FE az alapértelmezett, mert a $\log(\text{appl\_total})$ országon belüli autokorrelációja mérsékelt ($\text{within AR(1)} \approx 0,63$, nem bolyongás), míg a `refugees_stock` szintben közel egységgyökű ($0,99$, M2-ben logban $\rho \approx 0,76$), ami indokolja az M2-vel szembeni óvatosságot.
  * **Funkcionális forma és késleltetés:** Log–log specifikáció, a magyarázó oldalon $\log(1+x)$ transzformációval a nulla megfigyelések megőrzése érdekében. A kézifegyver-import $t-1$-es késleltetéssel szerepel, kiegészítve megosztott lag ($t, t-1, t-2$, LRP) és $t+1$-es placebo-tesztekkel.
  * **Kontrollváltozók és a mediátorok mellőzése:** A modell csak a népességet ($\log(\text{pop}_{it})$) és a késleltetett egy főre jutó GDP-t ($\log(\text{gdppc}_{i,t-1})$) kontrollálja. A konfliktus-változók (`n_conflicts`, `incompatibility_terr`, `polity`, GED-halálozás) kimaradnak az alapmodellből, mivel a fegyver → erőszak → kiáramlás oksági lánc mediátoraiként rájuk kontrollálva épp a főhatást zárnánk ki (Wooldridge, 6.3); külön specifikációként azonban becslésre kerülnek.
  * **Előre elköteleződés és standard hibák:** Mivel a within-korrelációk minden késleltetésen $\pm 0,09$ alatt maradnak, a lag-választás az adatból nem optimalizálható specifikációkeresés nélkül, így a főmodell előre rögzített. A standard hibák ország-szinten klaszterezettek (`iso3`), ami kezeli a soros korrelációt és a SIPRI TIV többéves szétosztását.

---

## 4. Empirikus elemzés

### 4.1. Leíró elemzés: strukturális áttekintés és együttmozgás
* **1. és 2. ábra – Nettó fegyverkereskedelem vs. nettó migráns-állomány (2000–2020, SIPRI és NISAT, symlog skála):**  
  * A két fegyverfogalom eltérő globális szerkezetet mutat *(a kvadránsok részletes országbontását lásd: 2. melléklet)*. A „nettó exportőr + kivándorlási forrás” kvadránsba a SIPRI szerint főként posztszovjet/balkáni államok (pl. Ukrajna, Belarusz, Bulgária, Szerbia), a NISAT szerint viszont Brazília, Kína, India, Mianmar és közép-európai gyártók (pl. Csehország, Románia, Magyarország) is bekerülnek.
* **3. és 4. ábra – Ország-év együttmozgás a 12 legtöbb konfliktus-halálesetet elszenvedő országban (SIPRI és NISAT):**  
  * Ábrázolási elvek: nincs kettős y-tengely; előjeles logaritmus + országon belüli standardizálás (a 0 az ország saját 2006–2021-es átlaga); a hiányzó adatoknál a vonal megszakad (nincs interpoláció).
  * Kiemelendő: Szomália (16-ból 10 megfigyelt év), Szíria (13) és a Kongói DK (14) vizuálisan igazolják a nem véletlenszerű adathiányt, valamint látható a menedékkérelmek és a menekültállomány eltérő dinamikája.

### 4.2. Az alapbecslés: a fegyverimport mérete és szerkezete
* **Az M1 alapmodell fő eredményei *(teljes táblázat: 3. melléklet)*:**  
  * **Kézifegyver-import mérete (`l_arms_l1`):** $b = -0,0290$ ($\text{SE} = 0,0150$; $p = 0,054$). Nulla körüli, enyhén negatív hatás – **$H_1$ elvetésre kerül** (sőt az előjel ellentétes a várakozással, ami Mehltretter, 2021 államkapacitás-érvével cseng egybe).
  * **Nehézfegyver-szerkezet (`l_cw`):** $b = +0,0569$ ($\text{SE} = 0,0264$; $p = 0,031$; 95%-os CI: $[0,0052; 0,1087]$). Pozitív és szignifikáns együttjárás (a `sipri_tiv_cw` a panel teljes TIV-volumenének 70,1%-át adja) – **$H_2$ igazolódik**.
  * **Kontrollváltozók:** a `l_gdppc1` erősen negatív és szignifikáns ($-1,648$; $p < 0,001$), a `l_pop` nem szignifikáns ($-0,985$; $p = 0,36$), fix hatások mellett inkább lassú trend-proxyként viselkednek.
* **Specifikációs létra (1)–(7) *(részletesen: 4. melléklet)*:**  
  * A pooled OLS-től ($b = -0,0667$) a kétutas FE-ig ($b = -0,0290$) és a megosztott lagig ($\text{LRP} = -0,0303$) a kézifegyver együtthatója stabilan enyhén negatív marad. A konfliktus-mediátorok bevonása (5. specifikáció: $b = -0,0322$) alig változtatja meg az értéket, vagyis a kapcsolat nem a konfliktusintenzitáson keresztül fut.
  * *Kiegészítő érzékenységi megjegyzések:* A kézifegyver-import beszállítói bontása (OECD: 84,7%, egyéb: 14,5%, Oroszország: 0,7%, Kína: 0,1%) és a konfliktusintenzitással vett interakciók sem módosítják a fő következtetést (az orosz és kínai sorok 84,4%-ban és 77,3%-ban nullák).
* **Három módszertani fenntartás a `l_cw` eredményéhez:**  
  1. Egyidejű ($t$), nem késleltetett változó → kitettebb a fordított okságnak és az anticipációnak.
  2. A SIPRI-nél a hiányzó érték 0-ként kódolt („nincs azonosított szállítás”).
  3. A TIV többéves szétosztása mechanikus soros korrelációt visz a változóba (a leghosszabb ügylet 42 évre oszlik szét).

### 4.3. Robusztusság, placebo és az előrejelző erő határa
* **Placebo-teszt ($t+1$):**  
  * A jövőbeli ($t+1$) kézifegyver-import együtthatója $+0,0047$ ($\text{SE} = 0,0231$) – gyakorlatilag nulla. Kizárja az anticipációs torzítást, de nem teremt exogenitást.
* **Robusztussági vizsgálatok (R1–R8, M2) *(teljes táblázat: 4. melléklet)*:**  
  * A kézifegyver-hatás stabilan közel marad a nullához PPML becslésnél (R1: $-0,0025$), első differenciálásnál (R2: $-0,0168$), az összes forrást használó panelen (R4: $-0,0210$), állami menedékeljárásokra szűkítve (R6a: $-0,0282$), `l_noncw` kontrollal (R7: $-0,0282$) és a top 20 kiugró megfigyelés elhagyásával (R8: $-0,0209$) is.
  * Az M2 (`log(1+refugees_stock)`) pozitív, de nem szignifikáns ($+0,0179$; $\text{SE} = 0,0283$), és magas perzisztenciája miatt ($\text{within AR(1)} \approx 0,76$) gyenge tesztnek minősül.
* **3. táblázat – Statisztikai erő (power) és minimálisan kimutatható hatásnagyság (MDE):**

| Specifikáció | $N$ | $b$ | MDE (elaszticitás) | Duplázódás hatása (MDE) |
| :--- | :---: | :---: | :---: | :---: |
| **(4) Kétutas FE ← M1** | 636 | $-0,029$ | $0,042$ | **2,91%** |
| **(5) + konfliktus-mediátorok** | 636 | $-0,032$ | $0,040$ | **2,78%** |
| **R1 PPML** | 636 | $-0,003$ | $0,058$ | **4,00%** |
| **R4 allsources** | 471 | $-0,021$ | $0,048$ | **3,35%** |
| **M2 `log(1+stock)`** | 636 | $+0,018$ | $0,080$ | **5,52%** |

* **Az előrejelző erő értelmezése:** A minta 80%-os erő mellett kizár minden olyan hatást, amely a kézifegyver-import megduplázódása esetén **2,91%-nál nagyobb** változást okozna a menedékkérelmek számában. A nulleredmény tehát nem bizonytalanság, hanem a gyakorlatilag releváns hatásnagyság kizárása.
* *Klaszterezési figyelmeztetés:* A 46 klaszter a klaszter-robusztus SE aszimptotikájának alsó szélén van; a `l_cw` szignifikanciájának végleges alátámasztásához *wild cluster bootstrap* ellenőrzés javasolt.

### 4.4. Diszkusszió: szakirodalmi illeszkedés és szakpolitikai tanulságok
* **Hipotézisek mérlege:** $H_1$ (méret / kézifegyver) elvetve; $H_2$ (szerkezet / nehézfegyver) igazolva.
* **Szakirodalmi beágyazás:**  
  * Megerősíti Mehltretter (2021) eredményét új célváltozón és mintán (a kézifegyver-állomány bővülése nem generál többletkiáramlást).  
  * Árnyalja Pamp és mtsai (2018) tézisét: a hatás a nehézfegyverzetre érvényesül, a kézifegyverekre nem.  
  * Összhangban áll Mehrl és Thurner (2020) feltételes elméletével és Erdal és mtsai (2023) következtetésével (a fegyvervolumen önmagában nem elégséges előrejelző; a meglévő fegyverállományok sokszor elegendőek az erőszak fenntartásához).  
  * Módszertani korrekció Pavlov (2025) régiós szintű korrelációival szemben: szigorúbb, ország-év szintű fix hatású becslésben a kézifegyver-volumen hatása eltűnik.
* **Szakpolitikai olvasat:** A migrációs kockázatok mérséklését célzó exportkontroll-politikának nem az általános fegyvervolumenre vagy a kézifegyver-szállításokra, hanem célzottan a **polgárháborús nehézfegyver-kategóriákra (`cw`)** kell összpontosítania (Mehrl és Thurner embargó-következtetésének finomítása).

---

## 5. Összefoglalás *(min. 1 oldal, egybefüggő szöveg múlt időben, új információ nélkül)*
* **Kötelező ív:** kutatási kérdés → elméleti keret és szakirodalmi megfigyelések → várakozások ($H_1, H_2$) → eredmények → következtetések és szakpolitikai relevancia → limitációk → további kutatási irányok.
* **Limitációk (fontossági sorrendben):**  
  1. A célváltozó alul-lefedettsége (a szíriai kiáramlás ~10%-a, a dél-szudáninak ~2%-a jelenik meg elsőfokú menedékkérelemként).
  2. A belső menekültek (IDP) hiánya (Erdal és mtsai, 2023; Hulme, 2005).
  3. Nem véletlenszerű adathiány a tükör-importban (Eritrea, Dél-Szudán, Burundi, Szomália).
  4. Korlátozott estimand (csak a 46 súlyos konfliktusországra érvényes, a kieső 16 országra nem extrapolálható).
  5. Oksági azonosítás korlátai (a `l_cw` egyidejűsége, a placebo nem pótolja az exogén instrumentumot).
  6. Rövid időablak (16 év; a `polity` 2018-ban véget ér és elveszíti a Kongói DK-t).
  7. A tükör-mérés mérési hibája és a 46 klaszter kis mintás torzítási kockázata.
  8. Az illegális/eltérített fegyverútvonalak mérhetetlensége (Erickson, 2023).
* **További kutatási irányok:**  
  1. Kétrétegű (multiplex) hálózatelemzés (fegyverátadás + kényszermigráció ugyanazokon az országcsomópontokon, TERGM-mel).
  2. IDMC belső menekült (IDP) adatok bevonása.
  3. Konfliktusfél-szintű (nem ország-szintű) elemzési egység UCDP esemény-adatokkal.
  4. A 4.1-es kvadránsok strukturális jellemzése (HDI, államkapacitás, exportkontroll-rezsimek) és a 2000–2005-ös időszak visszanyitása.

---

## Mellékletek
* **1. melléklet:** A mintavételi hatókör-szabály és a kieső esetek (pl. Egyesült Államok esete a $\ge 500$ GED-haláleset és $\ge 3$ aktív év szűrővel, `panel_build_ledger.md` 2. szakasz alapján).
* **2. melléklet:** Országok megoszlása a fegyverkereskedelem × migráció kvadránsokban (SIPRI vs. NISAT összehasonlítás, `reports/quadrant_countries.md`).
* **3. melléklet:** Az M1 alapmodell teljes együttható-táblája (`reports/model_m1_coefficients.csv`).
* **4. melléklet:** A specifikációs létra (1)–(7) és a robusztussági vizsgálatok (R1–R8, M2) eredményei (`reports/model_main_ladder.csv`).

---

## Teendők a szövegezés előtt
1. **Wild cluster bootstrap:** A 46 klaszter miatt a `l_cw` szignifikanciájának ($p = 0,031$) ellenőrzése.
2. **Formázás:** Minden táblázatot (a fő szöveg 1–3. táblázatát és az 1–4. melléklet táblázatait) natív Word-táblázatként kell megszerkeszteni; az ábrákat sorszámmal, címmel, forrásmegjelöléssel, mértékegységgel és *Megj.* blokkal ellátni, és sorszám szerint hivatkozni rájuk.