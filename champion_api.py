"""Lädt Champion-Daten und Bilder für die GUI."""

# Bibliothek zum Senden von Internet-Anfragen.
import requests

# Version der verwendeten Data-Dragon-Daten.
API_VERSION = "13.22.1"

# Vorlage der Champion-JSON-Adresse; Platzhalter werden später ersetzt.
API_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion/{name}.json"


# Eigener Exception-Typ für einen nicht vorhandenen Champion.
class ChampionNichtGefunden(Exception):
    """Fehler für unbekannte Champion-Namen."""


# Eigener Exception-Typ für allgemeine API- und Datenprobleme.
class ChampionAPIError(Exception):
    """Fehler für API- und Datenprobleme."""


# Funktion, die den Suchnamen erhält und Champion-Daten zurückgibt.
def champion_abrufen(name):
    """Lädt den Datensatz des angegebenen Champions."""
    # Entfernt Leerzeichen am Anfang und Ende des Namens.
    name = name.strip()
    # Prüft, ob der bereinigte Name leer ist.
    if not name:
        # raise löst einen Fehler aus; ValueError bedeutet hier „ungültiger Wert“.
        raise ValueError("Der Champion-Name darf nicht leer sein.")

    # Setzt Version und Name in die URL-Platzhalter ein.
    url = API_URL.format(version=API_VERSION, name=name)

    # try markiert Code, dessen Fehler im folgenden except behandelt werden.
    try:
        # GET fordert die URL an; timeout begrenzt die Wartezeit auf zehn Sekunden.
        response = requests.get(url, timeout=10)
    # RequestException umfasst mögliche Netzwerkfehler von requests.
    except requests.exceptions.RequestException as fehler:
        # ChampionAPIError vereinheitlicht den Fehler; from bewahrt seine Ursache.
        raise ChampionAPIError("Die API ist nicht erreichbar.") from fehler

    # status_code ist die Antwortnummer; 404 bedeutet „nicht gefunden“.
    if response.status_code == 404:
        # Meldet diesen besonderen Fall mit dem gesuchten Namen.
        raise ChampionNichtGefunden(name)

    # Prüft auf andere erfolglose HTTP-Antworten.
    try:
        # Wirft bei einem HTTP-Fehler eine Exception (Programmfehler) aus.
        response.raise_for_status()
    # HTTPError bezeichnet eine erfolglose Antwort des Webservers.
    except requests.exceptions.HTTPError as fehler:
        # Der f-String setzt den tatsächlichen HTTP-Status in die Meldung ein.
        raise ChampionAPIError(f"Die API hat einen Fehler gemeldet (HTTP {response.status_code}).") from fehler

    # Verarbeitet die Antwort als JSON und sucht darin den Champion.
    try:
        # Wandelt den JSON-Text in Python-Daten wie Dictionaries und Listen um.
        daten = response.json()
        # Holt den Champion aus dem Dictionary und gibt ihn an den Aufrufer zurück.
        return daten["data"][name]
    # Fängt ungültiges JSON, fehlende Schlüssel und unpassende Datentypen ab.
    except (ValueError, KeyError, TypeError) as fehler:
        # Meldet eine unbrauchbare Antwort und bewahrt die ursprüngliche Ursache.
        raise ChampionAPIError("Die API-Antwort enthält keine gültigen Champion-Daten.") from fehler


# Funktion, die einen Champion-Datensatz erhält und dessen Bild lädt.
def champion_splash_abrufen(champion):
    """Lädt das Standard-Splash-Art-Bild als Bytes."""
    # Bytes sind binäre Daten, wie sie Bilddateien enthalten.
    try:
        # Liest die Champion-ID aus dem Datensatz.
        champion_id = champion["id"]
    # KeyError heißt „Schlüssel fehlt“; TypeError heißt „falscher Datentyp“.
    except (KeyError, TypeError) as fehler:
        # Meldet fehlende oder unbrauchbare Champion-Daten.
        raise ChampionAPIError("In den Champion-Daten wurde keine ID gefunden.") from fehler

    # _0 in der Adresse kennzeichnet das Bild des Standard-Skins.
    bild_url = f"https://ddragon.leagueoflegends.com/cdn/img/champion/splash/{champion_id}_0.jpg"

    # Lädt das Bild; mögliche Netzwerkfehler werden anschließend abgefangen.
    try:
        # Fordert das Bild an und wartet höchstens zehn Sekunden.
        response = requests.get(bild_url, timeout=10)
        # Prüft, ob der Webserver das Bild erfolgreich geliefert hat.
        response.raise_for_status()
        # Gibt die Bilddatei als Bytes an die GUI zurück.
        return response.content
    # Fängt Netzwerk- und HTTP-Fehler der Bildanfrage ab.
    except requests.exceptions.RequestException as fehler:
        # Meldet den Bildfehler und bewahrt mit from dessen ursprüngliche Ursache.
        raise ChampionAPIError("Die Champion-Splash-Art konnte nicht geladen werden.") from fehler
