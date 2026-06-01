#!/usr/bin/env python3
"""Módulo con ChessApiDownloader para descargar datos de Chess.com usando una API REST."""
from typing import Any, Dict, List

import pandas as pd
import requests


class ChessApiDownloader:
    """Descarga registros desde una API."""

    def __init__(self, base_url: str, headers: Dict[str, str], timeout: int = 15):
        self.base_url = base_url.rstrip("/")
        self.headers = headers
        self.timeout = timeout

    def get_url(self, endpoint: str):
        """Función para construir la URL completa juntando la base_url y el endpoint."""

        url = self.base_url + "/" + endpoint.lstrip("/")
        return url

    def get_profile(self, username: str):
        """Función que devuelve el perfil del jugador."""

        url = self.get_url(f"player/{username}")
        resp = requests.get(url, headers=self.headers, timeout=self.timeout)
        resp.raise_for_status()
        profile = resp.json()

        # Cogemos ciertas variables
        player_id = profile.get("player_id")
        name = profile.get("name")
        title = profile.get("title")
        followers = profile.get("followers")
        country = profile.get("country")
        location = profile.get("location")
        last_online = profile.get("last_online")
        joined = profile.get("joined")
        status = profile.get("status")
        is_streamer = profile.get("is_streamer")
        twitch_url = profile.get("twitch_url")
        verified = profile.get("verified")

        # Devolvemos un diccionario con las variables que nos interesan
        prof_data = {
            "player_id": player_id,
            "name": name,
            "title": title,
            "followers": followers,
            "country": country,
            "location": location,
            "last_online": last_online,
            "joined": joined,
            "status": status,
            "is_streamer": is_streamer,
            "twitch_url": twitch_url,
            "verified": verified,
        }

        return prof_data


    def get_games_month(self, username: str, year: int, month: int, max_records: int = 200) -> List[Dict[str, Any]]:
        """Devuelve una lista de partidas para un usuario en un año y mes específicos."""

        url = self.get_url(f"player/{username}/games/{year}/{month:02d}")
        resp = requests.get(url, headers=self.headers, timeout=self.timeout)
        resp.raise_for_status()
        games_data = resp.json()
        games = games_data.get("games", [])

        result = []
        for game in games[:max_records]:
            result.append({
                "uuid": game.get("uuid"),
                "url": game.get("url"),
                "time_control": game.get("time_control"),
                "white": game.get("white"),
                "black": game.get("black"),
                "accuracies": game.get("accuracies"),
                "time_class": game.get("time_class"),
                "rated": game.get("rated"),
            })

        return result

    def get_games_month_df(self, username: str, year: int, month: int, max_records: int = 200) -> "pd.DataFrame":
        """Devuelve un DataFrame aplanado con las partidas del mes solicitado, listo para BigQuery."""
        games = self.get_games_month(username, year, month, max_records=max_records)
        df = pd.DataFrame(games)

        # Extraer white y black en columnas separadas
        df["white_username"] = df["white"].apply(lambda x: x.get("username") if isinstance(x, dict) else None)
        df["white_rating"] = df["white"].apply(lambda x: x.get("rating") if isinstance(x, dict) else None)
        df["white_result"] = df["white"].apply(lambda x: x.get("result") if isinstance(x, dict) else None)
        df["black_username"] = df["black"].apply(lambda x: x.get("username") if isinstance(x, dict) else None)
        df["black_rating"] = df["black"].apply(lambda x: x.get("rating") if isinstance(x, dict) else None)
        df["black_result"] = df["black"].apply(lambda x: x.get("result") if isinstance(x, dict) else None)

        # Eliminar columnas anidadas y pgn
        df = df.drop(["white", "black", "pgn"], axis=1, errors="ignore")

        return df
    
    def get_profile_df(self, username: str) -> "pd.DataFrame":
        """Devuelve un DataFrame con el perfil del jugador."""
        profile = self.get_profile(username)
        return pd.DataFrame([profile])
    


         




