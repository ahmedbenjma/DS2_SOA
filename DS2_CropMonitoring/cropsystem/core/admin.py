from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, FarmProfile, FieldPlot, Sensor,
    SensorReading, AnomalyEvent, AgentRecommendation
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'role', 'phone', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('email',)

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'phone', 'created_at'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('email', 'role', 'phone'),
        }),
    )
    readonly_fields = ('created_at',)


#FARM
@admin.register(FarmProfile)
class FarmProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'location', 'total_area_hectares', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'owner__email', 'location')
    readonly_fields = ('created_at',)


#FIELD
@admin.register(FieldPlot)
class FieldPlotAdmin(admin.ModelAdmin):
    list_display = ('plot_id', 'farm', 'crop_type', 'soil_type', 'area_hectares', 'planting_date')
    list_filter = ('soil_type', 'planting_date')
    search_fields = ('plot_id', 'farm__name', 'crop_type')


# SENSOR
@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('sensor_id', 'plot', 'sensor_type', 'is_active', 'installed_date')
    list_filter = ('sensor_type', 'is_active', 'installed_date')
    search_fields = ('sensor_id', 'plot__plot_id')


# SENSOR READING 
@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('sensor', 'value', 'timestamp')
    list_filter = ('timestamp', 'sensor__sensor_type')
    search_fields = ('sensor__sensor_id',)
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'


# ANOMALY EVENT 
@admin.register(AnomalyEvent)
class AnomalyEventAdmin(admin.ModelAdmin):
    list_display = ('reading', 'anomaly_type', 'severity', 'detected_at', 'is_resolved')
    list_filter = ('anomaly_type', 'severity', 'is_resolved', 'detected_at')
    search_fields = ('reading__sensor__sensor_id',)
    readonly_fields = ('detected_at',)


# AGENT RECOMMENDATION 
@admin.register(AgentRecommendation)
class AgentRecommendationAdmin(admin.ModelAdmin):
    list_display = ('anomaly', 'recommendation_type', 'applied', 'generated_at')
    list_filter = ('recommendation_type', 'applied', 'generated_at')
    readonly_fields = ('generated_at',)