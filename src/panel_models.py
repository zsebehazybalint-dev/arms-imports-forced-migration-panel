"""Panel modellek a kenyszermigracio-fegyverimport beszamolohoz.

A modul a *becslesi* szakasz segedfunkcioit tartalmazza. A specifikaciok es az
ertelmezes a `10_panel_models.ipynb` notebookban vannak, hogy a dolgozat F2
fuggelekebe olvashatoan atvihetok legyenek.

Vezerelv: a modul szamol, nem dont. Minden fuggveny visszaadja a becslest es a
hozza tartozo diagnosztikat; hogy melyik specifikacio a fo, azt a notebook
dokumentalja.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.panel import PanelOLS, RandomEffects
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT = PROJECT_ROOT / "data" / "processed"

MAIN_PANEL = OUT / "panel_country_year.csv"
ALT_PANEL = OUT / "panel_country_year_allsources.csv"

# A 80%-os ero / 5%-os szignifikancia melletti minimalisan kimutathato hatas
# szorzoja (ket oldali teszt): 1.96 + 0.84.
MDE_FACTOR = 2.8

CONTROLS = ["l_pop", "l_gdppc1"]
MEDIATORS = ["n_conflicts", "incompatibility_terr", "polity"]

# A GED-haláleset a fegyverimport lehetseges KOVETKEZMENYE is (fegyver ->
# eroszak -> kiaramlas), tehat fohatasként mediator (Wooldridge 6.3), nem
# kontroll. Moderatorként mas a szerepe -- lasd add_interaction().
MEDIATORS_GED = ["l_ged", "l_ged_civ", "l_ged_sb", "l_ged_os"]


# ---------------------------------------------------------------- betoltes

def load_panel(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df.sort_values(["iso3", "year"]).reset_index(drop=True)


def assert_rectangular(df: pd.DataFrame, name: str = "panel") -> dict:
    """A kesleltetesek csak hezagmentes panelen helyesek (Wooldridge 13.5)."""
    per = df.groupby("iso3")["year"].agg(["count", "nunique", "min", "max"])
    bad = per[(per["count"] != per["nunique"])
              | (per["max"] - per["min"] + 1 != per["nunique"])]
    if len(bad):
        raise ValueError(f"{name}: {len(bad)} orszagnak hezagos az evsora")
    return {
        "panel": name,
        "orszag": int(df["iso3"].nunique()),
        "ev_per_orszag": sorted(per["nunique"].unique().tolist()),
        "ablak": (int(df["year"].min()), int(df["year"].max())),
        "sor": int(len(df)),
    }


# ---------------------------------------------------------- transzformaciok

def prepare(df: pd.DataFrame, max_lag: int = 2) -> pd.DataFrame:
    """Log-transzformaciok es kesleltetesek.

    - A celvaltozok logja *tiszta* log, nem log1p: a javitott szuro utan az
      `appl_total` szigoruan pozitiv, a megmaradt 0 ertekek hianyt jelolnek
      (Del-Szudan a fuggetlenseg elott), ezert NaN-ra kerulnek, nem 1-re tolva.
    - A magyarazo valtozokon `log1p`, mert ott a nulla *megfigyeles* (nem volt
      azonositott szallitas), nem hiany.
    - A kesleltetes `groupby.shift`, ami csak a teglalap vazon helyes; ezert
      hasznalat elott `assert_rectangular` fut.
    """
    d = df.copy()

    d["l_appl"] = np.log(d["appl_total"].replace(0, np.nan))
    d["l_applG"] = np.log(d["appl_G"].replace(0, np.nan))
    d["l_applU"] = np.log(d["appl_U"].replace(0, np.nan))
    d["l_stock"] = np.log1p(d["refugees_stock"])

    d["l_arms"] = np.log1p(d["nisat_sa_usd_import"])
    d["l_cw"] = np.log1p(d["sipri_tiv_cw"])
    d["l_noncw"] = np.log1p(d["sipri_tiv_noncw"])
    d["l_tiv"] = np.log1p(d["sipri_tiv_import"])
    for src in ("oecd", "rus", "chn", "other"):
        d[f"l_arms_{src}"] = np.log1p(d[f"nisat_sa_{src}"])

    # UCDP GED eroszak-intenzitas. Hianyzo ertek nincs (a ledger szerint a
    # hianyzo = 0, mert a GED 1989-2025 kozott fut es a panel bele esik).
    d["l_ged"] = np.log1p(d["ged_deaths_best"])
    d["l_ged_civ"] = np.log1p(d["ged_deaths_civilians"])
    d["l_ged_sb"] = np.log1p(d["ged_deaths_state_based"])
    d["l_ged_os"] = np.log1p(d["ged_deaths_onesided"])
    d["l_ged_cum"] = np.log1p(d["ged_deaths_cum"])

    d["l_pop"] = np.log(d["pop"])
    d["l_gdppc1"] = np.log(d["gdppc_lag1"])

    # a tukor-hiany jelzoje: a 0-vs-NaN dontes robusztussagi valtozatahoz
    d["d_none"] = (d["nisat_sa_usd_import_src"] == "none").astype(int)
    d["l_arms_zero"] = np.where(d["d_none"] == 1, 0.0, d["l_arms"])

    g = d.groupby("iso3", sort=False)
    for k in range(1, max_lag + 1):
        d[f"l_arms_l{k}"] = g["l_arms"].shift(k)
        d[f"l_cw_l{k}"] = g["l_cw"].shift(k)
        d[f"l_arms_zero_l{k}"] = g["l_arms_zero"].shift(k)
        d[f"d_none_l{k}"] = g["d_none"].shift(k)
        for v in ("l_ged", "l_ged_civ", "l_ged_sb", "l_ged_os", "l_ged_cum"):
            d[f"{v}_l{k}"] = g[v].shift(k)
    d["l_arms_f1"] = g["l_arms"].shift(-1)       # placebo: t+1
    d["l_cw_f1"] = g["l_cw"].shift(-1)
    return d


# ----------------------------------------------------------------- becslok

def _panelize(d: pd.DataFrame, cols: list) -> pd.DataFrame:
    sub = d.dropna(subset=cols).copy()
    sub["_t"] = sub["year"]
    return sub.set_index(["iso3", "_t"])


def _se(res, v):
    if hasattr(res, "std_errors"):
        return float(res.std_errors[v])
    return float(res.bse[v])


def fe_fit(d: pd.DataFrame, y: str, xs: list, *, entity: bool = True,
           time: bool = True, cluster: bool = True, label: str = "") -> dict:
    """Fix hatasu (within) becsles klaszter-robusztus SE-vel.

    A konstanst nem adjuk hozza: ket oldali fix hatas mellett az orszag- es
    ev-hatasokba olvad.

    R2-kent a `rsquared`-et adjuk vissza (a ket oldali demeanelés UTANI
    illeszkedes), nem a `rsquared_within`-t: az utobbi ket oldali fix hatas
    mellett mas transzformaciohoz kepest szamol, es negativ lehet.
    """
    p = _panelize(d, [y] + xs)
    mod = PanelOLS(p[y], p[xs], entity_effects=entity, time_effects=time,
                   drop_absorbed=True)
    res = (mod.fit(cov_type="clustered", cluster_entity=True) if cluster
           else mod.fit(cov_type="unadjusted"))
    return {
        "label": label or f"FE {y} ~ {xs[0]}",
        "res": res, "y": y, "xs": xs, "N": int(res.nobs),
        "n_orszag": int(p.index.get_level_values(0).nunique()),
        "r2": float(res.rsquared),
        "r2_inclusive": float(res.rsquared_inclusive),
    }


def pooled_fit(d: pd.DataFrame, y: str, xs: list, *, time: bool = True,
               label: str = "") -> dict:
    """Pooled OLS (legfeljebb ev-hatassal): az a_i a hibatagban marad."""
    p = _panelize(d, [y] + xs)
    mod = PanelOLS(p[y], sm.add_constant(p[xs]), entity_effects=False,
                   time_effects=time, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    return {"label": label or f"Pooled {y}", "res": res, "y": y, "xs": xs,
            "N": int(res.nobs),
            "n_orszag": int(p.index.get_level_values(0).nunique()),
            "r2": float(res.rsquared),
            "r2_inclusive": float(res.rsquared_inclusive)}


def fd_fit(d: pd.DataFrame, y: str, xs: list, *, label: str = "") -> dict:
    """First-difference becsles ev-dummykkal (Wooldridge 13.5).

    Az orszag-hatas a differenciaban kiesik, ezert `entity_effects=False`:
    orszag-hatast ide hozzaadni orszagspecifikus *trendet* jelentene a
    szint-egyenletben.
    """
    cols = [y] + xs
    dd = d.sort_values(["iso3", "year"]).copy()
    g = dd.groupby("iso3", sort=False)
    gap = g["year"].diff()
    for c in cols:
        dd[f"D_{c}"] = g[c].diff()
        dd.loc[gap != 1, f"D_{c}"] = np.nan
    dcols = [f"D_{c}" for c in cols]
    p = _panelize(dd, dcols)
    mod = PanelOLS(p[dcols[0]], p[dcols[1:]], entity_effects=False,
                   time_effects=True, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    return {"label": label or f"FD {y}", "res": res, "y": dcols[0],
            "xs": dcols[1:], "N": int(res.nobs),
            "n_orszag": int(p.index.get_level_values(0).nunique()),
            "r2": float(res.rsquared),
            "r2_inclusive": float(res.rsquared_inclusive)}


def ppml_fit(d: pd.DataFrame, y: str, xs: list, *, label: str = "") -> dict:
    """Poisson QMLE orszag- es ev-dummykkal, klaszter-robusztus SE-vel.

    Wooldridge 17.3: a Poisson QMLE a feltetelese atlagra konzisztens akkor is,
    ha a Poisson szorasfeltevese hamis; csak a SE-t kell robusztusitani. Ezert
    hasznalhato a panel extrem tulszorasa (var/mean >> 1) mellett is. A Poisson
    az egyetlen nemlinearis modell, ahol az orszag-dummyk fix T mellett sem
    okoznak inkonzisztenciat.
    """
    sub = d.dropna(subset=[y] + xs).copy()
    D = pd.concat(
        [sub[xs].astype(float),
         pd.get_dummies(sub["iso3"], prefix="c", drop_first=True, dtype=float),
         pd.get_dummies(sub["year"], prefix="y", drop_first=True, dtype=float)],
        axis=1)
    mod = sm.GLM(sub[y].astype(float), sm.add_constant(D),
                 family=sm.families.Poisson())
    res = mod.fit(cov_type="cluster", cov_kwds={"groups": sub["iso3"]})
    return {"label": label or f"PPML {y}", "res": res, "y": y, "xs": xs,
            "N": int(res.nobs), "n_orszag": int(sub["iso3"].nunique()),
            "r2": np.nan, "r2_inclusive": np.nan}


# ------------------------------------------------------------- interakcio

def add_interaction(d: pd.DataFrame, x: str, mod: str, *,
                    center: bool = True, suffix: str = "") -> tuple:
    """x * moderator interakcios tag, a moderatort kozepre tolva.

    A kozepre tolas miatt az `x` fohatasa a moderator ATLAGANAL ervenyes
    parcialis hatas, nem a moderator = 0 (ertelmetlen) pontjaban.

    Visszaad: (bovitett DataFrame, [x, mod_c, interakcio] nevek)

    FIGYELEM az ertelmezesnel: ha a moderator maga is a kezeles kovetkezmenye
    (a GED-haláleset az), akkor az interakcio LEIRO heterogenitas, nem oksagi
    moderacio -- kezeles utani valtozora bontani a mintat nem oksagi muvelet.
    Idoben allando moderator eseten a fohatast az orszag-FE elnyeli, az
    interakcio viszont azonosithato.
    """
    out = d.copy()
    name = suffix or f"{x}_X_{mod}"
    mc = f"{mod}_c"
    out[mc] = out[mod] - out[mod].mean() if center else out[mod]
    out[name] = out[x] * out[mc]
    return out, [x, mc, name]


def country_constant(d: pd.DataFrame, col: str, *, how: str = "mean",
                     name: str = None) -> pd.DataFrame:
    """Idoben allando orszagjellemzo kepzese (moderatorhoz).

    `how='mean'` a teljes ablak atlaga, `how='first'` az elso ev erteke.
    Idoben allando lévén az orszag-FE a fohatasat elnyeli.
    """
    out = d.copy()
    nm = name or f"{col}_{how}"
    if how == "first":
        base = out.sort_values("year").groupby("iso3")[col].first()
    else:
        base = out.groupby("iso3")[col].mean()
    out[nm] = out["iso3"].map(base)
    return out


# ------------------------------------------------------- RE vs FE: Mundlak

def mundlak_test(d: pd.DataFrame, y: str, xs: list) -> dict:
    """Korrelalt random hatas (CRE) regresszio, Wooldridge 14.3.

    A modell y-t x-re ES x orszag-atlagaira regresszalja. Ha az atlagok
    egyuttesen szignifikansak, a Cov(a_i, x_it) = 0 feltevés elvetheto, tehat a
    RE inkonzisztens es az FE a helyes becslo. A klasszikus Hausman-teszt
    homoszkedaszticitast es RE-hatasossagot feltételez; a CRE-regresszio
    klaszter-robusztus SE-vel is ervenyes, ezert ezt hasznaljuk.
    """
    sub = d.dropna(subset=[y] + xs).copy()
    bars = []
    for c in xs:
        bn = f"{c}_bar"
        sub[bn] = sub.groupby("iso3")[c].transform("mean")
        bars.append(bn)
    sub["_t"] = sub["year"]
    p = sub.set_index(["iso3", "_t"])
    res = RandomEffects(p[y], sm.add_constant(p[xs + bars])).fit(
        cov_type="clustered", cluster_entity=True)

    names = list(res.params.index)
    idx = [names.index(b) for b in bars]
    b = res.params.values[idx]
    V = np.asarray(res.cov)[np.ix_(idx, idx)]
    wald = float(b @ np.linalg.solve(V, b))
    pval = float(stats.chi2.sf(wald, len(idx)))
    return {"res": res, "bar_names": bars, "wald": wald, "df": len(idx),
            "p": pval, "N": int(res.nobs), "elvetjuk_RE": pval < 0.05}


# ---------------------------------------------- megosztott lag es az LRP

def lrp(fit: dict, lag_vars: list) -> dict:
    """Hosszu tavu propenzitas: a lag-egyutthatok osszege es annak SE-je.

    Wooldridge 10.2: a megosztott lag modellben az erdekes objektum nem az
    egyedi egyutthato, hanem azok osszege.
    """
    res = fit["res"]
    names = list(res.params.index)
    idx = [names.index(v) for v in lag_vars]
    b = res.params.values[idx]
    V = np.asarray(res.cov)[np.ix_(idx, idx)]
    ones = np.ones(len(idx))
    est = float(ones @ b)
    se = float(np.sqrt(ones @ V @ ones))
    return {"lrp": est, "se": se, "t": est / se if se else np.nan,
            "ci_low": est - 1.96 * se, "ci_high": est + 1.96 * se,
            "mde": MDE_FACTOR * se,
            "tagok": {k: round(float(v), 5) for k, v in zip(lag_vars, b)}}


# ----------------------------------------------------------- diagnosztikak

def within_between(d: pd.DataFrame, cols: list) -> pd.DataFrame:
    rows = []
    for c in cols:
        t = d.dropna(subset=[c])
        gm = t.groupby("iso3")[c].transform("mean")
        w = (t[c] - gm).std(ddof=1)
        b = gm.std(ddof=1)
        rows.append({"valtozo": c, "N": len(t), "SD": t[c].std(ddof=1),
                     "between_SD": b, "within_SD": w,
                     "within_reszarany": w ** 2 / (w ** 2 + b ** 2)})
    return pd.DataFrame(rows).set_index("valtozo").round(3)


def within_ar1(d: pd.DataFrame, cols: list) -> pd.DataFrame:
    """Orszagon belul demeanelt AR(1): az FE/FD valasztas empirikus alapja.

    rho ~ 0  -> a hibatag soros korrelacio nelkuli, az FE hatasosabb
    rho ~ 1  -> a hibatag random walk, az FD hatasosabb   (Wooldridge 13.5)
    """
    rows = []
    for c in cols:
        t = d.dropna(subset=[c]).sort_values(["iso3", "year"]).copy()
        t["_dm"] = t[c] - t.groupby("iso3")[c].transform("mean")
        t["_lag"] = t.groupby("iso3")["_dm"].shift(1)
        t.loc[t.groupby("iso3")["year"].diff() != 1, "_lag"] = np.nan
        t = t.dropna(subset=["_dm", "_lag"])
        rho = np.polyfit(t["_lag"], t["_dm"], 1)[0] if len(t) > 10 else np.nan
        rows.append({"valtozo": c, "N": len(t), "within_AR1": round(rho, 3)})
    return pd.DataFrame(rows).set_index("valtozo")


def two_way_demean(d: pd.DataFrame, cols: list, iters: int = 15) -> pd.DataFrame:
    t = d.dropna(subset=cols).copy()
    for _ in range(iters):
        for c in cols:
            t[c] = t[c] - t.groupby("iso3")[c].transform("mean")
            t[c] = t[c] - t.groupby("year")[c].transform("mean")
    return t


def leverage(d: pd.DataFrame, y: str, xs: list, top: int = 20) -> dict:
    """Mennyire keves megfigyeles hordozza az azonosito variaciot?

    Wooldridge 9.5: kilogo megfigyelesek mellett a becslest velük es nelkulük
    is kozolni kell.
    """
    t = two_way_demean(d, [y] + xs)
    sq = (t[y] ** 2).sort_values(ascending=False)
    head = sq.head(top)
    obs = t.loc[head.index, ["iso3", "year"]].copy()
    obs["suly"] = (head / sq.sum()).values
    return {"top_share": float(head.sum() / sq.sum()),
            "top_obs": obs.reset_index(drop=True),
            "drop_index": head.index}


def xsec_dependence(d: pd.DataFrame, col: str) -> dict:
    """Atlagos paros korrelacio orszagok kozott, ev-hatas elott es utan.

    Ha az ev-hatas levonasa utan kozel nullara esik, akkor az ev-dummyk
    elnyelik a kozos sokkokat, es nincs szukseg Driscoll-Kraay SE-re.
    """
    w = d.dropna(subset=[col]).copy()
    w["a"] = w[col] - w.groupby("iso3")[col].transform("mean")
    w["b"] = w["a"] - w.groupby("year")["a"].transform("mean")
    out = {}
    for key, c in (("ev_hatas_elott", "a"), ("ev_hatas_utan", "b")):
        C = w.pivot_table(index="year", columns="iso3", values=c).corr(
            min_periods=10).values
        v = C[np.triu_indices_from(C, 1)]
        v = v[~np.isnan(v)]
        out[key] = float(v.mean())
    return out


# ------------------------------------------------------------ eredmenytabla

def tidy(fit: dict, keep: list = None) -> pd.DataFrame:
    res = fit["res"]
    keep = keep or fit["xs"]
    rows = []
    for v in keep:
        if v not in res.params.index:
            rows.append({"valtozo": v})
            continue
        b = float(res.params[v])
        se = _se(res, v)
        rows.append({"valtozo": v, "b": b, "se": se, "t": b / se,
                     "p": float(res.pvalues[v]),
                     "CI_alsó": b - 1.96 * se, "CI_felső": b + 1.96 * se,
                     "MDE": MDE_FACTOR * se})
    return pd.DataFrame(rows).set_index("valtozo").round(4)


def _resolve_focus(res, focus: str, alias: dict = None):
    """A fokuszvaltozo neve specifikaciorol specifikaciora valtozhat.

    Az FD-becsles `D_` elotagot tesz ra, a placebo pedig a `_f1` valtozatot
    hasznalja. Igy a compare() tabla nem NaN-t ad, hanem megmutatja, melyik
    valtozot olvasta ki -- ami fontos, mert az FD es a placebo NEM ugyanazt a
    parametert becsli, mint a fospecifikacio.
    """
    alias = alias or {}
    jeloltek = [alias.get(focus), focus, f"D_{focus}"]
    for v in jeloltek:
        if v and v in res.params.index:
            return v
    return None


def compare(fits: list, focus: str, alias: dict = None) -> pd.DataFrame:
    """Specifikaciok egymas melletti osszevetese egy fokuszvaltozora.

    `alias`: {fit_label: valtozonev} -- ha egy specifikacio mas nevu valtozoval
    meri ugyanazt (pl. a placebo az `l_arms_f1`-gyel).
    """
    alias = alias or {}
    rows = []
    for f in fits:
        res = f["res"]
        v = _resolve_focus(res, focus, {focus: alias.get(f["label"])})
        if v is None:
            b, se = np.nan, np.nan
        else:
            b, se = float(res.params[v]), _se(res, v)
        rows.append({"specifikáció": f["label"], "változó": v or "—",
                     "N": f["N"], "ország": f["n_orszag"], "b": b, "se": se,
                     "t": b / se if se else np.nan,
                     "CI_alsó": b - 1.96 * se, "CI_felső": b + 1.96 * se,
                     "MDE": MDE_FACTOR * se})
    return pd.DataFrame(rows).set_index("specifikáció").round(4)


# ------------------------------------------------- wild cluster bootstrap

def wild_cluster_bootstrap(d: pd.DataFrame, y: str, xs: list, focus: str, *,
                           B: int = 999, seed: int = 42, entity: bool = True,
                           time: bool = True) -> dict:
    """Wild cluster bootstrap-t a nullhipotezis alatt (Cameron-Gelbach-Miller 2008).

    A panel 46 klasztere (orszag) a klaszter-robusztus SE aszimptotikajanak also
    szelen van, ezert a fokuszvaltozo szignifikanciajat a t-statisztika bootstrap
    referenciaeloszlasahoz is meri, nem csak a normalishoz.

    Eljaras: a focus-valtozo nelkuli (restricted) becsles illesztett ertekeire --
    a fix hatasokat is beleertve -- klaszter-szintu Rademacher sulyokkal
    ujragenerlja a celvaltozot, majd minden ismetlesben a TELJES modellt becsli
    ujra, es a focus klaszterezett t-statisztikajat gyujti. A nullat igy a
    generalo folyamat erositi meg (restricted bootstrap), ami keves klaszter
    mellett a jobban mukodo valtozat.

    p-ertek: (1 + #{|t*| >= |t|}) / (B + 1), ketoldali.
    """
    p = _panelize(d, [y] + xs)
    rest = [c for c in xs if c != focus]
    if len(rest) == len(xs):
        raise ValueError(f"{focus} nincs a magyarazo valtozok kozott")

    def _fit(target):
        return PanelOLS(target, p[xs], entity_effects=entity, time_effects=time,
                        drop_absorbed=True).fit(cov_type="clustered",
                                                cluster_entity=True)

    full = _fit(p[y])
    b_hat = float(full.params[focus])
    se_hat = float(full.std_errors[focus])
    t_hat = b_hat / se_hat

    r0 = PanelOLS(p[y], p[rest], entity_effects=entity, time_effects=time,
                  drop_absorbed=True).fit(cov_type="clustered", cluster_entity=True)
    u = np.asarray(r0.resids, dtype=float).ravel()
    # a fix hatasokkal egyutt vett illesztett ertek: y - idioszinkratikus maradek
    y_restricted = np.asarray(p[y], dtype=float).ravel() - u

    clusters = p.index.get_level_values(0).to_numpy()
    codes, uniq = pd.factorize(clusters)
    rng = np.random.default_rng(seed)

    t_star = np.empty(B)
    for i in range(B):
        w = rng.choice((-1.0, 1.0), size=len(uniq))[codes]
        boot = pd.Series(y_restricted + w * u, index=p.index, name=y)
        res = _fit(boot)
        t_star[i] = float(res.params[focus]) / float(res.std_errors[focus])

    extreme = int((np.abs(t_star) >= abs(t_hat)).sum())
    p_boot = (1 + extreme) / (B + 1)
    crit = float(np.quantile(np.abs(t_star), 0.95))
    return {
        "focus": focus, "y": y, "N": int(full.nobs), "klaszter": int(len(uniq)),
        "B": B, "b": b_hat, "se": se_hat, "t": t_hat,
        "p_normalis": float(full.pvalues[focus]), "p_bootstrap": p_boot,
        "t_krit_95": crit,
        "CI_alsó": b_hat - crit * se_hat, "CI_felső": b_hat + crit * se_hat,
        "t_star": t_star,
    }
