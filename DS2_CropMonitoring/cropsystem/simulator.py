import requests
import random
import time
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"
READINGS_URL = f"{BASE_URL}/api/readings/"

# Ton token (valide)
TOKEN = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzY0NzU3OTkxLCJpYXQiOjE3NjQ3NTQzOTEsImp0aSI6ImIxZWQ4Nzg2MzdmMzQ4MGVhMzFjMjg1YmU3ZjYxODBlIiwidXNlcl9pZCI6MX0.8Ta15qRupXhRaRCo0O_ey8L8spM4jGF2rQvbJLlyzB0"

HEADERS = {
    "Authorization": TOKEN,
    "Content-Type": "application/json"
}

GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"

print("Récupération des capteurs depuis l'API...")

try:
    response = requests.get(f"{BASE_URL}/api/sensors/", headers=HEADERS)
    response.raise_for_status()
    data = response.json()

    
    if isinstance(data, dict) and "results" in data:
        sensors = data["results"]
    else:
        sensors = data  

    print(f"{GREEN}Succès ! {len(sensors)} capteurs récupérés.{RESET}\n")
except Exception as e:
    print(f"{RED}Erreur : {e}{RESET}")
    exit()


def generate_value(stype):
    if stype == "temperature":
        v = random.uniform(18, 32)
        if random.random() < 0.05:
            v = random.uniform(39, 46)
            print(f"{YELLOW}ANOMALIE → CANICULE {v:.1f}°C{RESET}")
        return round(v, 2)
    elif stype == "moisture":
        v = random.uniform(40, 75)
        if random.random() < 0.06:
            v = random.uniform(8, 20)
            print(f"{YELLOW}ANOMALIE → SÉCHERESSE {v:.1f}%{RESET}")
        return round(v, 2)
    else:
        return round(random.uniform(20, 80), 2)


def send_reading(sensor):
    payload = {
        "sensor_id": sensor["sensor_id"],  
        "value": generate_value(sensor["sensor_type"])
    }
    try:
        r = requests.post(READINGS_URL, json=payload, headers=HEADERS, timeout=10)
        if r.status_code == 201:
            print(f"{GREEN}[{datetime.now().strftime('%H:%M:%S')}] {sensor['sensor_id']:>12} → {payload['value']:<6} OK{RESET}")
        else:
            print(f"{RED}Erreur {r.status_code}{RESET}")
    except:
        print(f"{RED}Connexion perdue{RESET}")


print(f"{YELLOW}SIMULATEUR DÉMARRÉ – {len(sensors)} capteurs actifs{RESET}")
print("Appuie sur Ctrl+C pour arrêter\n")

try:
    while True:
        for sensor in sensors:
            send_reading(sensor)
        time.sleep(15)
except KeyboardInterrupt:
    print(f"\n{YELLOW}Simulateur arrêté. Tu as tout terminé ! {RESET}")