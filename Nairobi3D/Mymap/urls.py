from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.UploadAndServeGeoJSONView.as_view(), name='upload_geojson'),
    path('buildings/', views.buildings_geojson, name='buildings_geojson'),
    path('roads/', views.roads_geojson, name='roads_geojson'),
]
