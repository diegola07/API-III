
import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Estatísticas NBA", page_icon="🏀")
st.title("🏀 Estatísticas de Jogos Esportivos")
st.write("Pesquise jogadores da NBA e compare suas estatísticas.")

API_KEY = os.getenv("BALLDONTLIE_API_KEY")
BASE_URL = "https://api.balldontlie.io/v1"

def api_request(endpoint, params=None):
    if not API_KEY:
        raise ValueError("Configure BALLDONTLIE_API_KEY no arquivo .env.")

    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        headers={"Authorization": API_KEY},
        params=params,
        timeout=20
    )
    response.raise_for_status()
    return response.json()


def search_player(name):
    data = api_request("players", {"search": name, "per_page": 100})
    return data.get("data", [])


def get_stats(player_id, season):
    data = api_request(
        "stats",
        {
            "player_ids[]": player_id,
            "seasons[]": season,
            "per_page": 100
        }
    )
    return data.get("data", [])


st.info("Este projeto utiliza dados da NBA fornecidos pela API balldontlie. A disponibilidade depende da sua chave e do plano contratado.")

season = st.number_input(
    "Temporada inicial",
    min_value=1979,
    max_value=2026,
    value=2024
)

player_a = st.text_input("Primeiro jogador", "LeBron James")
player_b = st.text_input("Segundo jogador", "Stephen Curry")

if st.button("🔎 Comparar jogadores"):
    try:
        players_a = search_player(player_a)
        players_b = search_player(player_b)

        if not players_a or not players_b:
            st.warning("Não foi possível encontrar os dois jogadores.")
        else:
            a = players_a[0]
            b = players_b[0]

            stats_a = get_stats(a["id"], int(season))
            stats_b = get_stats(b["id"], int(season))

            def average_stats(stats):
                if not stats:
                    return None

                df = pd.DataFrame(stats)
                columns = ["pts", "reb", "ast", "stl", "blk"]

                available = [c for c in columns if c in df.columns]

                if not available:
                    return None

                return df[available].mean()

            avg_a = average_stats(stats_a)
            avg_b = average_stats(stats_b)

            if avg_a is None or avg_b is None:
                st.warning("Não existem estatísticas disponíveis para essa temporada.")
            else:
                st.session_state["comparison"] = {
                    "a": a,
                    "b": b,
                    "avg_a": avg_a,
                    "avg_b": avg_b
                }

    except requests.RequestException as error:
        st.error(f"Erro na API: {error}")
    except (ValueError, KeyError) as error:
        st.error(str(error))


if "comparison" in st.session_state:
    result = st.session_state["comparison"]

    a = result["a"]
    b = result["b"]
    avg_a = result["avg_a"]
    avg_b = result["avg_b"]

    st.subheader("📊 Comparação de jogadores")

    st.write(f"**{a['first_name']} {a['last_name']}**")
    st.write(f"**{b['first_name']} {b['last_name']}**")

    comparison = pd.DataFrame({
        f"{a['first_name']} {a['last_name']}": avg_a,
        f"{b['first_name']} {b['last_name']}": avg_b
    })

    st.dataframe(comparison.round(2), use_container_width=True)

    st.subheader("📈 Gráfico comparativo")

    fig, ax = plt.subplots(figsize=(10, 5))
    comparison.plot(kind="bar", ax=ax, color=["royalblue", "orange"])

    ax.set_title("Médias por jogo")
    ax.set_ylabel("Média")
    ax.set_xlabel("Estatísticas")
    ax.legend(title="Jogadores")
    plt.xticks(rotation=0)

    st.pyplot(fig)

    st.subheader("🏆 Ranking dos jogadores")

    ranking = comparison.mean(axis=1).sort_values(ascending=False)

    for position, (name, score) in enumerate(ranking.items(), start=1):
        st.write(f"{position}º — {name}: {score:.2f}")

    st.caption(
        "O ranking é uma média simples das estatísticas disponíveis, "
        "não uma classificação oficial da NBA."
    )
