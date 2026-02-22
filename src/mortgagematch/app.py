"""
HMDA Illinois 2024 — Folium Choropleth Map Builder
====================================================
Запусти этот скрипт локально:

    pip install pandas folium requests branca
    python build_map.py

Создаст файл: index.html (полный дашборд с интерактивной folium-картой)

Требует: hmda_il_2024_core.csv в той же папке
"""

import pandas as pd
import folium
from folium import GeoJson, Choropleth
from folium.plugins import FloatImage
import json
import requests
import branca.colormap as cm
import os

# ── Конфигурация ──────────────────────────────────────────────────────────────
CSV_PATH    = '/Users/anurbekov/capp30122/project/project-data-4-decisions/src/data/processed/hmda_il_2024_core.csv'
OUTPUT_HTML = "index.html"

# Illinois counties GeoJSON (US Census Bureau TIGER)
GEOJSON_URL = (
    "https://raw.githubusercontent.com/plotly/datasets/master/"
    "geojson-counties-fips.json"
)
GEOJSON_CACHE = "counties_fips.geojson"

# ── FIPS → County name ────────────────────────────────────────────────────────
COUNTY_MAP = {
    "17001":"Adams","17003":"Alexander","17005":"Bond","17007":"Boone",
    "17009":"Brown","17011":"Bureau","17013":"Calhoun","17015":"Carroll",
    "17017":"Cass","17019":"Champaign","17021":"Christian","17023":"Clark",
    "17025":"Clay","17027":"Clinton","17029":"Coles","17031":"Cook",
    "17033":"Crawford","17035":"Cumberland","17037":"DeKalb","17039":"DeWitt",
    "17041":"Douglas","17043":"DuPage","17045":"Edgar","17047":"Edwards",
    "17049":"Effingham","17051":"Fayette","17053":"Ford","17055":"Franklin",
    "17057":"Fulton","17059":"Gallatin","17061":"Greene","17063":"Grundy",
    "17065":"Hamilton","17067":"Hancock","17069":"Hardin","17071":"Henderson",
    "17073":"Henry","17075":"Iroquois","17077":"Jackson","17079":"Jasper",
    "17081":"Jefferson","17083":"Jefferson","17085":"Jersey","17087":"Jo Daviess",
    "17089":"Kane","17091":"Kankakee","17093":"Kendall","17095":"Knox",
    "17097":"Lake","17099":"LaSalle","17101":"Lawrence","17103":"Lee",
    "17105":"Livingston","17107":"Logan","17109":"McDonough","17111":"McHenry",
    "17113":"McLean","17115":"Macon","17117":"Macoupin","17119":"Madison",
    "17121":"Marion","17123":"Marshall","17125":"Mason","17127":"Massac",
    "17129":"Menard","17131":"Mercer","17133":"Monroe","17135":"Montgomery",
    "17137":"Morgan","17139":"Moultrie","17141":"Ogle","17143":"Peoria",
    "17145":"Piatt","17147":"Pike","17149":"Pope","17151":"Pulaski",
    "17153":"Putnam","17155":"Richland","17157":"Randolph","17159":"Rock Island",
    "17161":"Rock Island","17163":"St. Clair","17165":"Saline","17167":"Sangamon",
    "17169":"Schuyler","17171":"Scott","17173":"Shelby","17175":"Stark",
    "17177":"Stephenson","17179":"Tazewell","17181":"Union","17183":"Vermilion",
    "17185":"Wabash","17187":"Warren","17189":"Washington","17191":"Wayne",
    "17193":"White","17195":"Whiteside","17197":"Will","17199":"Woodford",
    "17201":"Winnebago",
}

LOAN_PURPOSE_MAP = {
    1:"Home Purchase", 2:"Home Improvement",
    31:"Refinance", 32:"Cash-out Refinance",
    4:"Other", 5:"Other"
}


