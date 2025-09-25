import os
import tempfile
import shutil
import geopandas as gpd
import json

from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.conf import settings
from django.shortcuts import render

from .models import Building, Road


@method_decorator(csrf_exempt, name='dispatch')
class UploadAndServeGeoJSONView(View):
    """
    Upload zipped shapefile, convert to GeoJSON, and store it locally
    for CesiumJS to visualize as 3D buildings.
    """
    def post(self, request):
        shapefile = request.FILES.get('shapefile_zip')
        if not shapefile:
            return JsonResponse({'error': 'No shapefile uploaded'}, status=400)

        temp_dir = tempfile.mkdtemp()
        zip_path = os.path.join(temp_dir, shapefile.name)

        try:
            
            with open(zip_path, 'wb+') as f:
                for chunk in shapefile.chunks():
                    f.write(chunk)

            
            gdf = gpd.read_file(f"zip://{zip_path}")

            
            if gdf.crs != "EPSG:4326":
                gdf = gdf.to_crs(epsg=4326)

            
            gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])]

            
            output_dir = os.path.join(settings.BASE_DIR, 'Mymap', 'Static', 'geojson')
            os.makedirs(output_dir, exist_ok=True)

            geojson_output_path = os.path.join(output_dir, 'buildings.geojson')
            gdf.to_file(geojson_output_path, driver='GeoJSON')

            return JsonResponse({
                "message": "GeoJSON processed successfully.",
                "geojson_url": "/static/geojson/buildings.geojson"
            })

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


def index(request):
    """
    Render the Cesium 3D map viewer.
    """
    return render(request, "index.html")


def buildings_geojson(request):
    """
    Return building features as GeoJSON from the database.
    """
    features = []
    for building in Building.objects.all():
        try:
            geom = json.loads(building.geometry.geojson)
        except Exception:
            continue

        features.append({
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "name": building.name,
                "height": building.height
            }
        })

    return JsonResponse({
        "type": "FeatureCollection",
        "features": features
    })


def roads_geojson(request):
    """
    Return road features as GeoJSON from the database.
    """
    features = []
    for road in Road.objects.all():
        try:
            geom = json.loads(road.geometry.geojson)
        except Exception:
            continue

        features.append({
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "name": road.name,
                "road_type": road.road_type
            }
        })

    return JsonResponse({
        "type": "FeatureCollection",
        "features": features
    })
