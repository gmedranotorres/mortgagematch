import geopandas as gpd
from .config import RAW_DIR

OUT = RAW_DIR / "il_county_boundaries.geojson"

def main():
    url = "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json"
    
    gdf = gpd.read_file(url)
    
    # filter only Illinois (FIPS starts with "17")
    gdf = gdf[gdf["id"].str.startswith("17")].copy()
    
    # rename and keep only needed columns
    gdf = gdf.rename(columns={"id": "county_code"})
    gdf = gdf[["county_code", "geometry"]].copy()
    
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    gdf.to_file(OUT, driver="GeoJSON")

if __name__ == "__main__":
    main()