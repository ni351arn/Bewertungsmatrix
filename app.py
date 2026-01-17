import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# Schriftart auf Arial setzen
plt.rcParams['font.family'] = 'Arial'

# --- Konfiguration ---
SCHWELLE_HOCH = 2.34
RECHTECK_GROESSE = 0.4  
FARBE_RECHTECK = "#00b1a0" 

# niedrig/mittel/hoch -> 1/2/3
WERT_MAP = {
    "niedrig": 1,
    "mittel": 2,
    "hoch": 3,
}

LEITFRAGEN = [
    {
        "id": 1,
        "kategorie": "Umsetzbarkeit",
        "text": "Sind ausreichend vollständige und historisch nutzbare Daten für Training und Betrieb vorhanden?",
        "achse": "X",
        "gewicht": 2,
    },
    {
        "id": 2,
        "kategorie": "Umsetzbarkeit",
        "text": "Lässt sich der Use Case realistisch in bestehende Plattform-, oder CI/CD-Architekturen integrieren?",
        "achse": "X",
        "gewicht": 2,
    },
    {
        "id": 3,
        "kategorie": "Umsetzbarkeit",
        "text": "Ist ausreichende Expertise für Entwicklung, Betrieb und Wartung KI-gestützter Funktionen vorhanden?",
        "achse": "X",
        "gewicht": 1,
    },
    {
        "id": 4,
        "kategorie": "Betriebswirksamkeit & Skalierbarkeit",
        "text": "Erzielt die Lösung im laufenden Plattformbetrieb einen stabilen, messbaren Mehrwert?",
        "achse": "Y",
        "gewicht": 2,
    },
    {
        "id": 5,
        "kategorie": "Betriebswirksamkeit & Skalierbarkeit",
        "text": "Lässt sich der Ansatz ohne hohen Individualaufwand auf weitere Services oder Teams übertragen?",
        "achse": "Y",
        "gewicht": 1,
    },
    {
        "id": 6,
        "kategorie": "Compliance & Governance",
        "text": "Welche Anforderungen ergeben sich aus Datenschutz, Datenklassifikation und Zugriffskontrolle?",
        "achse": "X",
        "gewicht": 2,
    },
    {
        "id": 7,
        "kategorie": "Compliance & Governance",
        "text": "Sind Verantwortlichkeiten, Freigaben und Governance-Strukturen klar definiert und akzeptiert?",
        "achse": "X",
        "gewicht": 1,
    },
    {
        "id": 8,
        "kategorie": "Reifegrad",
        "text": "In welchem Stadium befindet sich die Lösung (Konzept, Pilot, Produktivbetrieb)?",
        "achse": "X+Y",
        "gewicht": 1,
    },
    {
        "id": 9,
        "kategorie": "Reifegrad",
        "text": "Ist der dauerhafte Betrieb durch klare Zuständigkeiten, Überwachungsmechanismen und eine ausreichende Betriebsdokumentation abgesichert?",
        "achse": "X+Y",
        "gewicht": 1,
    },
]


def berechne_xy(antworten):
    """
    antworten: dict {leitfrage_id: 1|2|3}
    """
    sum_x, w_x = 0.0, 0.0
    sum_y, w_y = 0.0, 0.0

    for lf in LEITFRAGEN:
        v = float(antworten[lf["id"]])
        w = float(lf["gewicht"])
        a = lf["achse"]

        if a in ("X", "X+Y"):
            sum_x += w * v
            w_x += w
        if a in ("Y", "X+Y"):
            sum_y += w * v
            w_y += w

    x = sum_x / w_x if w_x else 0.0
    y = sum_y / w_y if w_y else 0.0
    return x, y


def quadrant_label(x, y):
    x_high = x >= SCHWELLE_HOCH
    y_high = y >= SCHWELLE_HOCH

    if x_high and y_high:
        return "hoch / hoch"
    if x_high and not y_high:
        return "hoch / niedrig"
    if not x_high and y_high:
        return "niedrig / hoch"
    return "niedrig / niedrig"


