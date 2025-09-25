import os
import sys
import django
import re
import json
import geopandas as gpd
from shapely.geometry import shape
from django.conf import settings
from django.db import IntegrityError

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Nairobi3D.settings")
django.setup()

from Mymap.models import Building, Road


def parse_height(raw_height):
    """
    Extracts numeric part from a string like '10 floors' or '12.5m'.
    Defaults to 10.0 if parsing fails.
    """
    if isinstance(raw_height, (int, float)):
        return float(raw_height)
    if isinstance(raw_height, str):
        match = re.search("\d+(\.\d+)?", raw_height)
        if match:
            return float(match.group())
    return 10.0


def load_buildings():
    shapefile_path = os.path.join(BASE_DIR, 'Mymap', 'data', 'mygeodata (1)', 'export.shp')

    if not os.path.exists(shapefile_path):
        print(f"❌ Building shapefile not found: {shapefile_path}")
        return

    gdf = gpd.read_file(shapefile_path)

    
    if gdf.crs and gdf.crs.to_string() != 'EPSG:4326':
        gdf = gdf.to_crs("EPSG:4326")

    print(f"📦 Loaded {len(gdf)} building records")

    for _, row in gdf.iterrows():
        name = row.get('name') or 'Unnamed Building'
        height = parse_height(row.get("height"))
        geom = json.dumps(row.geometry.__geo_interface__)

        try:
            Building.objects.get_or_create(name=name, height=height, geometry=geom)
        except IntegrityError as e:
            print(f"⚠️ Skipped building due to error: {e}")

    print("✅ Buildings loaded successfully.\n")


def load_roads():
    shapefile_path = os.path.join(BASE_DIR, 'Mymap', 'data', 'kenroads', 'KEN_Roads', 'KEN_Roads.shp')

    if not os.path.exists(shapefile_path):
        print(f"❌ Road shapefile not found: {shapefile_path}")
        return

    gdf = gpd.read_file(shapefile_path)

   
    if gdf.crs and gdf.crs.to_string() != 'EPSG:4326':
        gdf = gdf.to_crs("EPSG:4326")

    print(f"📦 Loaded {len(gdf)} road records")

    for _, row in gdf.iterrows():
        name = row.get('ROAD_NAME') or row.get('name') or 'Unnamed Road'
        road_type = row.get('CLASS') or row.get('type') or 'Unknown'
        geom = json.dumps(row.geometry.__geo_interface__)

        try:
            Road.objects.get_or_create(name=name, road_type=road_type, geometry=geom)
        except IntegrityError as e:
            print(f"⚠️ Skipped road due to error: {e}")

    print("✅ Roads loaded successfully.\n")


def export_buildings_to_geojson(output_path):
    buildings = Building.objects.all()
    records = []

    for b in buildings:
        try:
            geom_dict = json.loads(b.geometry)
            shapely_geom = shape(geom_dict)
            if not shapely_geom.is_valid:
                continue
            records.append({
                'name': b.name,
                'height': b.height,
                'geometry': shapely_geom
            })
        except Exception as e:
            print(f"⚠️ Skipped building due to error: {e}")

    if not records:
        print("⚠️ No valid buildings to export.")
        return

    gdf = gpd.GeoDataFrame(records, crs="EPSG:4326")
    gdf.to_file(output_path, driver='GeoJSON')
    print(f"✅ Exported {len(gdf)} buildings to {output_path}")


def export_roads_to_geojson(output_path):
    roads = Road.objects.all()
    records = []

    for r in roads:
        try:
            geom_dict = json.loads(r.geometry)
            shapely_geom = shape(geom_dict)
            if not shapely_geom.is_valid:
                continue
            records.append({
                'name': r.name,
                'road_type': r.road_type,
                'geometry': shapely_geom
            })
        except Exception as e:
            print(f"⚠️ Skipped road due to error: {e}")

    if not records:
        print("⚠️ No valid roads to export.")
        return

    gdf = gpd.GeoDataFrame(records, crs="EPSG:4326")
    gdf.to_file(output_path, driver='GeoJSON')
    print(f"✅ Exported {len(gdf)} roads to {output_path}")


if __name__ == '__main__':
    load_buildings()
    load_roads()

    output_dir = os.path.join(BASE_DIR, 'static', 'geojson')
    os.makedirs(output_dir, exist_ok=True)

    export_buildings_to_geojson(os.path.join(output_dir, 'buildings.geojson'))
    export_roads_to_geojson(os.path.join(output_dir, 'roads.geojson'))
