import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

# =========================
# CARICA FILE
# =========================

nodes = pd.read_csv("data/processed/nodi_gephi_clean.csv")
edges = pd.read_csv("data/processed/archi_gephi_clean.csv")

# =========================
# CREA DIZIONARIO COORDINATE
# =========================

coords = {}

for _, row in nodes.iterrows():

    coords[str(row['Id'])] = (
        row['longitude'],
        row['latitude']
    )

# =========================
# CREA LE LINEE
# =========================

linee = []

for _, row in edges.iterrows():

    source = str(row['Source'])
    target = str(row['Target'])

    if source not in coords or target not in coords:
        continue

    p1 = coords[source]
    p2 = coords[target]

    linea = LineString([p1, p2])

    linee.append({
        'Source': source,
        'Target': target,
        'Weight': row['Weight'],
        'geometry': linea
    })

# =========================
# CREA GEODATAFRAME
# =========================

gdf = gpd.GeoDataFrame(
    linee,
    geometry='geometry',
    crs='EPSG:4326'
)

# =========================
# ESPORTA GEOJSON
# =========================

gdf.to_file(
    "data/processed/archi_roma.geojson",
    driver="GeoJSON"
)

print("File creato: data/processed/archi_roma.geojson")