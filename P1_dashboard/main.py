import os
import time
import json
import threading
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Eerst naar de map van main.py gaan, zodat hij het tekstbestand altijd vindt
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# .strip() haalt onzichtbare spaties en enters weg
with open("IP-adress meter.txt", "r", encoding="utf-8") as bestand:
    ip_adress_meter = bestand.read().strip()

P1_URL = f"http://{ip_adress_meter}/api/v1/data"
BESTAND_PAD = "gegevens/laatste_gegevens.txt"
POORT = 8080

os.chdir(os.path.dirname(os.path.abspath(__file__)))

metingen = {
    "vermogen": 0,
    "import_kwh": 0.0,
    "export_kwh": 0.0,
    "piek": 0,
    "water": 0,
    "gas": 0.0,
    "actief": False
}

laatste_activiteit = 0
def sla_dagtotalen_op(water, gas, inport, export,dag):
    with open("gegevens/gegevens_geschiedenis.txt", "a", encoding="utf-8") as bestand:
        bestand.write(f"{dag},{inport},{export},{gas},{water}")


def zorg_voor_map():
    os.makedirs("gegevens", exist_ok=True)

def sla_api_data_op(data):
    zorg_voor_map()
    with open(BESTAND_PAD, "w", encoding="utf-8") as bestand:
        json.dump(data, bestand)
    print("API-data opgeslagen in", BESTAND_PAD)

def haal_waterstand_uit_data(data):
    for item in data.get("external", []):
        if item.get("type") == "water_meter":
            return round(float(item.get("value", 0)) * 1000)
    return 0

def haal_gasstand_uit_data(data):
    for item in data.get("external", []):
        if item.get("type") == "gas_meter":
            return round(float(item.get("value", 0)), 3)
    return 0.0

def haal_import_uit_data(data):
    if "total_power_import_kwh" in data:
        return round(float(data.get("total_power_import_kwh", 0)), 3)
    t1 = float(data.get("total_power_import_t1_kwh", 0))
    t2 = float(data.get("total_power_import_t2_kwh", 0))
    return round(t1 + t2, 3)

def haal_export_uit_data(data):
    if "total_power_export_kwh" in data:
        return round(float(data.get("total_power_export_kwh", 0)), 3)
    t1 = float(data.get("total_power_export_t1_kwh", 0))
    t2 = float(data.get("total_power_export_t2_kwh", 0))
    return round(t1 + t2, 3)

def haal_oude_standen_op():
    try:
        with open(BESTAND_PAD, "r", encoding="utf-8") as bestand:
            inhoud = bestand.read().strip()
            if inhoud:
                oude_data = json.loads(inhoud)
                return (
                    haal_waterstand_uit_data(oude_data),
                    haal_gasstand_uit_data(oude_data),
                    haal_import_uit_data(oude_data),
                    haal_export_uit_data(oude_data),
                )
    except Exception as e:
        print("Geen oude beginstand gevonden (wordt aangemaakt):", e)
    return 0, 0.0, 0.0, 0.0

def achtergrond_metingen():
    oude_waterstand, oude_gasstand, oude_import, oude_export = haal_oude_standen_op()
    laatste_opslag_dag = None

    while True:
        nu = datetime.now()
        vandaag_sleutel = (nu.year, nu.month, nu.day)
        is_middernacht = (nu.hour == 0 and nu.minute == 0)

        moet_opslaan = is_middernacht and (laatste_opslag_dag != vandaag_sleutel)

        if metingen["actief"] or moet_opslaan:
            if metingen["actief"] and (time.time() - laatste_activiteit > 8):
                metingen["actief"] = False

            if metingen["actief"] or moet_opslaan:
                try:
                    req = urllib.request.urlopen(P1_URL, timeout=3)
                    data = json.loads(req.read().decode("utf-8"))

                    metingen["vermogen"] = data.get("active_power_w", 0)
                    metingen["piek"] = data.get("montly_power_peak_w", 0)

                    nieuwe_waterstand = haal_waterstand_uit_data(data)
                    if nieuwe_waterstand > 0 and oude_waterstand > 0:
                        metingen["water"] = int(max(0, nieuwe_waterstand - oude_waterstand))
                    else:
                        metingen["water"] = 0

                    nieuwe_gasstand = haal_gasstand_uit_data(data)
                    if nieuwe_gasstand > 0 and oude_gasstand > 0:
                        metingen["gas"] = round(max(0.0, nieuwe_gasstand - oude_gasstand), 3)
                    else:
                        metingen["gas"] = 0.0

                    nieuwe_import = haal_import_uit_data(data)
                    if nieuwe_import > 0 and oude_import > 0:
                        metingen["import_kwh"] = round(max(0.0, nieuwe_import - oude_import), 3)
                    else:
                        metingen["import_kwh"] = 0.0

                    nieuwe_export = haal_export_uit_data(data)
                    if nieuwe_export > 0 and oude_export > 0:
                        metingen["export_kwh"] = round(max(0.0, nieuwe_export - oude_export), 3)
                    else:
                        metingen["export_kwh"] = 0.0

                    # Eerste keer of elke dag om 00:00 opslaan als nieuwe dagstand
                    if moet_opslaan or (oude_waterstand == 0 and oude_gasstand == 0 and oude_import == 0):
                        sla_api_data_op(data)
                        laatste_opslag_dag = vandaag_sleutel
                        if nieuwe_waterstand > 0:
                            oude_waterstand = nieuwe_waterstand
                        if nieuwe_gasstand > 0:
                            oude_gasstand = nieuwe_gasstand
                        if nieuwe_import > 0:
                            oude_import = nieuwe_import
                        if nieuwe_export > 0:
                            oude_export = nieuwe_export
                        sla_dagtotalen_op(oude_waterstand,oude_gasstand,oude_import,oude_export,(nu.day))
                except Exception as e:
                    print("Fout bij ophalen P1-data:", e)

        time.sleep(1)


class WebHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def stuur_bestand(self, pad, content_type):
        try:
            with open(pad, "rb") as f:
                inhoud = f.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(inhoud)))
            self.end_headers()
            self.wfile.write(inhoud)
        except OSError:
            self.send_error(404, "Bestand niet gevonden")

    def do_GET(self):
        global laatste_activiteit
        pad = self.path.split("?")[0]

        if pad == "/api/data":
            laatste_activiteit = time.time()
            if not metingen["actief"]:
                metingen["actief"] = True
            payload = json.dumps(metingen).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

        elif pad == "/api/start":
            laatste_activiteit = time.time()
            metingen["actief"] = True
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Gestart")

        elif pad == "/api/stop":
            metingen["actief"] = False
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Gestopt")

        elif pad == "/style/style.css":
            self.stuur_bestand("style/style.css", "text/css")

        elif pad == "/audio/geluid.mp3":
            self.stuur_bestand("audio/geluid.mp3", "audio/mpeg")

        elif pad in ("/", "/index.html"):
            self.stuur_bestand("index.html", "text/html")

        elif pad == "/geschiedenis.html":
            self.stuur_bestand("geschiedenis.html", "text/html")

        else:
            self.send_error(404, "Niet gevonden")

    def do_POST(self):
        if self.path.split("?")[0] == "/api/stop":
            metingen["actief"] = False
            self.send_response(200)
            self.end_headers()


if __name__ == "__main__":
    thread = threading.Thread(target=achtergrond_metingen, daemon=True)
    thread.start()

    server = ThreadingHTTPServer(("0.0.0.0", POORT), WebHandler)
    print(f"Dashboard actief! Open Chrome en ga naar: http://localhost:{POORT}")
    server.serve_forever()
