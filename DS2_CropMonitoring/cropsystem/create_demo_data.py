import os
import django
from datetime import date
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cropsystem.settings')
django.setup()

from core.models import User, FarmProfile, FieldPlot, Sensor

print("CRÉATION / MISE À JOUR DES DONNÉES DE DÉMO\n")

farmer, created = User.objects.get_or_create(
    email="farmer@demo.com",
    defaults={"first_name": "Ali", "last_name": "Ben Salah", "role": "farmer", "is_active": True}
)

if not farmer.has_usable_password() or created:
    farmer.set_password("123456")
    farmer.save()
    print("Mot de passe défini → farmer@demo.com / 123456")
else:
    print("Utilisateur farmer déjà existant → mot de passe OK")

farm, _ = FarmProfile.objects.get_or_create(
    owner=farmer,
    name="Ferme Démo Sfax",
    defaults={"location": "Sfax, Tunisie", "total_area_hectares": 80.0}
)

plot, _ = FieldPlot.objects.get_or_create(
    farm=farm,
    plot_id="OLIVE-SFAX-01",
    defaults={
        "crop_type": "olive",
        "soil_type": "clay_loam",
        "area_hectares": 30.0,
        "planting_date": date(2025, 3, 20),
    }
)


sensor_types = ["temperature", "moisture", "humidity", "ph", "light"]
created_count = 0

print("Création des 50 capteurs (SENSOR-001 à SENSOR-050)...")

for i in range(1, 51):
    sensor_id = f"SENSOR-{i:03d}"  

    sensor, created = Sensor.objects.update_or_create(
        sensor_id=sensor_id,
        defaults={
            "plot": plot,
            "sensor_type": random.choice(sensor_types),
            "is_active": True,
            "latitude": round(34.7400 + random.uniform(-0.08, 0.08), 6),   
            "longitude": round(10.7600 + random.uniform(-0.08, 0.08), 6),
        }
    )
    if created:
        created_count += 1

print(f"50 capteurs prêts ! → {created_count} nouveaux créés, les autres mis à jour.")

print("\nTOUT EST CORRECTE – TU PEUX TE CONNECTER SANS PROBLÈME")
print("→ Email    : farmer@demo.com")
print("→ Password : 123456")
print("→ Relance ce script autant de fois que tu veux, ça marchera toujours")