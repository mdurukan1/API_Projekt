import tkinter as tk
from io import BytesIO
from tkinter import messagebox

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

from champion_api import (
    ChampionAPIError,
    ChampionNichtGefunden,
    champion_abrufen,
    champion_splash_abrufen,
)


# Farben fuer das Schwarz-Lila-Erscheinungsbild (RGB-Werte von 0 bis 255)
def rgb_farbe(rot, gruen, blau):
    return f"#{rot:02x}{gruen:02x}{blau:02x}"


HINTERGRUND = rgb_farbe(9, 7, 13)
KARTE = rgb_farbe(21, 16, 29)
EINGABE = rgb_farbe(13, 10, 20)
AKZENT = rgb_farbe(139, 92, 246)
AKZENT_HELL = rgb_farbe(183, 148, 246)
TEXT = rgb_farbe(245, 240, 255)
TEXT_ZWEIT = rgb_farbe(183, 172, 200)
LINIE = rgb_farbe(53, 38, 66)


def aktualisiere_champion_details(champion):
    champion_name.configure(text=champion["name"])
    champion_titel.configure(text=champion["title"])
    beschreibung.configure(text=champion["blurb"])

    for wert, anzeige in stat_werte.items():
        anzeige.configure(text=f"{champion['info'][wert]} / 10")

    rollen.configure(text="  /  ".join(champion["tags"]))
    ressourcen_typ.configure(text=champion["partype"])


def champion_suchen(ereignis=None):
    name = name_eingabe.get().strip()

    if not name:
        status.configure(text="Gib zuerst einen Champion-Namen ein.", fg=AKZENT_HELL)
        name_eingabe.focus_set()
        return

    suchknopf.configure(text="Suche ...", state="disabled")
    status.configure(text="Champion-Daten werden geladen ...", fg=TEXT_ZWEIT)
    fenster.update_idletasks()

    try:
        champion = champion_abrufen(name)
        try:
            bild_daten = champion_splash_abrufen(champion)
        except ChampionAPIError:
            bild_daten = None
    except ChampionNichtGefunden:
        status.configure(text="Champion nicht gefunden. Schreibweise pr\u00fcfen.", fg="#fca5a5")
        messagebox.showerror(
            "Champion nicht gefunden",
            "Pr\u00fcfe den Namen und die Gro\u00df-/Kleinschreibung. Beispiel: Aatrox",
            parent=fenster,
        )
        return
    except ChampionAPIError as fehler:
        status.configure(text="Champion-Daten konnten nicht geladen werden.", fg="#fca5a5")
        messagebox.showerror(
            "API-Fehler",
            str(fehler),
            parent=fenster,
        )
        return
    finally:
        suchknopf.configure(text="Suchen", state="normal")

    splash_angezeigt = False
    if bild_daten is not None and Image is not None:
        try:
            bild = Image.open(BytesIO(bild_daten))
            bild.load()
            max_breite = max(360, min(950, fenster.winfo_width() - 430))
            max_hoehe = max(240, min(520, fenster.winfo_height() - 300))
            resampling = getattr(Image, "Resampling", Image).LANCZOS
            bild.thumbnail((max_breite, max_hoehe), resampling)
            splash_art = ImageTk.PhotoImage(bild)
            bild_label.configure(image=splash_art, text="")
            bild_label.image = splash_art
            splash_angezeigt = True
        except (OSError, tk.TclError):
            bild_label.configure(image="", text="Splash-Art nicht verf\u00fcgbar")
            bild_label.image = None
    elif Image is None:
        bild_label.configure(image="", text="Installiere Pillow, um Splash-Art anzuzeigen.")
        bild_label.image = None
    else:
        bild_label.configure(image="", text="Splash-Art nicht verf\u00fcgbar")
        bild_label.image = None

    aktualisiere_champion_details(champion)
    if splash_angezeigt:
        status.configure(text=f"Daten und Splash-Art f\u00fcr {champion['name']} geladen.", fg="#86efac")
    elif Image is None:
        status.configure(text="Fuer die grosse JPG-Splash-Art wird Pillow benoetigt.", fg=AKZENT_HELL)
    else:
        status.configure(text="Daten geladen; Splash-Art nicht verf\u00fcgbar.", fg=AKZENT_HELL)