# ─────────────────────────────────────────────────────────────────────────────
def load_and_process_csv(path):
    print(f"📂  Reading {path}...")
    df = pd.read_csv(path)
    print(f"    {len(df):,} rows")

    df["county_name"] = df["county_code"].astype(str).map(COUNTY_MAP).fillna("Unknown")
    df["loan_purpose_name"] = df["loan_purpose"].map(LOAN_PURPOSE_MAP).fillna("Other")

    # County aggregation
    county = (
        df[df["county_name"] != "Unknown"]
        .groupby(["county_code", "county_name"])
        .agg(
            total    = ("outcome_binary", "count"),
            approved = ("outcome_binary", "sum"),
            avg_loan = ("loan_amount",    "mean"),
            avg_income = ("income",       "mean"),
        )
        .reset_index()
    )
    county["denied"]        = county["total"] - county["approved"]
    county["approval_rate"] = (county["approved"] / county["total"] * 100).round(1)
    county["denial_rate"]   = (county["denied"]   / county["total"] * 100).round(1)
    county["avg_loan_k"]    = (county["avg_loan"]   / 1000).round(1)
    county["GEOID"]         = county["county_code"].astype(str)

    # Summary stats
    total    = len(df)
    approved = int(df["outcome_binary"].sum())
    summary  = {
        "total":         total,
        "approved":      approved,
        "denied":        total - approved,
        "approval_rate": round(approved / total * 100, 1),
        "avg_loan_k":    round(df["loan_amount"].mean() / 1000, 0),
    }

    # Purpose breakdown
    purpose = (
        df.groupby("loan_purpose_name")
        .agg(total=("outcome_binary","count"), approved=("outcome_binary","sum"))
        .reset_index()
    )
    purpose["approval_rate"] = (purpose["approved"] / purpose["total"] * 100).round(1)

    # Income breakdown
    income = (
        df.groupby("income_band")
        .agg(total=("outcome_binary","count"), approved=("outcome_binary","sum"))
        .reset_index()
    )
    income["approval_rate"] = (income["approved"] / income["total"] * 100).round(1)
    order = ["<50k","50-100k","100-150k","150k+"]
    income["_o"] = income["income_band"].map({v:i for i,v in enumerate(order)})
    income = income.sort_values("_o").drop("_o", axis=1)

    # Loan amount band
    loan_band = (
        df.groupby("loan_amount_band")
        .agg(total=("outcome_binary","count"), approved=("outcome_binary","sum"))
        .reset_index()
    )
    loan_band["approval_rate"] = (loan_band["approved"] / loan_band["total"] * 100).round(1)

    return county, summary, purpose, income, loan_band


def load_geojson(url, cache_path):
    if os.path.exists(cache_path):
        print(f"📦  Using cached GeoJSON: {cache_path}")
        with open(cache_path) as f:
            return json.load(f)
    print(f"🌐  Downloading GeoJSON from Census...")
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()
    # Filter only Illinois (state FIPS prefix 17)
    data["features"] = [
        feat for feat in data["features"]
        if feat["id"].startswith("17")
    ]
    with open(cache_path, "w") as f:
        json.dump(data, f)
    print(f"    {len(data['features'])} IL counties saved to cache")
    return data


