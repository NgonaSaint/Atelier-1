# tools.py
"""Outils que l'agent peut appeler.

Ce sont des fonctions Python normales. Les docstrings sont importantes :
le LLM les lit (via TOOLS_SCHEMA) pour décider quel outil appeler.
"""

import os
from pathlib import Path
from datetime import datetime

import requests


# --- Outils de base (ceux du workshop) ---------------------------------

def get_current_time() -> str:
    """Renvoie l'heure et la date courantes au format ISO 8601."""
    return datetime.now().isoformat()


def list_directory(path: str) -> list[str]:
    """Liste les fichiers et dossiers d'un chemin donné."""
    return os.listdir(os.path.expanduser(path))


def read_file(path: str) -> str:
    """Lit le contenu d'un fichier texte (4096 premiers caractères)."""
    content = Path(os.path.expanduser(path)).read_text(encoding="utf-8")
    return content[:4096]


# --- Outil perso 1 : API publique (météo, sans clé) --------------------

def get_weather(city: str) -> str:
    """Renvoie la météo actuelle d'une ville (température + vent).

    Utilise l'API gratuite Open-Meteo, aucune clé requise.
    """
    # 1) Géocodage : nom de ville -> latitude / longitude
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "fr"},
        timeout=10,
    ).json()
    if not geo.get("results"):
        return f"Ville introuvable : {city}"
    loc = geo["results"][0]

    # 2) Météo actuelle à ces coordonnées
    meteo = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": loc["latitude"],
            "longitude": loc["longitude"],
            "current": "temperature_2m,wind_speed_10m,weather_code",
        },
        timeout=10,
    ).json()
    cur = meteo["current"]
    return (
        f"{loc['name']} ({loc.get('country', '')}) : "
        f"{cur['temperature_2m']}°C, vent {cur['wind_speed_10m']} km/h "
        f"(code météo {cur['weather_code']})"
    )


# --- Outil perso 2 : interaction système (stats d'un dossier) ----------

def get_directory_stats(path: str) -> str:
    """Statistiques d'un dossier : nombre de fichiers, taille totale (Mo)
    et nom du fichier le plus récemment modifié.
    """
    base = Path(os.path.expanduser(path))
    if not base.is_dir():
        return f"Ce n'est pas un dossier : {path}"
    files = [f for f in base.iterdir() if f.is_file()]
    if not files:
        return f"{path} : aucun fichier."
    total = sum(f.stat().st_size for f in files)
    latest = max(files, key=lambda f: f.stat().st_mtime)
    return (
        f"{path} : {len(files)} fichier(s), "
        f"{total / 1_048_576:.2f} Mo au total. "
        f"Fichier le plus récent : {latest.name}"
    )


# --- Registre des outils -----------------------------------------------

TOOLS = {
    "get_current_time": get_current_time,
    "list_directory": list_directory,
    "read_file": read_file,
    "get_weather": get_weather,
    "get_directory_stats": get_directory_stats,
}


# --- Description JSON-Schema (lue par le LLM) ---------------------------

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Renvoie l'heure et la date courantes.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "Liste les fichiers et dossiers d'un chemin donné.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin du dossier, ex: ~/Downloads",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Lit le contenu d'un fichier texte.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin du fichier à lire",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Renvoie la météo actuelle d'une ville (température, vent).",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Nom de la ville, ex: Paris",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_directory_stats",
            "description": (
                "Statistiques d'un dossier : nombre de fichiers, "
                "taille totale et fichier le plus récent."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin du dossier à analyser",
                    }
                },
                "required": ["path"],
            },
        },
    },
]
