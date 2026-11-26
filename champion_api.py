import requests


API_VERSION = "13.22.1"
API_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion/{name}.json"


class ChampionNichtGefunden(Exception):
    """Wird ausgeloest, wenn die API den Champion nicht kennt."""


class ChampionAPIError(Exception):
    """Wird ausgeloest, wenn die API nicht erreichbar ist oder Daten fehlen."""


def champion_abrufen(name):
    """Laedt die Daten eines Champions und gibt dessen Daten-Dictionary zurueck."""
    name = name.strip()
    if not name:
        raise ValueError("Der Champion-Name darf nicht leer sein.")

    url = API_URL.format(version=API_VERSION, name=name)

    try:
        response = requests.get(url, timeout=10)
    except requests.exceptions.RequestException as fehler:
        raise ChampionAPIError("Die API ist nicht erreichbar.") from fehler

    if response.status_code == 404:
        raise ChampionNichtGefunden(name)

    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as fehler:
        raise ChampionAPIError(f"Die API hat einen Fehler gemeldet (HTTP {response.status_code}).") from fehler

    try:
        daten = response.json()
        return daten["data"][name]
    except (ValueError, KeyError, TypeError) as fehler:
        raise ChampionAPIError("Die API-Antwort enthaelt keine g\u00fcltigen Champion-Daten.") from fehler


def champion_splash_abrufen(champion):
    """Laedt die grosse Splash-Art des Standard-Skins als JPEG-Bytes."""
    try:
        champion_id = champion["id"]
    except (KeyError, TypeError) as fehler:
        raise ChampionAPIError("In den Champion-Daten wurde keine ID gefunden.") from fehler

    bild_url = f"https://ddragon.leagueoflegends.com/cdn/img/champion/splash/{champion_id}_0.jpg"

    try:
        response = requests.get(bild_url, timeout=10)
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as fehler:
        raise ChampionAPIError("Die Champion-Splash-Art konnte nicht geladen werden.") from fehler