def build_folium_map(county_df, geojson):
    """Build a Folium choropleth map and return the HTML string."""

    # Merge data into lookup dict for tooltip
    county_lookup = {}
    for _, r in county_df.iterrows():
        county_lookup[r["GEOID"]] = r.to_dict()

    # Color scale
    colormap = cm.LinearColormap(
        colors=["#c0392b", "#e8c46a", "#4a7c59"],
        vmin=county_df["approval_rate"].min(),
        vmax=county_df["approval_rate"].max(),
        caption="Loan Approval Rate (%)",
    )

    m = folium.Map(
        location=[40.0, -89.3],
        zoom_start=7,
        tiles="CartoDB positron",
        prefer_canvas=True,
    )

    # Choropleth layer
    Choropleth(
        geo_data=geojson,
        data=county_df,
        columns=["GEOID", "approval_rate"],
        key_on="feature.id",
        fill_color="RdYlGn",
        fill_opacity=0.78,
        line_opacity=0.4,
        line_color="#333",
        line_weight=0.8,
        legend_name="Loan Approval Rate (%)",
        nan_fill_color="#cccccc",
        highlight=True,
    ).add_to(m)

    # Interactive tooltips via GeoJson overlay
    def style_fn(feature):
        fips = feature.get("id", "")
        row  = county_lookup.get(fips, {})
        rate = row.get("approval_rate", 0)
        return {
            "fillColor":   colormap(rate) if rate else "#ccc",
            "color":       "#333",
            "weight":      0.8,
            "fillOpacity": 0.78,
        }

    def highlight_fn(feature):
        return {"weight": 2.5, "color": "#0d0d0f", "fillOpacity": 0.9}

    GeoJson(
        geojson,
        style_function=style_fn,
        highlight_function=highlight_fn,
        tooltip=folium.GeoJsonTooltip(
            fields=[],        # we build custom HTML below
            aliases=[],
            localize=True,
        ),
    ).add_to(m)

    # Popup + tooltip with rich content
    for feature in geojson["features"]:
        fips = feature.get("id","")
        row  = county_lookup.get(fips, {})
        if not row:
            continue
        name      = row.get("county_name", fips)
        total     = int(row.get("total", 0))
        approved  = int(row.get("approved", 0))
        denied    = int(row.get("denied", 0))
        rate      = row.get("approval_rate", 0)
        denial    = row.get("denial_rate", 0)
        avg_loan  = row.get("avg_loan_k", 0)

        rate_color = "#4a7c59" if rate >= 80 else "#d4890a" if rate >= 70 else "#c0392b"
        bar_w = int(rate)

        popup_html = f"""
        <div style="font-family:'DM Sans',sans-serif;min-width:220px;padding:4px">
          <div style="font-family:'Georgia',serif;font-size:1.1rem;font-weight:bold;
                      border-bottom:2px solid {rate_color};padding-bottom:6px;margin-bottom:8px">
            {name} County
          </div>
          <div style="display:flex;justify-content:space-between;margin-bottom:6px">
            <span style="font-size:0.75rem;color:#888">APPROVAL RATE</span>
            <span style="font-weight:bold;color:{rate_color};font-size:1rem">{rate}%</span>
          </div>
          <div style="background:#eee;height:8px;border-radius:4px;margin-bottom:10px">
            <div style="background:{rate_color};width:{bar_w}%;height:8px;border-radius:4px"></div>
          </div>
          <table style="width:100%;font-size:0.78rem;border-collapse:collapse">
            <tr><td style="color:#888;padding:2px 0">Total Applications</td>
                <td style="text-align:right;font-weight:500">{total:,}</td></tr>
            <tr><td style="color:#4a7c59;padding:2px 0">✓ Approved</td>
                <td style="text-align:right;color:#4a7c59">{approved:,}</td></tr>
            <tr><td style="color:#c0392b;padding:2px 0">✗ Denied</td>
                <td style="text-align:right;color:#c0392b">{denied:,} ({denial}%)</td></tr>
            <tr><td style="color:#888;padding:2px 0">Avg Loan Amount</td>
                <td style="text-align:right">${avg_loan:.0f}k</td></tr>
          </table>
        </div>
        """

        # Add a circle marker at centroid (approximate from feature bbox)
        coords = feature["geometry"]["coordinates"]
        # Flatten for centroid approximation
        def flatten(c):
            if isinstance(c[0], (int, float)):
                return [c]
            return [pt for sub in c for pt in flatten(sub)]
        pts = flatten(coords)
        if pts:
            lats = [p[1] for p in pts]
            lngs = [p[0] for p in pts]
            clat = sum(lats) / len(lats)
            clng = sum(lngs) / len(lngs)
            folium.CircleMarker(
                location=[clat, clng],
                radius=2,
                color="white",
                fill=True,
                fill_opacity=0,
                opacity=0,
                popup=folium.Popup(popup_html, max_width=260),
            ).add_to(m)

    colormap.add_to(m)
    folium.LayerControl().add_to(m)

    # Return raw HTML of map component only
    return m._repr_html_()


def build_full_html(map_html, county_df, summary, purpose, income, loan_band):
    """Embed folium map inside a full dashboard HTML page."""

    county_json  = county_df.to_dict(orient="records")
    purpose_json = purpose.to_dict(orient="records")
    income_json  = income.to_dict(orient="records")
    lb_json      = loan_band.to_dict(orient="records")

    top20 = county_df.sort_values("total", ascending=False).head(20).to_dict(orient="records")

    HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Illinois Mortgage Equity Map · 2024 HMDA</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet"/>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
:root {{
  --ink:#0d0d0f; --paper:#f7f4ee; --cream:#ede9e0;
  --rust:#c0392b; --amber:#d4890a; --sage:#4a7c59;
  --slate:#3d4f5c; --muted:#8a8a8a; --line:rgba(13,13,15,.12);
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'DM Sans',sans-serif;background:var(--paper);color:var(--ink)}}
header{{background:var(--ink);color:var(--paper);padding:0 48px;display:flex;
  align-items:center;justify-content:space-between;height:68px;
  position:sticky;top:0;z-index:9999;border-bottom:3px solid var(--rust)}}
.logo{{font-family:'DM Serif Display',serif;font-size:1.3rem;letter-spacing:-.02em}}
.logo span{{color:var(--amber)}}
nav{{display:flex;gap:24px}}
nav a{{color:rgba(247,244,238,.6);text-decoration:none;font-size:.8rem;
  font-weight:500;letter-spacing:.06em;text-transform:uppercase;
  cursor:pointer;transition:color .2s;padding:4px 0;border-bottom:2px solid transparent}}
nav a:hover,nav a.active{{color:var(--paper);border-color:var(--rust)}}
.hero{{background:var(--ink);color:var(--paper);padding:52px 48px 44px;position:relative;overflow:hidden}}
.hero::before{{content:'';position:absolute;top:-80px;right:-80px;width:360px;height:360px;
  background:radial-gradient(circle,rgba(192,57,43,.2) 0%,transparent 70%)}}