# Eigenstaendige GUI-Version: Mini_API_Projekt.py bleibt unveraendert.
fenster = tk.Tk()
fenster.title("Champion Explorer")
fenster.geometry("1120x780")
fenster.minsize(760, 680)
fenster.configure(bg=HINTERGRUND)

schrift = "Segoe UI"

inhalt = tk.Frame(fenster, bg=HINTERGRUND)
inhalt.pack(fill="both", expand=True, padx=34, pady=28)

# Kopfbereich
tk.Label(
    inhalt,
    text="LEAGUE OF LEGENDS  /  DATA EXPLORER",
    bg=HINTERGRUND,
    fg=AKZENT_HELL,
    font=(schrift, 9, "bold"),
).pack(anchor="w")

tk.Label(
    inhalt,
    text="Champion-Suche",
    bg=HINTERGRUND,
    fg=TEXT,
    font=(schrift, 25, "bold"),
).pack(anchor="w", pady=(5, 2))

tk.Label(
    inhalt,
    text="Entdecke die wichtigsten Informationen zu deinem Champion.",
    bg=HINTERGRUND,
    fg=TEXT_ZWEIT,
    font=(schrift, 10),
).pack(anchor="w", pady=(0, 22))

# Suchkarte
suchkarte = tk.Frame(inhalt, bg=KARTE, highlightthickness=1, highlightbackground=LINIE)
suchkarte.pack(fill="x", pady=(0, 18))

tk.Label(
    suchkarte,
    text="CHAMPION-NAME",
    bg=KARTE,
    fg=TEXT_ZWEIT,
    font=(schrift, 9, "bold"),
).pack(anchor="w", padx=16, pady=(13, 7))

suchzeile = tk.Frame(suchkarte, bg=KARTE)
suchzeile.pack(fill="x", padx=14, pady=(0, 14))

name_eingabe = tk.Entry(
    suchzeile,
    bg=EINGABE,
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=(schrift, 11),
    highlightthickness=1,
    highlightbackground=LINIE,
    highlightcolor=AKZENT,
)
name_eingabe.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
name_eingabe.bind("<Return>", champion_suchen)

suchknopf = tk.Button(
    suchzeile,
    text="Suchen",
    command=champion_suchen,
    bg=AKZENT,
    fg="white",
    activebackground=AKZENT_HELL,
    activeforeground="white",
    disabledforeground="#d8ccff",
    relief="flat",
    borderwidth=0,
    cursor="hand2",
    font=(schrift, 10, "bold"),
    padx=20,
    pady=9,
)
suchknopf.pack(side="right")
suchknopf.bind("<Enter>", lambda ereignis: suchknopf.configure(bg=AKZENT_HELL))
suchknopf.bind("<Leave>", lambda ereignis: suchknopf.configure(bg=AKZENT))

# Ergebnisbereich
kopfzeile = tk.Frame(inhalt, bg=HINTERGRUND)
kopfzeile.pack(fill="x", pady=(0, 8))

tk.Label(
    kopfzeile,
    text="CHAMPION-PROFIL",
    bg=HINTERGRUND,
    fg=TEXT_ZWEIT,
    font=(schrift, 9, "bold"),
).pack(side="left")

status = tk.Label(
    kopfzeile,
    text="Bereit f\u00fcr die Suche",
    bg=HINTERGRUND,
    fg=TEXT_ZWEIT,
    font=(schrift, 9),
)
status.pack(side="right")

ergebnis_karte = tk.Frame(inhalt, bg=KARTE, highlightthickness=1, highlightbackground=LINIE)
ergebnis_karte.pack(fill="both", expand=True)

profilbereich = tk.Frame(ergebnis_karte, bg=KARTE)
profilbereich.pack(fill="both", expand=True, padx=16, pady=16)

