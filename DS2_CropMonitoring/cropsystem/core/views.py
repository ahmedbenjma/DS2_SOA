
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Max
from datetime import date
from AI_module.services import process_sensor_reading
from .models import (
    FarmProfile, FieldPlot, Sensor, SensorReading,
    AnomalyEvent, AgentRecommendation
)

from .serializers import (
    FarmProfileSerializer, FieldPlotSerializer, SensorSerializer,
    SensorReadingReadSerializer, AnomalyEventSerializer, AgentRecommendationSerializer,
    SensorReadingCreateSerializer
)



class FarmProfileViewSet(viewsets.ModelViewSet):
    queryset = FarmProfile.objects.select_related('owner').all()
    serializer_class = FarmProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['get'])
    def dashboard(self, request, pk=None):
        farm = self.get_object()
        data = {
            "farm_name": farm.name,
            "total_plots": farm.plots.count(),
            "total_sensors": Sensor.objects.filter(plot__farm=farm).count(),
            "active_sensors": Sensor.objects.filter(plot__farm=farm, is_active=True).count(),
            "readings_today": SensorReading.objects.filter(
                sensor__plot__farm=farm,
                timestamp__date=timezone.now().date()
            ).count(),
            "active_anomalies": AnomalyEvent.objects.filter(
                reading__sensor__plot__farm=farm,
                is_resolved=False
            ).count(),
        }
        return Response(data, status=status.HTTP_200_OK)


class FieldPlotViewSet(viewsets.ModelViewSet):
    queryset = FieldPlot.objects.select_related('farm__owner').all()
    serializer_class = FieldPlotSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(farm__owner=self.request.user)



class SensorViewSet(viewsets.ModelViewSet):
    queryset = Sensor.objects.select_related('plot__farm__owner').all()
    serializer_class = SensorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(plot__farm__owner=self.request.user)



class SensorReadingViewSet(viewsets.ModelViewSet):
    queryset = SensorReading.objects.select_related('sensor__plot__farm__owner').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SensorReadingCreateSerializer
        return SensorReadingReadSerializer

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(sensor__plot__farm__owner=self.request.user)


    def perform_create(self, serializer):
        reading = serializer.save()
        
        plot = reading.sensor.plot
        
        def get_last_value(stype):
            r = SensorReading.objects.filter(
                sensor__plot=plot, 
                sensor__sensor_type=stype
            ).order_by('-timestamp').first()
            return r.value if r else 0.0 
            
        current_type = reading.sensor.sensor_type
        
        data_point = {
            'moisture': reading.value if current_type == 'moisture' else get_last_value('moisture'),
            'temperature': reading.value if current_type == 'temperature' else get_last_value('temperature'),
            'humidity': reading.value if current_type == 'humidity' else get_last_value('humidity')
        }

        ai_result = process_sensor_reading(data_point)

        if ai_result.get('is_anomaly', False):
            anomaly = AnomalyEvent.objects.create(
                reading=reading,
                anomaly_type=self._map_anomaly_type(ai_result.get('recommended_action', ''), current_type),
                severity=self._map_severity(ai_result.get('severity', 'Low')),
                detected_at=timezone.now(),
                is_resolved=False
            )
            
            AgentRecommendation.objects.create(
                anomaly=anomaly,
                recommendation_text=ai_result.get('recommended_action', 'Check system'),
                recommendation_type='other', 
                applied=False
            )

    def _map_severity(self, ai_severity_str):
        """Convertit 'High'/'Medium'/'Low' en entier 1-10"""
        mapping = {'High': 9, 'Medium': 6, 'Low': 3}
        return mapping.get(ai_severity_str, 5)

    def _map_anomaly_type(self, action_text, sensor_type):
        """Déduit le type d'anomalie basé sur le texte ou le capteur"""
        action_text = action_text.lower()
        if "irrigation" in action_text or sensor_type == 'moisture':
            return 'drought'
        if "heat" in action_text or sensor_type == 'temperature':
            return 'drought' 
        return 'other'


    def create(self, request, *args, **kwargs):
        serializer_class = self.get_serializer_class()
        is_many = isinstance(request.data, list)
        serializer = serializer_class(data=request.data, many=is_many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def latest(self, request):
        user_readings = self.get_queryset()
        latest_times = user_readings.values('sensor__sensor_id').annotate(latest_time=Max('timestamp'))
        latest_timestamps = [item['latest_time'] for item in latest_times]
        readings = user_readings.filter(timestamp__in=latest_timestamps).select_related('sensor')
        return Response(SensorReadingReadSerializer(readings, many=True).data)

    @action(detail=False, methods=['get'])
    def by_plot(self, request):
        plot_id = request.query_params.get('plot_id')
        if not plot_id:
            return Response({"detail": "plot_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        readings = self.get_queryset().filter(sensor__plot__plot_id=plot_id).order_by('-timestamp')[:100]
        return Response(SensorReadingReadSerializer(readings, many=True).data)


class AnomalyEventViewSet(viewsets.ModelViewSet):
    queryset = AnomalyEvent.objects.select_related('reading__sensor__plot__farm').all()
    serializer_class = AnomalyEventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(reading__sensor__plot__farm__owner=self.request.user)

    @action(detail=False, methods=['get'])
    def active(self, request):
        active = self.get_queryset().filter(is_resolved=False).order_by('-detected_at')
        return Response(self.get_serializer(active, many=True).data)


class AgentRecommendationViewSet(viewsets.ModelViewSet):
    queryset = AgentRecommendation.objects.select_related('anomaly__reading__sensor__plot__farm').all()
    serializer_class = AgentRecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(anomaly__reading__sensor__plot__farm__owner=self.request.user)

    @action(detail=True, methods=['patch'])
    def mark_applied(self, request, pk=None):
        recommendation = self.get_object()
        recommendation.applied = True
        recommendation.save(update_fields=['applied'])
        return Response({"status": "Recommendation marked as applied", "applied": True})