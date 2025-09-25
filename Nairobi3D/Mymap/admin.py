from django.contrib import admin
from .models import Building, Road


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'height')
    search_fields = ('name',)


@admin.register(Road)
class RoadAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'road_type')
    search_fields = ('name', 'road_type')
