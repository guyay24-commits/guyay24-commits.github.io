#!/usr/bin/env python3
"""Build the data object (D) for this report's charts straight from the research CSVs.

Every number drawn in charts.js comes from here, read from
research-posts-pipeline/workspace/2026-12-market-pricing-2027/02_data/ (pipeline commit in viz.json).
A few values exist only in the analysis files (not as CSV fields); they are marked ANALYSIS with the file and §.
Usage: python3 make_data.py <path-to-research-workspace>  → prints JSON, pasted into charts.js by build_charts.py
"""
import csv
import json
import sys
from pathlib import Path

ws = Path(sys.argv[1])
T = ws / "02_data" / "tables"


def rows(name, enc="utf-8-sig"):
    return list(csv.DictReader(open(T / name, encoding=enc)))


def f(x, n=2):
    return round(float(x), n)


D = {}

# viz_01 · Basel credit gap (bis_credit_gdp_fred.csv)
bis = [r for r in rows("bis_credit_gdp_fred.csv") if r["IL_basel_credit_gap"]]
D["gap"] = [[r["date"][:7], f(r["IL_basel_credit_gap"]), f(r["US_basel_credit_gap"])] for r in bis]

# viz_02 · foreign flows, sum of 2026Q2+Q3, $bn (boi_bop_foreign_flows_q.csv)
bop = {r["quarter"]: r for r in rows("boi_bop_foreign_flows_q.csv")}
s = lambda k: round((float(bop["2026Q2"][k]) + float(bop["2026Q3"][k])) / 1000, 2)
D["flows"] = [
    ["השקעות ישירות", s("BOP_N41100N3_Q"), "long"],
    ["אג״ח ממשלה", s("BOP_N4310N93_Q"), "long"],
    ["מניות", s("BOP_N47210N3_Q"), "other"],
    ["מק״מ", s("BOP_N4440003_Q"), "short"],
]

# viz_03 · rate paths
pi = {r["אופק"]: r for r in rows("pricing_accuracy_il__priced_today.csv")}
pu = {r["תקופה"]: r for r in rows("priced_path_us.csv")}
sep = {r["variable"]: r for r in rows("fomc_sep_2026_12_official.csv")}
oq = [r for r in rows("oecd_eo_quarterly.csv") if r.get("MEASURE") == "IRS"]
oa = {(r["REF_AREA"], r["TIME_PERIOD"]): float(r["OBS_VALUE"]) for r in rows("oecd_eo_annual.csv") if r.get("MEASURE") == "IRS"}
t5 = {r["measure"]: r for r in rows("t05_fx_hedging_cost_approx_v2.csv")}
il_oecd_q13 = round(sum(float(r["OBS_VALUE"]) for r in oq if r["REF_AREA"] == "ISR" and r["TIME_PERIOD"] in ("2027-Q1", "2027-Q2", "2027-Q3")) / 3, 3)
D["rates"] = {
    "il": {
        "now": 3.25,  # BOI policy rate (t05 il_rate_pct)
        "mkt27": f(pi["12ח' (ממוצע)"]["מתומחר (רציף) %"], 3),
        "boi27": 3.00,  # t01: 3.25 + change_pp −0.25 (Q3 2027 average)
        "oecd27": il_oecd_q13,
        "oecd28": round(oa[("ISR", "2028")], 2),
    },
    "us": {
        "now": float(t5["policy_rate_today"]["us_rate_pct"]),
        "mkt27": [4.65, round(float(t5["policy_rate_today"]["us_rate_pct"]) + float(pu["6ח'→1ש'"]["שינוי מגולם מול העוגן (נ\"א)"]), 2)],  # ANALYSIS 03_bonds_us.md §0: EFFR-equivalent 4.65–4.73 (two anchor methods); upper = 4.14 + 0.587
        "fed27": float(sep["Federal funds rate"]["y2027_median"]),
        "fed28": float(sep["Federal funds rate"]["y2028_median"]),
        "oecd27": round(oa[("USA", "2027")], 2),
        "oecd28": round(oa[("USA", "2028")], 2),
        "fwd28": f(pu["1ש'→2ש'"]["ריבית קדימה (רציף) %"], 2),
        "exp28": 4.52,  # ANALYSIS 02_data/analysis/03_bonds_us.md §0 §4.ד (NY Fed ACM clean expectation)
    },
}