.hero-eye{{font-family:'DM Mono',monospace;font-size:.7rem;letter-spacing:.15em;
  text-transform:uppercase;color:var(--amber);margin-bottom:14px}}
.hero h1{{font-family:'DM Serif Display',serif;font-size:clamp(2rem,4vw,3.2rem);
  line-height:1.1;max-width:600px;margin-bottom:16px}}
.hero p{{color:rgba(247,244,238,.6);max-width:480px;line-height:1.7;font-size:.9rem}}
.stat-strip{{display:grid;grid-template-columns:repeat(5,1fr);background:var(--rust);color:var(--paper)}}
.stat-item{{padding:22px 24px;border-right:1px solid rgba(247,244,238,.2)}}
.stat-item:last-child{{border-right:none}}
.stat-num{{font-family:'DM Serif Display',serif;font-size:1.9rem;line-height:1;margin-bottom:3px}}
.stat-label{{font-size:.68rem;letter-spacing:.08em;text-transform:uppercase;opacity:.75}}
main{{padding:0 48px 64px}}
section{{padding:44px 0 0;border-top:1px solid var(--line);margin-top:12px}}
section:first-child{{border-top:none}}
.sec-title{{font-family:'DM Serif Display',serif;font-size:1.45rem;margin-bottom:4px}}
.sec-sub{{font-size:.8rem;color:var(--muted);margin-bottom:22px}}
.card{{background:#fff;border:1px solid var(--line);padding:26px;
  box-shadow:0 4px 24px rgba(13,13,15,.06)}}
.card-title{{font-family:'DM Serif Display',serif;font-size:1rem;margin-bottom:3px}}
.card-sub{{font-size:.72rem;color:var(--muted);margin-bottom:16px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px}}
.chart-h{{position:relative;height:260px}}
/* MAP */
#map-section .map-outer{{background:#fff;border:1px solid var(--line);
  padding:0;overflow:hidden;box-shadow:0 4px 24px rgba(13,13,15,.06)}}
#map-section .map-header{{padding:22px 26px 16px;border-bottom:1px solid var(--line)}}
#map-iframe-wrap iframe{{width:100%;height:580px;border:none;display:block}}
/* County sidebar */
.map-body{{display:grid;grid-template-columns:1fr 320px}}
.county-sidebar{{padding:20px;border-left:1px solid var(--line);overflow-y:auto;max-height:580px}}
.county-sidebar h3{{font-family:'DM Serif Display',serif;font-size:1rem;margin-bottom:12px}}
.county-row{{display:flex;align-items:center;gap:8px;padding:7px 10px;
  font-size:.75rem;border:1px solid transparent;cursor:pointer;transition:all .12s}}
.county-row:hover{{background:var(--cream);border-color:var(--line)}}
.c-name{{flex:1;font-weight:500}}
.c-vol{{font-family:'DM Mono',monospace;font-size:.68rem;color:var(--muted)}}
.pill{{display:inline-block;padding:2px 8px;font-family:'DM Mono',monospace;font-size:.68rem;font-weight:500}}
.pill.h{{background:rgba(74,124,89,.12);color:var(--sage)}}
.pill.m{{background:rgba(212,137,10,.12);color:var(--amber)}}
.pill.l{{background:rgba(192,57,43,.1);color:var(--rust)}}
/* bar lists */
.bar-list{{display:flex;flex-direction:column;gap:9px;margin-top:4px}}
.bar-row{{display:flex;align-items:center;gap:8px;font-size:.75rem}}
.bar-label{{width:140px;text-align:right;color:var(--muted);font-family:'DM Mono',monospace;font-size:.68rem;flex-shrink:0}}
.bar-track{{flex:1;background:var(--cream);height:18px;overflow:hidden}}
.bar-fill{{height:100%;display:flex;align-items:center;justify-content:flex-end;
  padding-right:5px;transition:width .8s cubic-bezier(.4,0,.2,1)}}
