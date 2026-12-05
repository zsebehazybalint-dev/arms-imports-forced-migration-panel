"""Cross-database country resolution to ISO 3166-1 alpha-3 codes.

The six datasets this project joins each name countries their own way: SIPRI uses
the name in use at the time of the deal (`Soviet Union`, `East Germany (GDR)`),
NISAT uses trade-register labels (`Korea; South (ROK)`, `Burma`), UCDP/PRIO names
the conflict *location* and may list several countries in one field
(`Cambodia (Kampuchea), Thailand`), UNHCR ships proper ISO3 codes, and UN DESA mixes
countries with regional/income aggregates in the same column. Joining on names is
therefore not possible; everything is resolved to ISO3 first.

How it works:

1. `normalise_country_name` strips accents, drops anything in parentheses (which is
   how three of the datasets carry their qualifiers: `(Islamic Rep. of)`,
   `(Soviet Union)`, `(former)`), removes punctuation and the filler words
   `the`/`of`, and lowercases the rest.
2. `ISO3_SEED` is UNHCR's own name -> ISO3 table (the Refugee Data Finder export
   ships both columns), normalised with the same function. It is the backbone
   because it is the only one of the six sources that is already coded.
3. `ISO3_ALIASES` adds every spelling the other five datasets use that the seed
   does not already cover. Only 1-to-1 cases are mapped.

Deliberately **not** mapped (they resolve to `None` and are reported, not silently
dropped):

- Non-state actors and international organisations (SIPRI marks them `*` and `**`).
- UN DESA aggregates (`World`, `EUROPE`, `Least developed countries`, ...).
- Dissolved states with no single successor: `Czechoslovakia`, `Yugoslavia`.
- Entities with no single ISO3 code of their own: `Kosovo`, `Northern Cyprus`, `Hyderabad`,
  and UN DESA's `Channel Islands` (Guernsey and Jersey are coded separately in ISO 3166).

Reunifications and renames with exactly one successor *are* mapped, consistently
with `src/countries.py`: `Soviet Union`/`USSR` -> `RUS`, `East Germany` -> `DEU`,
`South Vietnam`/`North Vietnam` -> `VNM`, `North Yemen`/`South Yemen` -> `YEM`,
`Biafra` -> `NGA`, `Katanga` -> `COD`.
"""

import re
import unicodedata

import pandas as pd

_FILLER_WORDS = {"the", "of"}


def normalise_country_name(name: str) -> str:
    """Folds a country name to the lowercase, ASCII, parenthesis-free join key."""
    text = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    text = re.sub(r"\(.*?\)", " ", text).lower()
    text = text.replace("'", "")  # people's -> peoples, Cote d'Ivoire -> cote divoire
    text = re.sub(r"[^a-z ]", " ", text)
    return " ".join(word for word in text.split() if word not in _FILLER_WORDS)