def zeichne_diagramm(x=None, y=None):
    fig, ax = plt.subplots(figsize=(7, 5))

    # Definieren der Grenzen fuer besseren Zoom
    LIMIT_MIN = 0.5
    LIMIT_MAX = 3.5

    ax.set_xlim(LIMIT_MIN, LIMIT_MAX)
    ax.set_ylim(LIMIT_MIN, LIMIT_MAX)

    # Achsenbeschriftung
    ax.set_xlabel("Implementierungsaufwand")
    ax.set_ylabel("Operativer Mehrwert")
    ax.set_title("Bewertungsmatrix")


    # Ticks anpassen: "niedrig" bei 1.0 (da Wert 1), "hoch" bei 3.0 (da Wert 3)
    # Damit ruecken die Labels vom Ursprung weg und ueberlappen nicht.
    ax.set_xticks([1.0, 3.0])
    ax.set_xticklabels(["niedrig", "hoch"])
    ax.set_yticks([1.0, 3.0])
    ax.set_yticklabels(["niedrig", "hoch"])

    # Ticks (kleine Striche) an den Achsen ausblenden
    ax.tick_params(axis='both', which='both', length=0)

    # Nur X- und Y-Achse anzeigen (oben/rechts ausblenden)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Pfeile an den Achsenenden hinzufuegen
    # Y-Achse oben (x=LIMIT_MIN data, y=1 axes-fraction)
    ax.plot(LIMIT_MIN, 1, "^k", transform=ax.get_xaxis_transform(), clip_on=False)
    # X-Achse rechts (x=1 axes-fraction, y=LIMIT_MIN data)
    ax.plot(1, LIMIT_MIN, ">k", transform=ax.get_yaxis_transform(), clip_on=False)

    # Schwellenlinien genau in der Mitte (bei 2.0)
    ax.axvline(2.0, color="gray", linewidth=1)
    ax.axhline(2.0, color="gray", linewidth=1)

    # Rechteck und Punkt nur zeichnen, wenn x und y vorhanden sind
    if x is not None and y is not None:
        half = RECHTECK_GROESSE / 2.0
        rect = Rectangle(
            (x - half, y - half),
            RECHTECK_GROESSE,
            RECHTECK_GROESSE,
            fill=True,
            edgecolor=FARBE_RECHTECK,
            facecolor=FARBE_RECHTECK,
            alpha=0.35,
            linewidth=2,
        )
        ax.add_patch(rect)

        # Punkt als Mittelpunkt
        ax.plot([x], [y], marker="o", color=FARBE_RECHTECK)

    # Dezent Hintergrund-Beschriftung der Quadranten
    # Text-Properties
    props = dict(ha="center", va="center", fontsize=10, color="gray", alpha=0.5)

    # Oben Links: Hoher Mehrwert, Geringer Aufwand (x < 2, y > 2)
    # Zentren der Quadranten bei neuen Limits (0.5..3.5):
    # Links: (0.5+2.0)/2 = 1.25, Rechts: (2.0+3.5)/2 = 2.75
    # Unten: (0.5+2.0)/2 = 1.25, Oben: (2.0+3.5)/2 = 2.75
    ax.text(1.25, 2.75, "Hoher Mehrwert\nGeringer Aufwand", **props)

    # Oben Rechts: Hoher Mehrwert, Hoher Aufwand (x > 2, y > 2)
    ax.text(2.75, 2.75, "Hoher Mehrwert\nHoher Aufwand", **props)

    # Unten Links: Geringer Mehrwert, Geringer Aufwand (x < 2, y < 2)
    ax.text(1.25, 1.25, "Geringer Mehrwert\nGeringer Aufwand", **props)

    # Unten Rechts: Geringer Mehrwert, Hoher Aufwand (x > 2, y < 2)
    ax.text(2.75, 1.25, "Geringer Mehrwert\nHoher Aufwand", **props)

    # Gitter entfernen fuer cleanen Look
    ax.grid(False)
    return fig


# --- Streamlit UI ---
st.set_page_config(page_title="Bewertungsmatrix", layout="centered")
st.title("Bewertungsmatrix für KI-Use Cases")

st.write("Antworten: niedrig, mittel, hoch. Daraus werden X und Y berechnet und im Diagramm eingezeichnet.")

with st.form("formular"):
    antworten = {}
    current_cat = None

    for lf in LEITFRAGEN:
        if lf["kategorie"] != current_cat:
            st.subheader(lf["kategorie"])
            current_cat = lf["kategorie"]

        auswahl = st.selectbox(
            lf["text"],
            options=["niedrig", "mittel", "hoch"],
            index=1,  # Default: mittel
        )
        antworten[lf["id"]] = WERT_MAP[auswahl]

    # Button zentrieren mittels Spalten
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        submit = st.form_submit_button("Einordnen")

if submit:
    x, y = berechne_xy(antworten)
    # Ergebnisse nicht als Text anzeigen, nur das Diagramm

    # 1. Diagramm mit Use Case zeichnen und speichern
    fig_mit = zeichne_diagramm(x, y)
    fig_mit.savefig("05_01_bewertungsMatrix.png", dpi=300, bbox_inches='tight')
    st.pyplot(fig_mit)
