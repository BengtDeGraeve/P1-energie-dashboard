import json
import os
import threading
import time
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from extra.geschiedenis import kwartiergegevens, leeg_kwartiergegevens

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

with open("IP-adress meter.txt", "r", encoding="utf-8") as bestand:
    ip_adress_meter = bestand.read().strip()

P1_URL = f"http://{ip_adress_meter}/api/v1/data"
BESTAND_PAD = "gegevens/laatste_gegevens.txt"
GESCHIEDENIS_PAD = "gegevens/gegevens_geschiedenis.txt"
VERMOGEN_PAD = "extra/geschiedenis_vermogen/vermogen.txt"
POORT = 8080

lock = threading.Lock()
metingen = {
    "vermogen": 0,
    "import_kwh": 0.0,
    "export_kwh": 0.0,
    "piek": 0,
    "water": 0,
    "gas": 0.0,
    "actief": False,
}
laatste_activiteit = 0.0


def zorg_voor_mappen():
    os.makedirs("gegevens", exist_ok=True)
    os.makedirs("extra/geschiedenis_vermogen", exist_ok=True)


def sla_dagtotalen_op(water_verbruik, gas_verbruik, import_verbruik, export_verbruik, datum_str):
    zorg_voor_mappen()
    with open(GESCHIEDENIS_PAD, "a", encoding="utf-8") as bestand:
        bestand.write(
            f"{datum_str},{import_verbruik},{export_verbruik},{gas_verbruik},{water_verbruik}\n"
        )


def sla_api_data_op(data, datum):
    zorg_voor_mappen()
    data["datum"] = datum
    with open(BESTAND_PAD, "w", encoding="utf-8") as bestand:
        json.dump(data, bestand)
    print("API-data opgeslagen in", BESTAND_PAD)


def haal_waterstand_uit_data(data):
    for item in data.get("external", []):
        if item.get("type") == "water_meter":
            return round(float(item.get("value", 0)) * 1000)
    return 0


def haal_dag_uit_data(data):
    if "datum" in data:
        return int(data.get("datum", 0))
    return False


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
    zorg_voor_mappen()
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
                    haal_dag_uit_data(oude_data),
                )
    except Exception as e:
        print("Geen oude beginstand gevonden (wordt aangemaakt):", e)
    return 0, 0.0, 0.0, 0.0, False