# UNHCR Refugee Data Finder: its own country name -> ISO3 pairs (the backbone).
ISO3_SEED = {
    'aruba': 'ABW',
    'afghanistan': 'AFG',
    'angola': 'AGO',
    'anguilla': 'AIA',
    'albania': 'ALB',
    'andorra': 'AND',
    'united arab emirates': 'ARE',
    'argentina': 'ARG',
    'armenia': 'ARM',
    'antigua and barbuda': 'ATG',
    'australia': 'AUS',
    'austria': 'AUT',
    'azerbaijan': 'AZE',
    'burundi': 'BDI',
    'belgium': 'BEL',
    'benin': 'BEN',
    'burkina faso': 'BFA',
    'bangladesh': 'BGD',
    'bulgaria': 'BGR',
    'bahrain': 'BHR',
    'bahamas': 'BHS',
    'bosnia and herzegovina': 'BIH',
    'belarus': 'BLR',
    'belize': 'BLZ',
    'bermuda': 'BMU',
    'bolivia': 'BOL',
    'brazil': 'BRA',
    'barbados': 'BRB',
    'brunei darussalam': 'BRN',
    'bhutan': 'BTN',
    'botswana': 'BWA',
    'central african rep': 'CAF',
    'canada': 'CAN',
    'switzerland': 'CHE',
    'chile': 'CHL',
    'china': 'CHN',
    'cote divoire': 'CIV',
    'cameroon': 'CMR',
    'dem rep congo': 'COD',
    'congo': 'COG',
    'cook islands': 'COK',
    'colombia': 'COL',
    'comoros': 'COM',
    'cabo verde': 'CPV',
    'costa rica': 'CRI',
    'cuba': 'CUB',
    'curacao': 'CUW',
    'cayman islands': 'CYM',
    'cyprus': 'CYP',
    'czechia': 'CZE',
    'germany': 'DEU',
    'djibouti': 'DJI',
    'dominica': 'DMA',
    'denmark': 'DNK',
    'dominican rep': 'DOM',
    'algeria': 'DZA',
    'ecuador': 'ECU',
    'egypt': 'EGY',
    'eritrea': 'ERI',
    'western sahara': 'ESH',
    'spain': 'ESP',
    'estonia': 'EST',
    'ethiopia': 'ETH',
    'finland': 'FIN',
    'fiji': 'FJI',
    'france': 'FRA',
    'micronesia': 'FSM',
    'gabon': 'GAB',
    'united kingdom great britain and northern ireland': 'GBR',
    'georgia': 'GEO',
    'ghana': 'GHA',
    'gibraltar': 'GIB',
    'guinea': 'GIN',
    'guadeloupe': 'GLP',
    'gambia': 'GMB',
    'guinea bissau': 'GNB',
    'equatorial guinea': 'GNQ',
    'greece': 'GRC',
    'grenada': 'GRD',
    'guatemala': 'GTM',
    'french guiana': 'GUF',
    'guyana': 'GUY',
    'china hong kong sar': 'HKG',
    'honduras': 'HND',
    'croatia': 'HRV',
    'haiti': 'HTI',
    'hungary': 'HUN',
    'indonesia': 'IDN',
    'india': 'IND',
    'ireland': 'IRL',
    'iran': 'IRN',
    'iraq': 'IRQ',
    'iceland': 'ISL',
    'israel': 'ISR',
    'italy': 'ITA',
    'jamaica': 'JAM',
    'jordan': 'JOR',
    'japan': 'JPN',
    'kazakhstan': 'KAZ',
    'kenya': 'KEN',
    'kyrgyzstan': 'KGZ',
    'cambodia': 'KHM',
    'kiribati': 'KIR',
    'saint kitts and nevis': 'KNA',
    'rep korea': 'KOR',
    'kuwait': 'KWT',
    'lao peoples dem rep': 'LAO',
    'lebanon': 'LBN',
    'liberia': 'LBR',
    'libya': 'LBY',
    'saint lucia': 'LCA',
    'liechtenstein': 'LIE',
    'sri lanka': 'LKA',
    'lesotho': 'LSO',
    'lithuania': 'LTU',
    'luxembourg': 'LUX',
    'latvia': 'LVA',
    'china macao sar': 'MAC',
    'morocco': 'MAR',
    'monaco': 'MCO',
    'rep moldova': 'MDA',
    'madagascar': 'MDG',
    'maldives': 'MDV',
    'mexico': 'MEX',
    'marshall islands': 'MHL',
    'north macedonia': 'MKD',
    'mali': 'MLI',
    'malta': 'MLT',
    'myanmar': 'MMR',
    'montenegro': 'MNE',
    'mongolia': 'MNG',
    'mozambique': 'MOZ',
    'mauritania': 'MRT',
    'montserrat': 'MSR',
    'martinique': 'MTQ',
    'mauritius': 'MUS',
    'malawi': 'MWI',
    'malaysia': 'MYS',
    'namibia': 'NAM',
    'new caledonia': 'NCL',
    'niger': 'NER',
    'nigeria': 'NGA',
    'nicaragua': 'NIC',
    'niue': 'NIU',
    'netherlands': 'NLD',
    'norway': 'NOR',
    'nepal': 'NPL',
    'naoero': 'NRU',
    'new zealand': 'NZL',
    'oman': 'OMN',
    'pakistan': 'PAK',
    'panama': 'PAN',
    'peru': 'PER',
    'philippines': 'PHL',
    'palau': 'PLW',
    'papua new guinea': 'PNG',
    'poland': 'POL',
    'puerto rico': 'PRI',
    'dem peoples rep korea': 'PRK',
    'portugal': 'PRT',
    'paraguay': 'PRY',
    'state palestine': 'PSE',
    'french polynesia': 'PYF',
    'qatar': 'QAT',
    'romania': 'ROU',
    'russian federation': 'RUS',
    'rwanda': 'RWA',
    'saudi arabia': 'SAU',
    'sudan': 'SDN',
    'senegal': 'SEN',
    'singapore': 'SGP',
    'solomon islands': 'SLB',
    'sierra leone': 'SLE',
    'el salvador': 'SLV',
    'san marino': 'SMR',
    'somalia': 'SOM',
    'serbia and kosovo s res': 'SRB',
    'south sudan': 'SSD',
    'sao tome and principe': 'STP',
    'suriname': 'SUR',
    'slovakia': 'SVK',
    'slovenia': 'SVN',
    'sweden': 'SWE',
    'eswatini': 'SWZ',
    'sint maarten': 'SXM',
    'seychelles': 'SYC',
    'syrian arab rep': 'SYR',
    'turks and caicos islands': 'TCA',
    'chad': 'TCD',
    'togo': 'TGO',
    'thailand': 'THA',
    'tajikistan': 'TJK',
    'turkmenistan': 'TKM',
    'timor leste': 'TLS',
    'tonga': 'TON',
    'trinidad and tobago': 'TTO',
    'tunisia': 'TUN',
    'turkiye': 'TUR',
    'tuvalu': 'TUV',
    'united rep tanzania': 'TZA',
    'uganda': 'UGA',
    'ukraine': 'UKR',
    'uruguay': 'URY',
    'united states america': 'USA',
    'uzbekistan': 'UZB',
    'holy see': 'VAT',
    'saint vincent and grenadines': 'VCT',
    'venezuela': 'VEN',
    'british virgin islands': 'VGB',
    'viet nam': 'VNM',
    'vanuatu': 'VUT',
    'samoa': 'WSM',
    'yemen': 'YEM',
    'south africa': 'ZAF',
    'zambia': 'ZMB',
    'zimbabwe': 'ZWE',}

