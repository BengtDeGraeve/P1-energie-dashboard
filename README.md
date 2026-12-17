---

### 4. Bestanden op je tablet zetten
Kies hieronder **Optie 4.1** (aanbevolen) of **Optie 4.2**.

#### Optie 4.1: Automatisch downloaden met GitSync (Aanbevolen)
1. **Maak een doelmap aan.** Open de bestandsbeheerder op je tablet en maak in de interne opslag een nieuwe map aan met de naam `P1_dashboard` (dit komt overeen met `/storage/emulated/0/P1_dashboard`).
2. **Open GitSync en geef toestemming.** Start de app **GitSync** en geef toestemming voor toegang tot alle bestanden (*All files access*) zodat de app bestanden in jouw map mag plaatsen.
3. **Kies de verificatiemethode.** Kies voor **HTTP/S**. Omdat dit een openbare repository is, heb je geen GitHub-account, wachtwoord of token nodig.
4. **Kloon de repository.** 
   * Tik op **Clone Repository** (Repository klonen).
   * Plak de volledige link van deze repository (voeg eventueel `.git` toe aan het einde):
     `https://github.com`
   * Selecteer als lokale doelmap de map `P1_dashboard` die je in stap 1 hebt aangemaakt.
5. **Stel automatische updates in.** Schakel in GitSync **Scheduled Sync** (geplande synchronisatie) in — bijvoorbeeld elke 6 of 12 uur. Zodra er een nieuwe versie online komt, haalt GitSync deze voortaan automatisch binnen.

#### Optie 4.2: Handmatig downloaden via de browser (zonder GitSync)
Gebruik je liever geen GitSync? Dan kun je het project ook als ZIP-bestand downloaden:
1. **Download de bestanden:**
   * Open deze GitHub-pagina in de browser op je tablet.
   * Tik bovenaan op de groene knop **<> Code** en kies voor **Download ZIP**.
2. **Pak het bestand uit:**
   * Open de app **Bestanden** (of je bestandsbeheerder) op je tablet en ga naar de map **Downloads**.
   * Tik op het gedownloade bestand `P1-energie-dashboard-main.zip` en kies voor **Uitpakken** (Extract).
3. **Zet de map op de juiste plek:**
   * Open de uitgepakte map. Daarin zie je een map met de naam `P1-energie-dashboard-main` (of daarin de map `P1_dashboard`).
   * Zorg dat de hoofdmap met `main.py` de naam `P1_dashboard` heeft en verplaats deze naar de hoofdmap van je **Interne opslag** (zodat hij op dezelfde plek staat als mappen zoals *Downloads*, *Documents* en *Pictures*).

*(Komt er later een update uit? Download dan opnieuw het ZIP-bestand, pak het uit en kopieer de nieuwe bestanden over de oude bestanden heen in de map `P1_dashboard`.)*

---

### 5. Jouw P1-meter koppelen
1. Open de bestandsbeheerder op je tablet en ga naar `Interne opslag > P1_dashboard`.
2. Open het bestand `IP-adress meter.txt` en vul daar het juiste IP-adres van je P1-meter in (zonder extra spaties of tekst).
3. Sla het bestand op.

---

### 6. Het dashboard starten
1. Open **Termux** en navigeer naar de hoofdmap op je tablet:
   ```bash
   cd ~/storage/shared/P1_dashboard
   ```
2. Start het dashboard:
   ```bash
   python main.py
   ```
3. Open je browser op de tablet en ga naar het adres dat in Termux verschijnt (bijvoorbeeld `http://localhost:8000` of `http://127.0.0.1:5000`).

---

### 7. Automatisch opstarten instellen met Termux:Boot (Optioneel)
Wil je dat het dashboard direct op de achtergrond opstart zodra je de tablet aanzet? Gebruik dan **Termux:Boot**.

1. **Open de app eenmalig:**
   * Open de app **Termux:Boot** één keer op je tablet en sluit hem daarna weer. (Dit is nodig zodat Android de app registreert om bij het opstarten te mogen draaien).
2. **Schakel batterijoptimalisatie uit:**
   * Ga op je tablet naar **Instellingen > Apps > Termux** (en doe hetzelfde voor **Termux:Boot**).
   * Kies voor **Batterij** en zet deze op **Onbeperkt** (of *Niet optimaliseren*). Zo voorkom je dat Android het dashboard na een tijdje afsluit om batterij te besparen.
3. **Maak een opstartscript aan in Termux:**
   * Open **Termux** en voer deze commando's één voor één uit om de boot-map en het script aan te maken:
   ```bash
   mkdir -p ~/.termux/boot
   nano ~/.termux/boot/start-dashboard.sh
   ```
4. **Plak de opstartcode:**
   * Plak onderstaande regels in het scherm dat opent:
   ```bash
   #!/data/data/com.termux/files/usr/bin/sh
   termux-wake-lock
   cd ~/storage/shared/P1_dashboard
   python main.py
   ```
5. **Sla het bestand op:**
   * Druk op **Ctrl + X**, typ **Y** en druk op **Enter**.
6. **Maak het script uitvoerbaar:**
   * Geef het script toestemming om uitgevoerd te worden:
   ```bash
   chmod +x ~/.termux/boot/start-dashboard.sh
   ```
7. **Testen:**
   * Herstart je tablet. Na het opstarten draait het dashboard nu automatisch op de achtergrond en kun je het direct openen in je browser.
### 8. Eigen waarschuwingsgeluid instellen (Optioneel)
Wanneer het stroomverbruik boven de **2500 W** uitkomt, speelt het dashboard een waarschuwingsgeluid af. Je kiest zelf welk geluid dit is:

1. **Zoek of download een `.mp3`-bestand** op je tablet (bijvoorbeeld een korte pieptoon of belletje).
2. **Hernoem het bestand** exact naar `geluid.mp3` *(let op: alleen kleine letters, en zorg dat de bestandsextensie `.mp3` niet dubbel komt te staan zoals `geluid.mp3.mp3`)*.
3. **Verplaats het bestand** via de bestandsbeheerder naar de map `Interne opslag > P1_dashboard > audio`. *(Staat er al een bestand met die naam? Overschrijf deze dan).*
