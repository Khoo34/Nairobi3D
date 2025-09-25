from django.db import models  

class Building(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True)
    height = models.FloatField(blank=True, null=True)
    geometry = models.JSONField()  

    def __str__(self):
        return self.name or f"Building {self.id}"

class Road(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True)
    road_type = models.CharField(max_length=100, blank=True, null=True)
    geometry = models.JSONField()  

    def __str__(self):
        return self.name or f"Road {self.id}"
