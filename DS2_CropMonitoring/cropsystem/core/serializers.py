from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import (
    FarmProfile, FieldPlot, Sensor,
    SensorReading, AnomalyEvent, AgentRecommendation
)

User = get_user_model()



class RegisterSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'enregistrement des nouveaux utilisateurs (inscription)."""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label="Confirm Password")

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'first_name', 'last_name', 'phone', 'role')

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Passwords must match."})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            phone=validated_data.get('phone', ''),
            role=validated_data.get('role', 'farmer')
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la lecture des informations utilisateur."""
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'phone', 'role', 'role_display', 'created_at')
        read_only_fields = ('id', 'created_at', 'email')


class FarmProfileSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les profils de ferme."""
    owner = UserSerializer(read_only=True)
    owner_email = serializers.CharField(source='owner.email', read_only=True)

    class Meta:
        model = FarmProfile
        fields = '__all__'
        read_only_fields = ('created_at',)


class FieldPlotSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les parcelles (plots)."""
    farm_name = serializers.CharField(source='farm.name', read_only=True)
    owner_email = serializers.CharField(source='farm.owner.email', read_only=True)
    sensors_count = serializers.SerializerMethodField()

    class Meta:
        model = FieldPlot
        fields = '__all__'

    def get_sensors_count(self, obj):
        return obj.sensors.filter(is_active=True).count()


class SensorSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les capteurs."""
    plot_id = serializers.CharField(source='plot.plot_id', read_only=True)
    farm_name = serializers.CharField(source='plot.farm.name', read_only=True)
    sensor_type_display = serializers.CharField(source='get_sensor_type_display', read_only=True)

    class Meta:
        model = Sensor
        fields = '__all__'
        read_only_fields = ('installed_date',)


class SensorReadingReadSerializer(serializers.ModelSerializer):
    """Sérialiseur utilisé pour afficher les lectures de capteurs (GET)."""
    sensor_id = serializers.CharField(source='sensor.sensor_id', read_only=True)
    sensor_type = serializers.CharField(source='sensor.sensor_type', read_only=True)
    sensor_type_display = serializers.CharField(source='sensor.get_sensor_type_display', read_only=True)
    plot_id = serializers.CharField(source='sensor.plot.plot_id', read_only=True)
    farm_name = serializers.CharField(source='sensor.plot.farm.name', read_only=True)

    class Meta:
        model = SensorReading
        fields = '__all__'
        read_only_fields = ('timestamp',) 



class SensorReadingCreateSerializer(serializers.ModelSerializer):
    """
    Sérialiseur spécifique pour l'ingestion de données par le simulateur (POST).
    Il accepte le sensor_id textuel et l'associe à l'objet Sensor.
    """
    sensor_id = serializers.CharField(write_only=True, label="Identifiant du capteur")

    class Meta:
        model = SensorReading
        fields = ('sensor_id', 'value') 
    def validate_sensor_id(self, value):
        from .models import Sensor
        try:
            sensor = Sensor.objects.get(sensor_id=value)
        except Sensor.DoesNotExist:
            raise serializers.ValidationError(f"Sensor with ID '{value}' does not exist.")
        self.sensor_instance = sensor 
        return value

    def create(self, validated_data):
        validated_data.pop('sensor_id')
        validated_data['sensor'] = self.sensor_instance 
        return SensorReading.objects.create(**validated_data)



class AnomalyEventSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les événements d'anomalie."""
    reading_details = SensorReadingReadSerializer(source='reading', read_only=True) 
    plot_id = serializers.CharField(source='reading.sensor.plot.plot_id', read_only=True)

    class Meta:
        model = AnomalyEvent
        fields = '__all__'
        read_only_fields = ('detected_at',)


class AgentRecommendationSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les recommandations de l'Agent AI."""
    anomaly_details = AnomalyEventSerializer(source='anomaly', read_only=True) 
    plot_id = serializers.CharField(source='anomaly.reading.sensor.plot.plot_id', read_only=True)

    class Meta:
        model = AgentRecommendation
        fields = '__all__'
        read_only_fields = ('generated_at',)