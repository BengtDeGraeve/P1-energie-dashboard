# ⚡ P1 Energie Dashboard

Een lichtgewicht en overzichtelijk energie-, water- en gasdashboard dat lokaal draait op een Android-tablet. Ideaal om een oude of niet-gebruikte tablet een tweede leven te geven als continu scherm in de woonkamer of keuken!

## ✨ Functies
* **Live stroomverbruik (Watt):** Kleurt automatisch mee met het verbruik (groen bij teruglevering, oranje vanaf 2000 W, rood bij piekverbruik > 2500 W).
* **Dagtotalen voor import/export:** Toont hoeveel stroom je die dag geïmporteerd of geëxporteerd hebt.
* **Geluidssignaal:** Geeft een waarschuwing als het vermogen boven de 2500 W uitkomt (ideaal voor het capaciteitstarief). Je kunt het geluid zelf instellen door een `.mp3`-bestand met de naam `geluid.mp3` in de `audio`-map te zetten.
* **Maandpiek:** Toont je hoogste kwartierpiek van de maand.
* **Dagelijks water- en gasverbruik:** Houdt automatisch de beginstand om middernacht bij en toont hoeveel liter water en m³ gas je vandaag hebt verbruikt.
* **Energiezuinig:** Zodra je het scherm van de tablet uitzet of de browser sluit, pauzeert het dashboard automatisch het ophalen van data.

---

## 📱 Installatie op een Android-tablet

### 1. F-Droid installeren
Oudere Android-tablets hebben vaak geen toegang meer tot de nieuwste Google Play Store (en de Play Store-versie van Termux wordt niet meer bijgewerkt). Daarom is het installatiebestand meegeleverd in deze repository:
1. Open het bestand `F-Droid.apk` op je tablet.
2. Moderne versies van Android blokkeren standaard apps van buiten de Play Store. Geef in het pop-upvenster toestemming om apps uit onbekende bronnen te installeren.

### 2. Termux installeren
1. Open **F-Droid** en ga naar het zoekicoon.
2. Zoek naar **Termux** en installeer de app (ook hier kan je tablet opnieuw om toestemming vragen).
3. *Optioneel:* Installeer ook **Termux:Boot** als je wilt dat het dashboard automatisch opstart wanneer de tablet aangaat.
4. *Optioneel:* Installeer ook **GitSync**. Dit wordt aangeraden om de vervolgstappen simpeler te maken en automatisch updates uit te voeren.

### 3. Python installeren
1. Open **Termux** en plak dit commando in de opdrachtregel om Termux te updaten (druk op **Enter**):
   ```bash
   pkg update && pkg upgrade
   ```
   *(Vraagt Termux tussendoor om bevestiging met `[Y/n]`? Typ dan `Y` en druk op Enter.)*
2. Geef vervolgens dit commando in om Python te installeren:
   ```bash
   pkg install python
   ```
3. Typ als laatste dit commando zodat Termux toegang krijgt tot de mappen op je tablet (klik daarna op **Toestaan** in de pop-up):
   ```bash
   termux-setup-storage
   ```

---

### 4. Bestanden op je tablet zetten
Kies hieronder **Optie 4.1** (aanbevolen) of **Optie 4.2**.

#### Optie 4.1: Automatisch downloaden met GitSync (Aanbevolen)
1. **Maak een doelmap aan.** Open de bestandsbeheerder op je tablet en maak in de interne opslag een nieuwe map aan met de naam `P1_dashboard` (dit komt overeen met `/storage/emulated/0/P1_dashboard`).
2. **Open GitSync en geef toestemming.** Start de app **GitSync** en geef toestemming voor toegang tot alle bestanden (*All files access*) zodat de app bestanden in jouw map mag plaatsen.
3. **Kies de verificatiemethode.** Kies voor **HTTP/S**. Omdat dit een openbare repository is, heb je geen GitHub-account, wachtwoord of token nodig.
4. **Kloon de repository.** 
   * Tik op **Clone Repository** (Repository klonen).
   * Plak de volledige link van deze repository:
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
   * Open de uitgepakte map en zorg dat de map met `main.py` de naam `P1_dashboard` heeft.
   * Verplaats deze map naar de hoofdmap van je **Interne opslag** (zodat hij op dezelfde plek staat als mappen zoals *Downloads*, *Documents* en *Pictures*).

*(Komt er later een update uit? Download dan opnieuw het ZIP-bestand, pak het uit en kopieer de nieuwe bestanden over de oude bestanden heen in de map `P1_dashboard`.)*

---

### 5. Jouw P1-meter koppelen
1. Open de bestandsbeheerder (of een teksteditor) op je tablet en ga naar `Interne opslag > P1_dashboard`.
2. Maak hier een nieuw tekstbestand aan met de exacte naam `IP-adress meter.txt` (of open het als het er al staat).
3. Vul in dit bestand alleen het lokale IP-adres van jouw P1-meter in (bijvoorbeeld `192.168.1.50`) zonder extra spaties of tekst.
4. Sla het bestand op.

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
3. Open Chrome (of een andere browser) op de tablet en ga naar:
   ```text
   http://localhost:8080
   ```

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
   * Herstart je tablet. Na het opstarten draait het dashboard nu automatisch op de achtergrond en kun je het direct openen via `http://localhost:8080`.

---

### 8. Eigen waarschuwingsgeluid instellen (Optioneel)
Wanneer het stroomverbruik boven de **2500 W** uitkomt, speelt het dashboard een waarschuwingsgeluid af. Je kiest zelf welk geluid dit is:

1. **Zoek of download een `.mp3`-bestand** op je tablet (bijvoorbeeld een korte pieptoon of belletje).
2. **Hernoem het bestand** exact naar `geluid.mp3` *(let op: alleen kleine letters, en zorg dat de bestandsextensie `.mp3` niet dubbel komt te staan zoals `geluid.mp3.mp3`)*.
3. **Verplaats het bestand** via de bestandsbeheerder naar de map `Interne opslag > P1_dashboard > audio`. *(Staat er al een bestand met die naam? Overschrijf deze dan).*
