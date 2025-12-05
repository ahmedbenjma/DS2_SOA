from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    PermissionsMixin,
    BaseUserManager,
)
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from .enumerations import *

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, blank=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default='farmer')
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

    class Meta:
        db_table = 'users'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'


class FarmProfile(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='farms')
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    total_area_hectares = models.DecimalField(max_digits=8, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'farm_profiles'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['owner']),
            models.Index(fields=['name']),
        ]
        verbose_name = 'Profil de ferme'
        verbose_name_plural = 'Profils de ferme'

    def __str__(self):
        return f"{self.name} - {self.owner.email}"


class FieldPlot(models.Model):
    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE, related_name='plots')
    plot_id = models.CharField(max_length=20, unique=True)
    crop_type = models.CharField(max_length=50)
    soil_type = models.CharField(max_length=20, choices=SoilType.choices)
    area_hectares = models.DecimalField(max_digits=6, decimal_places=2)
    planting_date = models.DateField()

    class Meta:
        db_table = 'field_plots'
        ordering = ['plot_id']
        indexes = [
            models.Index(fields=['farm']),
            models.Index(fields=['plot_id']),
            models.Index(fields=['crop_type']),
        ]
        unique_together = ('farm', 'plot_id')
        verbose_name = 'Parcelle'
        verbose_name_plural = 'Parcelles'

    def __str__(self):
        return self.plot_id


class Sensor(models.Model):
    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE, related_name='sensors')
    sensor_id = models.CharField(max_length=30, unique=True)
    sensor_type = models.CharField(max_length=20, choices=SensorType.choices)
    installed_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        db_table = 'sensors'
        ordering = ['-installed_date']
        indexes = [
            models.Index(fields=['plot']),
            models.Index(fields=['sensor_id']),
            models.Index(fields=['sensor_type']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.sensor_id} ({self.get_sensor_type_display()})"


class SensorReading(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='readings')
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    value = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(1000)])

    class Meta:
        db_table = 'sensor_readings'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['sensor']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['sensor', '-timestamp']),
        ]

    def __str__(self):
        return f"{self.sensor.sensor_id} @ {self.timestamp.strftime('%Y-%m-%d %H:%M')}"


class AnomalyEvent(models.Model):
    reading = models.OneToOneField(SensorReading, on_delete=models.CASCADE, related_name='anomaly')
    anomaly_type = models.CharField(max_length=20, choices=AnomalyType.choices)
    severity = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    detected_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    class Meta:
        db_table = 'anomaly_events'
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['anomaly_type']),
            models.Index(fields=['is_resolved']),
            models.Index(fields=['detected_at']),
        ]

    def __str__(self):
        return f"{self.get_anomaly_type_display()} (Sévérité {self.severity})"


class AgentRecommendation(models.Model):
    anomaly = models.ForeignKey(AnomalyEvent, on_delete=models.CASCADE, related_name='recommendations')
    recommendation_text = models.TextField()
    recommendation_type = models.CharField(max_length=20, choices=RecommendationType.choices)
    generated_at = models.DateTimeField(auto_now_add=True)
    applied = models.BooleanField(default=False)

    class Meta:
        db_table = 'agent_recommendations'
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.get_recommendation_type_display()}: {self.recommendation_text[:50]}"