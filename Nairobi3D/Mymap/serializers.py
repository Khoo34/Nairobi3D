from rest_framework import serializers
from .models import Building, Road


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ['id', 'name', 'geometry', 'height']


class RoadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Road
        fields = ['id', 'name', 'geometry', 'road_type']