# viz_05 · hedging cost scenarios (t05_fx_hedging_cost_approx_v2.csv, active rows only)
h = lambda k: float(t5[k]["approx_annual_hedging_cost_usd_assets_pp"])
D["hedge"] = {
    "now": h("policy_rate_today"),
    "mid": h("priced_12m_avg_consistent_basis"),
    "lo": 1.3, "hi": 1.6,  # range_2027 row: "1.3-1.6"
    "bill1y": h("bills_1y_quoted"),
    "boiUp": h("scenario_B_hike_mid_period"),
    "boiDn": h("scenario_C_cut_mid_period"),
    "fedOecd": h("scenario_A_with_Fed_per_OECD"),
}

# viz_06 · β VIX by regime (spillover__regime_regressions.csv rows 12–14)
sp = [r for r in rows("spillover__regime_regressions.csv") if r["משוואה"].startswith("דולר-שקל") and r["תקופה"] != "מלא"]
D["vix"] = [[r["תקופה"], float(r["β VIX"]), float(r["t VIX"]), int(r["n"])] for r in sp]

# viz_07 · wave-2 decomposition, log % (analysis/runs/15b_events_sectors_credit/wave2_decomp.csv)
wd = {r["סדרה"]: r for r in csv.DictReader(open(ws / "02_data/analysis/runs/15b_events_sectors_credit/wave2_decomp.csv", encoding="utf-8-sig"))}
order = [("ת\"א בנקים-5 %", "בנקים־5"), ("ת\"א-35 %", "ת״א־35"), ("ת\"א-90 %", "ת״א־90"), ("ת\"א-נדל\"ן %", "נדל״ן"), ("ת\"א טכנולוגיה %", "טכנולוגיה"), ("NASDAQCOM %", "נאסד״ק")]
D["wave"] = [[lab, float(wd[k]["total"]), float(wd[k]["in_events"]), float(wd[k]["outside"])] for k, lab in order]

# viz_08 · domestic redemptions, ₪bn (fiscal_il__domestic_redemptions.csv)
red = {r["LINKAGETYPES"]: r for r in rows("fiscal_il__domestic_redemptions.csv", "utf-8-sig")}
seg = [("לא צמוד", "t"), ("צמוד למדד המחירים", "a"), ("פנסיה", "a2"), ("חברות ביטוח", "m")]
D["red"] = {
    "last": [[k, round(float(red[k]["12 ח' אחרונים (בפועל)"]) / 1000, 2), c] for k, c in seg],
    "next": [[k, round(float(red[k]["12 ח' הבאים (תחזית)"]) / 1000, 2), c] for k, c in seg],
    "chg": [round((float(red[k]["12 ח' הבאים (תחזית)"]) / float(red[k]["12 ח' אחרונים (בפועל)"]) - 1) * 100, 1) for k, _ in seg],
}

# hero · percentiles quoted in the report (each from its analysis module; see body text)
D["pct"] = [
    ["מרווח תל בונד 60 צמוד", 4, 1],
    ["פרמיית סיכון, מניות ארה״ב", 4, 1],
    ["מרווח 10ש׳ ישראל פחות ארה״ב", 6, 0],
    ["מרווח Baa, ארה״ב", 10, 1],
    ["ציפיות אינפלציה 5–10ש׳, ישראל", 20, 0],
    ["פרמיית טווח 10ש׳, ישראל", 58, 1],
    ["סיכון גיאופוליטי", 89, 0],
    ["ריבית ריאלית 10ש׳, ארה״ב", 99, 0],
]

print(json.dumps(D, ensure_ascii=False, separators=(",", ":")))