# Spellings used by SIPRI, NISAT, UCDP/PRIO and UN DESA that the seed does not cover.
ISO3_ALIASES = {
    # --- shared across several datasets -------------------------------------
    "bosnia herzegovina": "BIH",
    "brunei": "BRN",
    "central african republic": "CAF",
    "czech republic": "CZE",
    "dominican republic": "DOM",
    "dr congo": "COD",
    "dr congo zaire": "COD",
    "democratic republic congo": "COD",
    "democratic republic congo zaire": "COD",
    "ivory coast": "CIV",
    "laos": "LAO",
    "macedonia": "MKD",
    "moldova": "MDA",
    "republic moldova": "MDA",
    "syria": "SYR",
    "syrian arab republic": "SYR",
    "taiwan": "TWN",
    "china taiwan province china": "TWN",
    "tanzania": "TZA",
    "united republic tanzania": "TZA",
    "turkey": "TUR",
    "united kingdom": "GBR",
    "united states": "USA",
    "vietnam": "VNM",
    "palestine": "PSE",
    # --- Koreas: never collapse the two -------------------------------------
    "north korea": "PRK",
    "korea north": "PRK",
    "dem peoples republic korea": "PRK",
    "lao peoples democratic republic": "LAO",
    "south korea": "KOR",
    "korea south": "KOR",
    "republic korea": "KOR",
    # --- renames / reunifications with exactly one successor ----------------
    "russia": "RUS",
    "soviet union": "RUS",
    "russia ussr": "RUS",
    "east germany": "DEU",
    "south vietnam": "VNM",
    "north vietnam": "VNM",
    "north yemen": "YEM",
    "south yemen": "YEM",
    "yemen arab republic": "YEM",
    "serbia": "SRB",
    "serbia yugoslavia serbia montenegro": "SRB",
    "biafra": "NGA",
    "katanga": "COD",
    # --- NISAT spellings ----------------------------------------------------
    "antigua barbuda": "ATG",
    "burma": "MMR",
    "cameroun": "CMR",
    "cape verde": "CPV",
    "caribbean netherlands netherlands antilles": "BES",
    "east timor": "TLS",
    "french guyana": "GUF",
    "hong kong": "HKG",
    "macao": "MAC",
    "maldive islands": "MDV",
    "nauru": "NRU",
    "niue island": "NIU",
    "samoa western samoa": "WSM",
    "sao tome principe": "STP",
    "st kitts nevis": "KNA",
    "st lucia": "LCA",
    "st vincent and grenadines": "VCT",
    "saint vincent": "VCT",
    "surinam": "SUR",
    "swaziland": "SWZ",
    "tonga islands": "TON",
    "turks and caicos": "TCA",
    # --- UN DESA territories ------------------------------------------------
    "american samoa": "ASM",
    "bonaire sint eustatius and saba": "BES",
    "bonaire saint eustatius and saba": "BES",  # UNHCR spelling
    "falkland islands": "FLK",
    "faroe islands": "FRO",
    "greenland": "GRL",
    "guam": "GUM",
    "isle man": "IMN",
    "mayotte": "MYT",
    "northern mariana islands": "MNP",
    "reunion": "REU",
    "saint barthelemy": "BLM",
    "saint helena": "SHN",
    "saint martin french part": "MAF",
    "saint martin": "MAF",  # UNHCR writes it hyphenated: Saint-Martin (French part)
    "saint pierre and miquelon": "SPM",
    "tokelau": "TKL",
    "united states virgin islands": "VIR",
    "wallis and futuna islands": "WLF",
    # --- NISAT spellings whose qualifier is written before the main name, so
    # --- dropping the parenthetical/bracketed part does not expose it --------
    "zaire democratic republic congo": "COD",  # NISAT code 490, 2nd spelling
    "congo republic": "COG",                   # NISAT code 484, bracket spelling
    "german democratic republic": "DEU",       # one successor, cf. "east germany"
    "yemen peoples republic": "YEM",           # one successor, cf. "south yemen"
    "kyrgyz republic": "KGZ",
    "luxemburg": "LUX",                        # NISAT code 212, misspelling
    "western samoa": "WSM",
}