def achtergrond_metingen():
    global laatste_activiteit
    begin_water, begin_gas, begin_import, begin_export, dag_laatste_meeterstanden = haal_oude_standen_op()
    laatste_opslag_dag = None
    laatste_kwartier = None

    while True:
        nu = datetime.now()
        vandaag_sleutel = (nu.year, nu.month, nu.day)
        is_middernacht = nu.hour == 0 and nu.minute == 0
        moet_opslaan = (is_middernacht and (laatste_opslag_dag != vandaag_sleutel)) or (
            dag_laatste_meeterstanden != nu.day
        )

        kwartier_sleutel = (nu.year, nu.month, nu.day, nu.hour, nu.minute)
        is_kwartier = (nu.minute % 5 == 0) and (laatste_kwartier != kwartier_sleutel)

        with lock:
            actief = metingen["actief"]
            if actief and (time.time() - laatste_activiteit > 8):
                metingen["actief"] = False
                actief = False

        if actief or moet_opslaan or is_kwartier:
            try:
                with urllib.request.urlopen(P1_URL, timeout=3) as req:
                    data = json.loads(req.read().decode("utf-8"))
                nieuwe_water = haal_waterstand_uit_data(data)
                nieuwe_gas = haal_gasstand_uit_data(data)
                nieuwe_import = haal_import_uit_data(data)
                nieuwe_export = haal_export_uit_data(data)

                if begin_water == 0 and nieuwe_water > 0:
                    begin_water = nieuwe_water
                if begin_gas == 0.0 and nieuwe_gas > 0:
                    begin_gas = nieuwe_gas
                if begin_import == 0.0 and nieuwe_import > 0:
                    begin_import = nieuwe_import
                if begin_export == 0.0 and nieuwe_export > 0:
                    begin_export = nieuwe_export

                water_dag = (
                    int(max(0, nieuwe_water - begin_water))
                    if nieuwe_water > 0
                    else 0
                )
                gas_dag = (
                    round(max(0.0, nieuwe_gas - begin_gas), 3)
                    if nieuwe_gas > 0
                    else 0.0
                )
                import_dag = (
                    round(max(0.0, nieuwe_import - begin_import), 3)
                    if nieuwe_import > 0
                    else 0.0
                )
                export_dag = (
                    round(max(0.0, nieuwe_export - begin_export), 3)
                    if nieuwe_export > 0
                    else 0.0
                )

                piek = data.get(
                    "monthly_power_peak_w",
                    data.get("montly_power_peak_w", 0),
                )
                huidig_vermogen = data.get("active_power_w", 0)

                with lock:
                    metingen["vermogen"] = huidig_vermogen
                    metingen["piek"] = piek
                    metingen["water"] = water_dag
                    metingen["gas"] = gas_dag
                    metingen["import_kwh"] = import_dag
                    metingen["export_kwh"] = export_dag

                if moet_opslaan or (
                    begin_water == 0
                    and begin_gas == 0.0
                    and begin_import == 0.0
                    and begin_export == 0.0
                ):
                    if laatste_opslag_dag is not None and moet_opslaan:
                        sla_dagtotalen_op(
                            water_dag,
                            gas_dag,
                            import_dag,
                            export_dag,
                            nu.strftime("%Y-%m-%d"),
                        )
                    sla_api_data_op(data, nu.day)
                    dag_laatste_meeterstanden = nu.day
                    laatste_opslag_dag = vandaag_sleutel

                    if nieuwe_water > 0:
                        begin_water = nieuwe_water
                    if nieuwe_gas > 0:
                        begin_gas = nieuwe_gas
                    if nieuwe_import > 0:
                        begin_import = nieuwe_import
                    if nieuwe_export > 0:
                        begin_export = nieuwe_export
                    leeg_kwartiergegevens()
                if is_kwartier:
                    kwartiergegevens(nieuwe_import, nieuwe_export, nu.hour, nu.minute)
                    laatste_kwartier = kwartier_sleutel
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
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(inhoud)
        except OSError:
            self.send_error(404, "Bestand niet gevonden")

    def do_GET(self):
        global laatste_activiteit
        pad = self.path.split("?")[0]

        if pad == "/api/data":
            with lock:
                laatste_activiteit = time.time()
                metingen["actief"] = True
                payload = json.dumps(metingen).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
        elif pad == "/api/start":
            with lock:
                laatste_activiteit = time.time()
                metingen["actief"] = True
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Gestart")
        elif pad == "/api/stop":
            with lock:
                metingen["actief"] = False
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Gestopt")
        elif pad == "/api/geschiedenis":
            self.stuur_bestand(GESCHIEDENIS_PAD, "text/plain; charset=utf-8")
        elif pad == "/api/vermogen_geschiedenis":
            self.stuur_bestand(VERMOGEN_PAD, "text/plain; charset=utf-8")
        elif pad == "/style/style.css":
            self.stuur_bestand("style/style.css", "text/css; charset=utf-8")
        elif pad == "/style/geschiedenis_vermogen.css":
            self.stuur_bestand("style/geschiedenis_vermogen.css", "text/css; charset=utf-8")
        elif pad == "/scripts/geschiedenis_vermogen.js":
            self.stuur_bestand("scripts/geschiedenis_vermogen.js", "application/javascript; charset=utf-8")
        elif pad == "/audio/geluid.mp3":
            self.stuur_bestand("audio/geluid.mp3", "audio/mpeg")
        elif pad in ("/", "/index.html"):
            self.stuur_bestand("index.html", "text/html; charset=utf-8")
        elif pad == "/extra/geschiedenis_vermogen/geschiedenis_vermogen.html":
            self.stuur_bestand("extra/geschiedenis_vermogen/geschiedenis_vermogen.html", "text/html; charset=utf-8")
        else:
            self.send_error(404, "Niet gevonden")

    def do_POST(self):
        if self.path.split("?")[0] == "/api/stop":
            with lock:
                metingen["actief"] = False
            self.send_response(200)
            self.end_headers()


if __name__ == "__main__":
    zorg_voor_mappen()
    thread = threading.Thread(target=achtergrond_metingen, daemon=True)
    thread.start()
    server = ThreadingHTTPServer(("0.0.0.0", POORT), WebHandler)
    print(f"Dashboard actief! Open Chrome en ga naar: http://localhost:{POORT}")
    server.serve_forever()
