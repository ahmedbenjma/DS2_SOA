from django.db import models
from django.db.models import TextChoices

class Role(TextChoices):
    ADMIN = 'admin', 'Administrateur'
    FARMER = 'farmer', 'Agriculteur'
    TECHNICIAN = 'technician', 'Technicien'

class SoilType(TextChoices):
    CLAY = 'clay', 'Argileux'
    SANDY = 'sandy', 'Sableux'
    LOAM = 'loam', 'Limoneux'
    SILT = 'silt', 'Silt'

class SensorType(TextChoices):
    TEMPERATURE = 'temperature', 'Température'
    HUMIDITY = 'humidity', 'Humidité sol'
    PH = 'ph', 'pH'
    LIGHT = 'light', 'Lumière'
    MOISTURE = 'moisture', 'Humidité air'

class AnomalyType(TextChoices):
    DROUGHT = 'drought', 'Sécheresse'
    FLOOD = 'flood', 'Inondation'
    DISEASE = 'disease', 'Maladie'
    PEST = 'pest', 'Ravageur'
    NUTRIENT = 'nutrient', 'Carence'

class RecommendationType(TextChoices):
    IRRIGATION = 'irrigation', 'Irrigation'
    FERTILIZER = 'fertilizer', 'Fertilisation'
    PESTICIDE = 'pesticide', 'Traitement'
    HARVEST = 'harvest', 'Récolte'
    OTHER = 'other', 'Autre'