NAME_TO_ISO3 = {**ISO3_SEED, **ISO3_ALIASES}

# Resolved by the seed but not a country whose rows should enter a country-level
# panel: UNHCR's two bookkeeping rows.
NON_COUNTRY_ISO3 = {"UNK", "XXA"}


def _bracket_variant_key(name: str) -> str:
    """Join key for sources that write their qualifier in square brackets.

    NISAT spells the same partner both `China (PRC)` and `China [PRC]`,
    `Congo (Republic of)` and `Congo [Republic of]`. `normalise_country_name`
    only strips round brackets, so the second spelling keeps the qualifier as a
    word and fails to resolve. Rewriting `[...]` as `(...)` first makes the two
    spellings collapse onto the same key.
    """
    return normalise_country_name(str(name).replace("[", "(").replace("]", ")"))


def to_iso3(names: pd.Series) -> pd.Series:
    """Maps a column of country names to ISO3; unresolvable entries become `NA`.

    Two passes: the plain normalised key first, then the bracket-variant key for
    whatever the first pass left unresolved. The second pass can only add
    matches, never change one the first pass already made.
    """
    text = names.astype("string")
    keys = text.map(normalise_country_name, na_action="ignore")
    iso = keys.map(NAME_TO_ISO3).astype("string")
    if iso.isna().any():
        alt = text.map(_bracket_variant_key, na_action="ignore")
        iso = iso.fillna(alt.map(NAME_TO_ISO3).astype("string"))
    return iso


def unresolved_names(names: pd.Series) -> pd.Series:
    """Distinct input names `to_iso3` could not resolve, with their row counts."""
    mask = to_iso3(names).isna() & names.notna()
    return names[mask].value_counts()
