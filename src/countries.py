"""Historical-to-permanent country name resolution for the SIPRI trade register.

The SIPRI Arms Transfers Database records `Recipient`/`Supplier` under whatever name
was in use *at the time of the deal*. Cumulating a country's values over its full
history (1940-2025) therefore undercounts it if some of its deals are filed under an
earlier name that no longer appears as a "current" entity.

`HISTORICAL_COUNTRY_ALIASES` maps only the unambiguous 1-to-1 cases: a state that
dissolved, was renamed, reunified, or was reabsorbed into exactly one later state, and
for which SIPRI's own "current" entity name is unambiguous:

- `Soviet Union` -> `Russia` (the Russian Federation is the Soviet Union's continuing
  state under international law; SIPRI uses the bare "Russia" as the current entity).
- `East Germany (GDR)` -> `Germany` (reunified into the Federal Republic in 1990).
- `South Vietnam` -> `Viet Nam` (reunified in 1975; `Viet Nam` is SIPRI's current
  spelling, two words, as used elsewhere in the register).
- `North Yemen` / `South Yemen` -> `Yemen` (unified in 1990).
- `Yemen Arab Republic (North Yemen)` -> `Yemen` (an earlier label SIPRI used for the
  same North Yemen state before switching to the shorter "North Yemen" label).
- `Biafra` -> `Nigeria` (secessionist state, 1967-1970, reabsorbed).
- `Katanga` -> `DR Congo` (secessionist state, 1960-1963, reabsorbed).

Genuine 1-to-many splits (`Czechoslovakia` -> Czechia/Slovakia, `Yugoslavia` -> several
successor states) are deliberately **not** included: there is no single correct
successor to attribute their historical data to. Likewise, new states that split off
while the original continued to exist (`South Sudan` from `Sudan`, `Eritrea` from
`Ethiopia`) are left as their own entities -- merging them into the "parent" would be
just as wrong as splitting a reunification. Non-state actors (`*`) and international
organisations (`**`) are out of scope entirely; they are not states and have no
"permanent country name".
"""

import pandas as pd

HISTORICAL_COUNTRY_ALIASES = {
    "Soviet Union": "Russia",
    "East Germany (GDR)": "Germany",
    "South Vietnam": "Viet Nam",
    "North Yemen": "Yemen",
    "South Yemen": "Yemen",
    "Yemen Arab Republic (North Yemen)": "Yemen",
    "Biafra": "Nigeria",
    "Katanga": "DR Congo",
}


def to_permanent_country_name(names: pd.Series) -> pd.Series:
    """Maps a SIPRI Recipient/Supplier column to its permanent country name.

    Names with a historical alias (see `HISTORICAL_COUNTRY_ALIASES`) are resolved to
    their current state. Every other name -- current states, non-state actors,
    international organisations, and dissolved states with no unambiguous successor --
    passes through unchanged.
    """
    return names.map(lambda name: HISTORICAL_COUNTRY_ALIASES.get(name, name))
