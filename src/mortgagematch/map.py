import pandas as pd
import geopandas as gpd
import folium
from folium import Choropleth, GeoJson, GeoJsonTooltip
from pathlib import Path
from .config import RAW_DIR, PROCESSED_DIR, REPORTS_DIR

# Input/output paths
BOUNDARIES = RAW_DIR / "il_county_boundaries.geojson"  # from get_il_county_boundaries.py
HMDA       = PROCESSED_DIR / "hmda_il_2024_core.csv"   # from build.py
OUT        = REPORTS_DIR / "hmda_map.html"


def load_hmda(path):
    df = pd.read_csv(path)
    
    counts     = df.groupby("county_code").size().rename("total")
    originated = df[df["outcome"] == "originated"].groupby("county_code").size().rename("originated")
    denied     = df[df["outcome"] == "denied"].groupby("county_code").size().rename("denied")
    
    stats = pd.concat([counts, originated, denied], axis=1).fillna(0).astype(int)
    stats["denial_rate"] = (stats["denied"] / stats["total"] * 100).round(1)
    
    stats = stats.reset_index()
    stats["county_code"] = stats["county_code"].astype(str).str.zfill(5)
    
    return stats


def main():
    gdf = gpd.read_file(BOUNDARIES)
    gdf["county_code"] = gdf["county_code"].astype(str).str.zfill(5)

    # Load and aggregate HMDA loan data
    stats = load_hmda(HMDA)

    # Join boundaries with statistics on the shared county_code key
    # how="left" keeps all counties even if they have no HMDA records
    gdf = gdf.merge(stats, on="county_code", how="left")

    # Base map centered on Illinois
    m = folium.Map(location=[40.0, -89.2], zoom_start=7, tiles="CartoDB positron")

    # Choropleth layer — colors counties by total application volume
    Choropleth(
        geo_data=gdf,
        data=gdf.set_index("county_code")["denial_rate"],
        key_on="feature.properties.county_code",
        fill_color="YlOrRd",       # yellow → orange → red
        fill_opacity=0.7,
        line_opacity=0.3,
        legend_name="Denial rate % (2024)",
        nan_fill_color="lightgrey",  # counties with no HMDA data
    ).add_to(m)

    # Transparent overlay to attach tooltips (Choropleth doesn't support them natively)
    GeoJson(
        gdf,
        style_function=lambda f: {"fillOpacity": 0, "weight": 0},
        tooltip=GeoJsonTooltip(
        fields=["county_code", "total", "originated", "denied", "denial_rate"],
        aliases=["County:", "Applications:", "Originated:", "Denied:", "Denial rate %:"],
        sticky=True,
        ),
    ).add_to(m)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    m.save(OUT)


if __name__ == "__main__":
    main()