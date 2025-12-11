import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from nba_api.stats.endpoints import commonplayerinfo, playergamelog
from nba_api.stats.static import players
from nba_api.stats.library.http import NBAStatsHTTP

NBAStatsHTTP.headers = {
    "User-Agent": st.secrets["NBA_HEADERS"]["USER_AGENT"],
    "Referer": st.secrets["NBA_HEADERS"]["REFERER"],
    "Accept": "application/json, text/plain, */*",
}

# configuracion
st.set_page_config(page_title="NBA Dashboard", layout="wide")
st.title("🏀 NBA Real-Time Stats Dashboard")

st.sidebar.header("🔎 Buscar jugador")
player_name = st.sidebar.text_input("Nombre del jugador (ej: LeBron James):", "")

#buscar jugador
def search_player(name):
    name = name.strip().lower()
    matches = players.find_players_by_full_name(name)

    if len(matches) == 0:
        return None

    return matches[0] 

player = search_player(player_name)

if not player:
    st.info("Ingresá un jugador válido para ver sus estadísticas.")
    st.stop()

player_id = player["id"]
full_name = f"{player['first_name']} {player['last_name']}"

#info del jugador
info = commonplayerinfo.CommonPlayerInfo(player_id=player_id).get_dict()
info_data = info["resultSets"][0]["rowSet"][0]
info_headers = info["resultSets"][0]["headers"]

info_dict = dict(zip(info_headers, info_data))

st.subheader(f"Jugador: **{full_name}**")
st.write(f"Equipo: {info_dict.get('TEAM_CITY', '')} {info_dict.get('TEAM_NAME', '')}")
st.write(f"Posición: {info_dict.get('POSITION', 'N/A')}")

#retorna estadisticas del jugador
def get_player_stats(player_id):
    gamelog = playergamelog.PlayerGameLog(player_id=player_id, season="2024-25")
    df = gamelog.get_data_frames()[0]
    return df

stats_df = get_player_stats(player_id)

if stats_df.empty:
    st.warning("No hay estadísticas disponibles para este jugador.")
    st.stop()

stats_df.rename(columns={
    "PTS": "pts",
    "REB": "reb",
    "AST": "ast",
    "GAME_DATE": "game_date",
    "SEASON_ID": "season"
}, inplace=True)

# Convertir season a número
stats_df["season"] = stats_df["season"].astype(str).str[-4:].astype(int)

#muestra la tabla de estadisticas
st.subheader("📋 Estadísticas por partido")
st.dataframe(stats_df[["season", "pts", "reb", "ast", "game_date"]])

#puntos de la temp
st.subheader("📊 Puntos por temporada")

points_per_season = stats_df.groupby("season")["pts"].mean()

fig, ax = plt.subplots()
points_per_season.plot(kind="bar", ax=ax)
ax.set_ylabel("Promedio de puntos")
ax.set_xlabel("Temporada")
ax.set_title("Promedio de puntos por temporada")

st.pyplot(fig)