bild_label = tk.Label(
    profilbereich,
    text="Die Splash-Art erscheint hier",
    bg=EINGABE,
    fg=TEXT_ZWEIT,
    font=(schrift, 11),
    padx=12,
    pady=12,
)
bild_label.pack(side="left", fill="both", expand=True)

details = tk.Frame(profilbereich, bg=KARTE, width=350)
details.pack(side="right", fill="y", padx=(18, 0))
details.pack_propagate(False)

champion_name = tk.Label(
    details,
    text="Champion",
    bg=KARTE,
    fg=TEXT,
    font=(schrift, 23, "bold"),
    anchor="w",
)
champion_name.pack(fill="x", pady=(4, 0))

champion_titel = tk.Label(
    details,
    text="",
    bg=KARTE,
    fg=AKZENT_HELL,
    font=(schrift, 10),
    anchor="w",
    wraplength=330,
    justify="left",
)
champion_titel.pack(fill="x", pady=(2, 12))

tk.Frame(details, bg=LINIE, height=1).pack(fill="x", pady=(0, 12))

tk.Label(
    details,
    text="BESCHREIBUNG",
    bg=KARTE,
    fg=TEXT_ZWEIT,
    font=(schrift, 9, "bold"),
    anchor="w",
).pack(fill="x", pady=(0, 6))

beschreibung = tk.Label(
    details,
    text="Suche einen Champion, um seine Daten zu sehen.",
    bg=EINGABE,
    fg=TEXT,
    font=(schrift, 10),
    justify="left",
    anchor="nw",
    wraplength=310,
    padx=12,
    pady=10,
)
beschreibung.pack(fill="x", pady=(0, 14))

tk.Label(
    details,
    text="KAMPFWERTE",
    bg=KARTE,
    fg=TEXT_ZWEIT,
    font=(schrift, 9, "bold"),
    anchor="w",
).pack(fill="x", pady=(0, 6))

werte_feld = tk.Frame(details, bg=KARTE)
werte_feld.pack(fill="x", pady=(0, 14))
werte_feld.grid_columnconfigure(0, weight=1)
werte_feld.grid_columnconfigure(1, weight=1)

stat_werte = {}
stat_namen = {
    "attack": "ANGRIFF",
    "defense": "VERTEIDIGUNG",
    "magic": "MAGIE",
    "difficulty": "SCHWIERIGKEIT",
}
for index, (wert, titel) in enumerate(stat_namen.items()):
    stat_karte = tk.Frame(werte_feld, bg=EINGABE, padx=9, pady=8)
    stat_karte.grid(row=index // 2, column=index % 2, sticky="ew", padx=3, pady=3)
    tk.Label(
        stat_karte,
        text=titel,
        bg=EINGABE,
        fg=TEXT_ZWEIT,
        font=(schrift, 8, "bold"),
        anchor="w",
    ).pack(fill="x")
    stat_werte[wert] = tk.Label(
        stat_karte,
        text="- / 10",
        bg=EINGABE,
        fg=TEXT,
        font=(schrift, 16, "bold"),
        anchor="w",
    )
    stat_werte[wert].pack(fill="x", pady=(2, 0))

tk.Label(
    details,
    text="ROLLEN",
    bg=KARTE,
    fg=TEXT_ZWEIT,
    font=(schrift, 9, "bold"),
    anchor="w",
).pack(fill="x", pady=(0, 4))

rollen = tk.Label(
    details,
    text="-",
    bg=KARTE,
    fg=TEXT,
    font=(schrift, 11, "bold"),
    anchor="w",
    wraplength=330,
    justify="left",
)
rollen.pack(fill="x", pady=(0, 10))

tk.Label(
    details,
    text="RESSOURCE",
    bg=KARTE,
    fg=TEXT_ZWEIT,
    font=(schrift, 9, "bold"),
    anchor="w",
).pack(fill="x", pady=(0, 4))

ressourcen_typ = tk.Label(
    details,
    text="-",
    bg=KARTE,
    fg=TEXT,
    font=(schrift, 11, "bold"),
    anchor="w",
)
ressourcen_typ.pack(fill="x")

name_eingabe.focus_set()
fenster.mainloop()