.bar-fill.g{{background:var(--sage)}} .bar-fill.a{{background:var(--amber)}} .bar-fill.r{{background:var(--rust)}}
.bar-val{{font-family:'DM Mono',monospace;font-size:.62rem;color:#fff;font-weight:500}}
.bar-count{{font-family:'DM Mono',monospace;font-size:.65rem;color:var(--muted);width:46px;text-align:right}}
/* table */
.tbl-wrap{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;font-size:.8rem}}
thead th{{font-family:'DM Mono',monospace;font-size:.65rem;letter-spacing:.08em;
  text-transform:uppercase;color:var(--muted);padding:9px 13px;
  text-align:left;border-bottom:2px solid var(--line);cursor:pointer;white-space:nowrap}}
thead th:hover{{color:var(--ink)}} thead th.sorted{{color:var(--rust)}}
tbody tr{{border-bottom:1px solid var(--line);transition:background .1s}}
tbody tr:hover{{background:var(--cream)}}
tbody td{{padding:9px 13px}}
.mono{{font-family:'DM Mono',monospace;font-size:.75rem}}
.tbl-ctrl{{display:flex;align-items:center;justify-content:space-between;
  margin-top:14px;font-size:.75rem;color:var(--muted)}}
.pg-btns{{display:flex;gap:4px}}
.pg-btn{{font-family:'DM Mono',monospace;font-size:.7rem;padding:5px 11px;
  border:1px solid var(--line);background:var(--paper);cursor:pointer;transition:all .15s}}
.pg-btn:hover,.pg-btn.active{{background:var(--ink);color:var(--paper);border-color:var(--ink)}}
.search-wrap{{position:relative;margin-bottom:14px}}
.search-wrap input{{width:100%;padding:9px 13px 9px 34px;border:1px solid var(--line);
  background:#fff;font-family:'DM Sans',sans-serif;font-size:.83rem;color:var(--ink)}}
.search-wrap input:focus{{outline:2px solid var(--rust)}}
.s-icon{{position:absolute;left:11px;top:50%;transform:translateY(-50%);opacity:.35}}
footer{{background:var(--ink);color:rgba(247,244,238,.4);padding:28px 48px;
  font-size:.72rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;
  border-top:3px solid var(--rust)}}
footer a{{color:var(--amber);text-decoration:none}}
.page-section{{display:none}} .page-section.active{{display:block}}
@media(max-width:900px){{
  header,main,footer{{padding-left:20px;padding-right:20px}}
  .hero{{padding:36px 20px}}
  .stat-strip{{grid-template-columns:repeat(3,1fr)}}
  .grid2{{grid-template-columns:1fr}}
  .map-body{{grid-template-columns:1fr}}
  .county-sidebar{{border-left:none;border-top:1px solid var(--line);max-height:300px}}
}}
</style>
</head>
<body>
<header>
  <div class="logo">Illinois <span>Mortgage</span> Equity · 2024</div>
  <nav>
    <a class="active" onclick="showPage('overview',this)">Overview</a>
    <a onclick="showPage('map',this)">Map</a>
    <a onclick="showPage('breakdown',this)">Breakdown</a>
    <a onclick="showPage('table',this)">Data Table</a>
  </nav>
</header>

<div class="hero">
  <div class="hero-eye">HMDA 2024 · Illinois · {summary['total']:,} Applications</div>
  <h1>Who Gets a Mortgage<br/><em>in Illinois?</em></h1>
  <p>Interactive choropleth map and analysis of Home Mortgage Disclosure Act data — approval patterns across income, loan purpose, and all 103 Illinois counties.</p>
</div>

<div class="stat-strip">
  <div class="stat-item"><div class="stat-num">{summary['total']:,}</div><div class="stat-label">Total Applications</div></div>
  <div class="stat-item"><div class="stat-num">{summary['approved']:,}</div><div class="stat-label">Loans Originated</div></div>
  <div class="stat-item"><div class="stat-num">{summary['denied']:,}</div><div class="stat-label">Denied</div></div>
  <div class="stat-item"><div class="stat-num">{summary['approval_rate']}%</div><div class="stat-label">Approval Rate</div></div>
  <div class="stat-item"><div class="stat-num">${summary['avg_loan_k']:.0f}k</div><div class="stat-label">Avg Loan Amount</div></div>
</div>

<main>

<!-- ── OVERVIEW ─────────────────────────────────────────────────────────── -->
<div class="page-section active" id="page-overview">
  <section>
    <div class="sec-title">Application Overview</div>
    <div class="sec-sub">Approval rates by loan purpose and income band · All 2024 HMDA applications in Illinois</div>
    <div class="grid2">
      <div class="card">
        <div class="card-title">Approved vs. Denied</div>
        <div class="card-sub">Overall loan origination rate</div>
        <div class="chart-h" style="position:relative">
          <canvas id="donut-chart"></canvas>
          <div style="position:absolute;inset:0;display:flex;flex-direction:column;
            align-items:center;justify-content:center;pointer-events:none">
            <div style="font-family:'DM Serif Display',serif;font-size:2rem;line-height:1">{summary['approval_rate']}%</div>
            <div style="font-size:.65rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-top:2px">Approval Rate</div>
          </div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Approval Rate by Loan Purpose</div>
        <div class="card-sub">% of applications resulting in origination</div>
        <div id="purpose-bars" class="chart-h" style="height:auto"></div>
      </div>
    </div>
    <div class="card">
      <div class="card-title">Approval Rate by Income Band</div>
      <div class="card-sub">Higher income = significantly better loan approval odds</div>
      <div id="income-bars" style="margin-top:8px"></div>
    </div>
  </section>
</div>

<!-- ── MAP ───────────────────────────────────────────────────────────────── -->
<div class="page-section" id="page-map">
  <section id="map-section">
    <div class="sec-title">Choropleth County Map</div>
    <div class="sec-sub">Click any county for detailed stats · Color = approval rate · Powered by Folium + Leaflet</div>
    <div class="map-outer">
      <div class="map-header">
        <strong style="font-family:'DM Serif Display',serif">Illinois · 2024 Mortgage Approval Rate by County</strong>
        <span style="font-size:.75rem;color:var(--muted);margin-left:12px">Click counties for popup · Scroll to zoom</span>
      </div>
      <div class="map-body">
        <div id="map-iframe-wrap">
          {map_html}
        </div>
        <div class="county-sidebar">
          <h3>Counties by Volume</h3>
          <div id="county-list"></div>
        </div>
      </div>
    </div>
  </section>
</div>

<!-- ── BREAKDOWN ─────────────────────────────────────────────────────────── -->
<div class="page-section" id="page-breakdown">
  <section>
    <div class="sec-title">Detailed Breakdown</div>
    <div class="sec-sub">Loan volume and approval rates across amount bands and income groups</div>
    <div class="grid2">
      <div class="card">
        <div class="card-title">Stacked Volume by Loan Amount</div>
        <div class="card-sub">Approved vs Denied across loan size categories</div>
        <div class="chart-h"><canvas id="loanband-chart"></canvas></div>
      </div>
      <div class="card">
        <div class="card-title">Share of Applications by Income Band</div>
        <div class="card-sub">Who's applying for mortgages in Illinois</div>
        <div class="chart-h"><canvas id="income-pie"></canvas></div>
      </div>
    </div>
    <div class="card" style="margin-top:0">
      <div class="card-title">Top 12 Counties · Approval Rate vs Avg Loan (Bubble = Volume)</div>
      <div class="card-sub">Size of bubble proportional to application volume</div>
      <div class="chart-h" style="height:320px"><canvas id="bubble-chart"></canvas></div>
    </div>
  </section>
</div>

<!-- ── TABLE ─────────────────────────────────────────────────────────────── -->
<div class="page-section" id="page-table">
  <section>
    <div class="sec-title">County Data Table</div>
    <div class="sec-sub">All Illinois counties · Click column headers to sort</div>
    <div class="search-wrap">
      <span class="s-icon">🔍</span>
      <input type="text" id="tbl-search" placeholder="Search county…" oninput="renderTable()"/>
    </div>
    <div class="card" style="padding:0">
      <div class="tbl-wrap">
        <table>
          <thead><tr>
            <th onclick="sortTable('county_name')" id="th-county_name">County <span>↕</span></th>
            <th onclick="sortTable('total')" id="th-total" class="sorted">Applications <span>↓</span></th>
            <th onclick="sortTable('approved')" id="th-approved">Approved <span>↕</span></th>
            <th onclick="sortTable('denied')" id="th-denied">Denied <span>↕</span></th>
            <th onclick="sortTable('approval_rate')" id="th-approval_rate">Approval % <span>↕</span></th>
            <th onclick="sortTable('avg_loan_k')" id="th-avg_loan_k">Avg Loan $k <span>↕</span></th>
          </tr></thead>
          <tbody id="tbl-body"></tbody>
        </table>
      </div>
      <div class="tbl-ctrl" style="padding:12px 16px">
        <div id="tbl-info"></div>
        <div class="pg-btns" id="pg-btns"></div>
      </div>
    </div>
  </section>
</div>

</main>

<footer>
  <div>Data: <a href="https://ffiec.cfpb.gov/" target="_blank">FFIEC HMDA 2024</a> · Illinois · {summary['total']:,} mortgage applications</div>
  <div>Map: Folium + Leaflet · Charts: Chart.js · Hosted on GitHub Pages</div>
</footer>

<script>
const COUNTY   = {json.dumps(county_json)};
const PURPOSE  = {json.dumps(purpose_json)};
const INCOME   = {json.dumps(income_json)};
const LOANBAND = {json.dumps(lb_json)};

// ── Navigation ────────────────────────────────────────────────────────────
function showPage(name, el) {{
  document.querySelectorAll('.page-section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('nav a').forEach(a => a.classList.remove('active'));
  document.getElementById('page-'+name).classList.add('active');
  el.classList.add('active');
  if (name==='map' && !mapInit) {{ mapInit=true; buildCountyList(); }}
  if (name==='breakdown' && !brkInit) {{ brkInit=true; buildBreakdown(); }}
  if (name==='table' && !tblInit) {{ tblInit=true; renderTable(); }}
}}
let mapInit=false, brkInit=false, tblInit=false;

// ── Overview charts ───────────────────────────────────────────────────────
const total={summary['total']}, approved={summary['approved']}, denied={summary['denied']};

new Chart(document.getElementById('donut-chart').getContext('2d'), {{
  type:'doughnut',
  data:{{ labels:['Approved','Denied'],
    datasets:[{{ data:[approved,denied],
      backgroundColor:['#4a7c59','#c0392b'], borderWidth:0, hoverOffset:6 }}] }},
  options:{{ cutout:'72%', animation:{{duration:900}},
    plugins:{{ legend:{{display:false}}, tooltip:{{ callbacks:{{
      label: ctx => ` ${{ctx.label}}: ${{ctx.raw.toLocaleString()}} (${{(ctx.raw/total*100).toFixed(1)}}%)`
    }}}} }}
  }}
}});

document.getElementById('purpose-bars').innerHTML = '<div class="bar-list">'
  + [...PURPOSE].sort((a,b)=>b.approval_rate-a.approval_rate).map(d => {{
    const cls = d.approval_rate>=80?'g':d.approval_rate<65?'r':'a';
    return `<div class="bar-row">
      <div class="bar-label">${{d.loan_purpose_name}}</div>
      <div class="bar-track"><div class="bar-fill ${{cls}}" style="width:${{d.approval_rate}}%">
        <span class="bar-val">${{d.approval_rate}}%</span></div></div>
      <div class="bar-count">${{(d.total/1000).toFixed(0)}}k</div></div>`;
  }}).join('') + '</div>';

document.getElementById('income-bars').innerHTML = '<div class="bar-list">'
  + INCOME.map(d => {{
    const cls = d.approval_rate>=80?'g':d.approval_rate<65?'r':'a';
    return `<div class="bar-row">
      <div class="bar-label">${{d.income_band}}</div>
      <div class="bar-track"><div class="bar-fill ${{cls}}" style="width:${{d.approval_rate}}%">
        <span class="bar-val">${{d.approval_rate}}%</span></div></div>
      <div class="bar-count">${{(d.total/1000).toFixed(0)}}k</div></div>`;
  }}).join('') + '</div>';

// ── County sidebar ────────────────────────────────────────────────────────
function buildCountyList() {{
  const sorted = [...COUNTY].sort((a,b)=>b.total-a.total);
  document.getElementById('county-list').innerHTML = sorted.map(c => {{
    const cls = c.approval_rate>=80?'h':c.approval_rate>=72?'m':'l';
    return `<div class="county-row">
      <div class="c-name">${{c.county_name}}</div>
      <div class="c-vol">${{c.total.toLocaleString()}}</div>
      <div class="pill ${{cls}}">${{c.approval_rate}}%</div>
    </div>`;
  }}).join('');
}}

// ── Breakdown charts ──────────────────────────────────────────────────────
function buildBreakdown() {{
  const lb = LOANBAND;
  new Chart(document.getElementById('loanband-chart').getContext('2d'), {{
    type:'bar',
    data:{{ labels:lb.map(x=>x.loan_amount_band),
      datasets:[
        {{label:'Approved',data:lb.map(x=>x.approved),backgroundColor:'#4a7c59',barPercentage:.7}},
        {{label:'Denied',data:lb.map(x=>x.total-x.approved),backgroundColor:'#c0392b',barPercentage:.7}}
      ] }},
    options:{{ responsive:true, maintainAspectRatio:false,
      scales:{{ x:{{stacked:true,grid:{{display:false}}}}, y:{{stacked:true}} }},
      plugins:{{ legend:{{position:'top',labels:{{usePointStyle:true,font:{{family:'DM Sans'}}}}}} }}
    }}
  }});

  new Chart(document.getElementById('income-pie').getContext('2d'), {{
    type:'pie',
    data:{{ labels:INCOME.map(x=>x.income_band),
      datasets:[{{ data:INCOME.map(x=>x.total),
        backgroundColor:['#c0392b','#d4890a','#3d4f5c','#4a7c59'],
        borderWidth:2, borderColor:'#fff', hoverOffset:8 }}] }},
    options:{{ responsive:true, maintainAspectRatio:false,
      plugins:{{ legend:{{position:'bottom',labels:{{font:{{family:'DM Sans'}},padding:10}}}} }}
    }}
  }});

  const top = [...COUNTY].sort((a,b)=>b.total-a.total).slice(0,12);
  const colors = ['#c0392b','#d4890a','#4a7c59','#3d4f5c','#7d3c98','#1a5276',
                  '#b7950b','#1e8449','#943126','#1f618d','#6e2fa0','#239b56'];
  new Chart(document.getElementById('bubble-chart').getContext('2d'), {{
    type:'bubble',
    data:{{ datasets: top.map((c,i) => ({{
      label: c.county_name,
      data: [{{x:c.approval_rate, y:c.avg_loan_k, r:Math.sqrt(c.total/1000)*2.5}}],
      backgroundColor: colors[i]+'bb', borderColor:colors[i], borderWidth:1.5
    }})) }},
    options:{{ responsive:true, maintainAspectRatio:false,
      scales:{{
        x:{{title:{{display:true,text:'Approval Rate (%)',font:{{family:'DM Mono',size:10}}}}}},
        y:{{title:{{display:true,text:'Avg Loan ($k)',font:{{family:'DM Mono',size:10}}}}}}
      }},
      plugins:{{ legend:{{position:'right',labels:{{font:{{family:'DM Sans',size:9}},padding:6,usePointStyle:true}}}} }}
    }}
  }});
}}

// ── Table ─────────────────────────────────────────────────────────────────
let tSort={{col:'total',dir:-1}}, tPage=0;
const PAGE=20;

function sortTable(col) {{
  if (tSort.col===col) tSort.dir*=-1; else {{tSort.col=col;tSort.dir=-1;}}
  document.querySelectorAll('thead th').forEach(t=>t.classList.remove('sorted'));
  document.getElementById('th-'+col).classList.add('sorted');
  tPage=0; renderTable();
}}
function renderTable() {{
  const q = document.getElementById('tbl-search').value.toLowerCase();
  let rows = [...COUNTY].filter(r => r.county_name.toLowerCase().includes(q));
  rows.sort((a,b)=>{{
    const av=a[tSort.col]??'', bv=b[tSort.col]??'';
    return typeof av==='string'?av.localeCompare(bv)*tSort.dir:(av-bv)*tSort.dir;
  }});
  const start = tPage*PAGE;
  const page  = rows.slice(start, start+PAGE);
  const maxL  = Math.max(...COUNTY.map(c=>c.avg_loan_k));
  document.getElementById('tbl-body').innerHTML = page.map(c => {{
    const cls = c.approval_rate>=80?'h':c.approval_rate>=72?'m':'l';
    const bar = `<span style="display:inline-block;height:5px;background:var(--slate);
      width:${{(c.avg_loan_k/maxL*70).toFixed(0)}}px;vertical-align:middle;margin-right:5px"></span>`;
    return `<tr>
      <td><strong>${{c.county_name}}</strong></td>
      <td class="mono">${{c.total.toLocaleString()}}</td>
      <td class="mono">${{c.approved.toLocaleString()}}</td>
      <td class="mono">${{c.denied.toLocaleString()}}</td>
      <td><span class="pill ${{cls}}">${{c.approval_rate}}%</span></td>
      <td>${{bar}}<span class="mono">${{c.avg_loan_k}}</span></td>
    </tr>`;
  }}).join('');
  document.getElementById('tbl-info').textContent =
    `Showing ${{start+1}}–${{Math.min(start+PAGE,rows.length)}} of ${{rows.length}}`;
  const pages = Math.ceil(rows.length/PAGE);
  document.getElementById('pg-btns').innerHTML = Array.from({{length:pages}},(_,i)=>
    `<button class="pg-btn${{i===tPage?' active':''}}" onclick="tPage=${{i}};renderTable()">${{i+1}}</button>`
  ).join('');
}}
</script>
</body>
</html>"""
    return HTML


# ── Main ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    county_df, summary, purpose, income, loan_band = load_and_process_csv(CSV_PATH)

    print("🌐  Loading GeoJSON...")
    geojson = load_geojson(GEOJSON_URL, GEOJSON_CACHE)

    print("🗺️  Building Folium choropleth map...")
    map_html = build_folium_map(county_df, geojson)

    print("🏗️  Assembling full HTML dashboard...")
    html = build_full_html(map_html, county_df, summary, purpose, income, loan_band)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    size_kb = os.path.getsize(OUTPUT_HTML) / 1024
    print(f"\n✅  Done! → {OUTPUT_HTML}  ({size_kb:.0f} KB)")
    print(f"   Open in browser: file://$(pwd)/{OUTPUT_HTML}")
    print(f"   Deploy to GitHub Pages: push {OUTPUT_HTML} as root index.html")
