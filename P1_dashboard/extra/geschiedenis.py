import os

# Bepaal altijd het exacte pad, ongeacht vanuit welke map het script start
MAP_PAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geschiedenis_vermogen")
BESTAND_PAD = os.path.join(MAP_PAD, "vermogen.txt")

def kwartiergegevens(inport, export, uur, minuten):
    os.makedirs(MAP_PAD, exist_ok=True)
    with open(BESTAND_PAD, "a", encoding="utf-8") as bestand:
        bestand.write(f"{uur}:{minuten};{inport};{export}\n")

def leeg_kwartiergegevens():
    os.makedirs(MAP_PAD, exist_ok=True)
    with open(BESTAND_PAD, "w") as bestand:
        pass