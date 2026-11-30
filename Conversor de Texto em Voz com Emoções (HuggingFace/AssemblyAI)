
import os
import re
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import pyttsx3
import requests
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Texto com Emoções", page_icon="🎙️")
st.title("🎙️ Conversor de Texto em Voz com Emoções")
st.write("Analise sentimentos e transforme textos em arquivos de áudio.")

POSITIVE = ["feliz", "ótimo", "excelente", "amor", "bom", "maravilhoso",
            "incrível", "adorei", "gostei", "alegria", "sucesso"]
NEGATIVE = ["triste", "péssimo", "horrível", "ódio", "ruim", "terrível",
            "problema", "infeliz", "detestei", "medo", "fracasso"]

def analyze_sentiment(text):
    token = os.getenv("HF_TOKEN")
    if token:
        try:
            response = requests.post(
                "https://router.huggingface.co/hf-inference/models/cardiffnlp/twitter-xlm-roberta-base-sentiment",
                headers={"Authorization": f"Bearer {token}"},
                json={"inputs": text},
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            if isinstance(result, list) and result:
                scores = result[0] if isinstance(result[0], list) else result
                best = max(scores, key=lambda x: x["score"])
                label = best["label"].lower()
                if "positive" in label or label == "label_2":
                    return "Positivo"
                if "negative" in label or label == "label_0":
                    return "Negativo"
                return "Neutro"
        except Exception:
            pass

    words = re.findall(r"\w+", text.lower())
    score = sum(w in POSITIVE for w in words) - sum(w in NEGATIVE for w in words)

    if score > 0:
        return "Positivo"
    if score < 0:
        return "Negativo"
    return "Neutro"


def save_audio(text, sentiment, index):
    folder = os.path.join("audios", sentiment.lower())
    os.makedirs(folder, exist_ok=True)
    filename = os.path.join(folder, f"audio_{index}.wav")

    engine = pyttsx3.init()
    engine.setProperty("rate", 155 if sentiment == "Positivo" else 135)
    engine.save_to_file(text, filename)
    engine.runAndWait()
    engine.stop()

    return filename


text_input = st.text_area(
    "Digite seu texto",
    "Estou muito feliz! Hoje foi um dia maravilhoso."
)

if st.button("Analisar e gerar áudio"):
    if not text_input.strip():
        st.warning("Digite algum texto primeiro.")
    else:
        sentiment = analyze_sentiment(text_input)
        st.subheader(f"Sentimento identificado: {sentiment}")

        if sentiment == "Positivo":
            st.success("O texto apresenta sentimento positivo!")
        elif sentiment == "Negativo":
            st.error("O texto apresenta sentimento negativo.")
        else:
            st.info("O texto apresenta sentimento neutro.")

        try:
            filename = save_audio(text_input, sentiment, 1)
            with open(filename, "rb") as audio:
                st.download_button(
                    "⬇️ Baixar áudio",
                    audio.read(),
                    file_name=os.path.basename(filename),
                    mime="audio/wav"
                )
        except Exception as error:
            st.error(f"Não foi possível gerar o áudio: {error}")

st.divider()
st.subheader("📊 Gráfico de polaridade")

examples = [
    "Estou muito feliz e adoro este dia!",
    "Estou triste e tive um dia horrível.",
    "Hoje fui ao mercado comprar pão."
]

results = [analyze_sentiment(t) for t in examples]
counts = pd.Series(results).value_counts().reindex(
    ["Positivo", "Negativo", "Neutro"], fill_value=0
)

fig, ax = plt.subplots()
counts.plot(kind="bar", color=["green", "red", "gray"], ax=ax)
ax.set_ylabel("Quantidade")
ax.set_title("Análise de sentimentos dos textos de exemplo")
st.pyplot(fig)

st.caption("A análise alternativa por palavras é simplificada. Para resultados melhores em português, configure o token Hugging Face.")
