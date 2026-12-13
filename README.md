# ⚡ P1 Energie Dashboard (voor oude Android tablets)

Een lichtgewicht en overzichtelijk energie-, water- en gasdashboard dat lokaal draait op een oude Android-tablet (via **Pydroid 3**). Ideaal om een oude tablet een tweede leven te geven als continu scherm in de woonkamer of keuken!

## ✨ Functies
* **Live stroomverbruik (Watt):** Kleurt automatisch mee met het verbruik (groen bij teruglevering, oranje vanaf 2000 W, rood bij piekverbruik > 2500 W).
* **Geluidssignaal:** Geeft een waarschuwing als het vermogen boven de 2500 W uitkomt (ideaal voor het capaciteitstarief), je kan het geluid zelf instellen door een .mp3 bestand met naam geluid in de audio map te zetten.
* **Maandpiek:** Toont je hoogste kwartierpiek van de maand.
* **Dagelijks water- en gasverbruik:** Houdt automatisch de beginstand om middernacht bij en toont hoeveel liter water en m³ gas je vandaag hebt verbruikt.
* **Energiezuinig:** Zodra je het scherm van de tablet uitzet of de browser sluit, pauzeert het dashboard automatisch het ophalen van data.

---

## 📱 Installatie op een oude Android-tablet

### 1. Pydroid 3 installeren
Oude Android-tablets hebben vaak geen toegang meer tot de nieuwste Google Play Store. Daarom is het installatiebestand meegeleverd in deze repository:
1. Download het bestand `ru.iiec.pydroid3_8.72_arm-136_minAPI21(armeabi-v7a)(nodpi).apk` op je tablet.
2. Open het bestand om **Pydroid 3** te installeren *(sta eventueel "Installeren uit onbekende bronnen" toe in je tablet-instellingen)*.

### 2. Dashboard bestanden klaarzetten
1. Download deze repository als ZIP (klik bovenaan op de groene knop **Code** -> **Download ZIP**) en pak deze uit op je tablet.
2. Zorg dat de map `P1_dashboard` op je tablet staat (bijvoorbeeld in je `Download`- of `Documents`-map).

### 3. Jouw P1-meter koppelen
1. Open **Pydroid 3** op je tablet.
2. Open het bestand `P1_dashboard/main.py`.
3. Zoek bovenaan naar regel 9:
   ```python
   P1_URL = "Geef hier de url naar je api in."
   ```
4. Vervang dit door het lokale IP-adres van jouw P1-meter API (bijvoorbeeld voor een HomeWizard P1-meter: `http://192.168.1`).
5. Sla het bestand op.

### 4. Dashboard starten en bekijken
1. Druk in Pydroid 3 op de gele **Play-knop** rechtsonder.
2. **Op de tablet zelf:** Open **Google Chrome** en ga naar:
   `http://localhost:8080`
3. **Op een ander apparaat (smartphone, laptop of tweede tablet):**
   * Zorg dat het apparaat verbonden is met **hetzelfde wifi-netwerk** als de tablet.
   * Zoek het lokale IP-adres van de tablet op (ga op de tablet naar *Instellingen -> Over de tablet -> Status* of tik op je verbonden wifi-netwerk om het IP-adres te zien, bijv. `192.168.1.45`).
   * Open op je andere apparaat de browser en typ dat IP-adres gevolgd door `:8080`, bijvoorbeeld:
     `http://192.168.1.45:8080`
4. Tik op **🔇 Geluid inschakelen** om het piekalarm te activeren en zet Chrome eventueel op volledig scherm (via het menu -> *Toevoegen aan startscherm*).
