document.addEventListener('DOMContentLoaded', async () => {
  const ctx = document.getElementById('vermogenGrafiek').getContext('2d');

  // 1. Genereer alle minuten van 00:00 tot 23:59 (1440 punten)
  const tijdLabels = [];
  for (let uur = 0; uur < 24; uur++) {
    for (let minuut = 0; minuut < 60; minuut++) {
      const u = String(uur).padStart(2, '0');
      const m = String(minuut).padStart(2, '0');
      tijdLabels.push(`${u}:${m}`);
    }
  }

  // 2. Maak een lege lijst van 1440 minuten
  const vermogenData = new Array(1440).fill(null);

  // 3. Lees vermogen.txt in via de API-route uit main.py
  try {
    const response = await fetch('/api/vermogen_geschiedenis');
    if (!response.ok) throw new Error('Kan vermogen gegevens niet laden');

    const tekst = await response.text();
    const regels = tekst.split('\n');

    let vorigeIndex = null;
    let vorigeImport = null;
    let vorigeExport = null;

    regels.forEach(regel => {
      const schoneRegel = regel.trim();
      if (!schoneRegel) return;

      const [tijd, importStr, exportStr] = schoneRegel.split(';');
      if (!tijd || importStr === undefined || exportStr === undefined) return;

      const [uurStr, minuutStr] = tijd.split(':');
      const uur = parseInt(uurStr, 10);
      const minuut = parseInt(minuutStr, 10);
      const huidigeImport = parseFloat(importStr);
      const huidigeExport = parseFloat(exportStr);

      if (!isNaN(uur) && !isNaN(minuut) && !isNaN(huidigeImport) && !isNaN(huidigeExport)) {
        const index = (uur * 60) + minuut;

        if (index >= 0 && index < 1440) {
          // Bereken pas vanaf het tweede meetpunt het verschil t.o.v. de vorige meting
          if (vorigeIndex !== null && index > vorigeIndex) {
            const verschilMinuten = index - vorigeIndex;
            const deltaImport = huidigeImport - vorigeImport;
            const deltaExport = huidigeExport - vorigeExport;

            // (kWh verschil) * (60 / aantal minuten) * 1000 = gemiddeld vermogen in Watt
            const gemiddeldWatt = Math.round((deltaImport - deltaExport) * (60 / verschilMinuten) * 1000);
            vermogenData[index] = gemiddeldWatt;
          }

          vorigeIndex = index;
          vorigeImport = huidigeImport;
          vorigeExport = huidigeExport;
        }
      }
    });
  } catch (error) {
    console.error('Fout bij het ophalen van de gegevens:', error);
  }

  // Hulpfunctie om een scherpe kleurverdeling op de y-as te maken
  function maakKleurVerloop(context, kleuren) {
    const { chart } = context;
    const { ctx, chartArea, scales } = chart;
    if (!chartArea || !scales.y) return kleuren.blauw;

    const yAs = scales.y;
    const top = chartArea.top;
    const bottom = chartArea.bottom;
    const hoogte = bottom - top;
    if (hoogte <= 0) return kleuren.blauw;

    const naarPositie = (waarde) => {
      const pixel = yAs.getPixelForValue(waarde);
      return Math.min(1, Math.max(0, (pixel - top) / hoogte));
    };

    const pos2500 = naarPositie(2500);
    const pos2000 = naarPositie(2000);
    const pos0 = naarPositie(0);

    const gradient = ctx.createLinearGradient(0, top, 0, bottom);

    // Boven 2500W: Fel knalrood (#ff0000)
    gradient.addColorStop(0, kleuren.rood);
    gradient.addColorStop(pos2500, kleuren.rood);

    // Tussen 2000W en 2500W: Oranje (#f39c12)
    gradient.addColorStop(pos2500, kleuren.oranje);
    gradient.addColorStop(pos2000, kleuren.oranje);

    // Tussen 0W en 2000W: Blauw (#33bdef)
    gradient.addColorStop(pos2000, kleuren.blauw);
    gradient.addColorStop(pos0, kleuren.blauw);

    // Onder 0W (negatief): Groen (#2ecc71)
    gradient.addColorStop(pos0, kleuren.groen);
    gradient.addColorStop(1, kleuren.groen);

    return gradient;
  }

  // 4. Teken de lijngrafiek met extra ademruimte boven en onder de pieken
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: tijdLabels,
      datasets: [{
        label: 'Vermogen (W)',
        data: vermogenData,
        borderColor: '#33bdef',
        backgroundColor: (context) => maakKleurVerloop(context, {
          rood: 'rgba(255, 0, 0, 0.4)',       // Boven 2500W (knalrood)
          oranje: 'rgba(243, 156, 18, 0.35)', // 2000W - 2500W (#f39c12)
          blauw: 'rgba(51, 189, 239, 0.3)',   // 0W - 2000W (#33bdef)
          groen: 'rgba(46, 204, 113, 0.3)'    // Negatief (< 0W) (#2ecc71)
        }),
        borderWidth: 2,
        pointRadius: 0,
        pointHitRadius: 10,
        spanGaps: true,
        fill: true
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false
        }
      },
      scales: {
        x: {
          ticks: {
            maxTicksLimit: 12,
            autoSkip: true
          }
        },
        y: {
          beginAtZero: true,
          grace: '10%' // Geeft 10% extra ruimte boven de hoogste piek en onder het laagste dal
        }
      }
    }
  });
});
