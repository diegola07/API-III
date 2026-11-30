
import requests
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Busca de Livros", page_icon="📚")
st.title("📚 Sistema de Busca de Livros")
st.write("Pesquise livros por título ou autor usando Google Books.")

query = st.text_input("Digite o título ou autor", "Harry Potter")
max_results = st.slider("Quantidade de resultados", 10, 40, 20)


def search_books(query, max_results):
    url = "https://www.googleapis.com/books/v1/volumes"
    params = {
        "q": query,
        "maxResults": max_results,
        "orderBy": "relevance",
        "printType": "books"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    books = []

    for item in data.get("items", []):
        info = item.get("volumeInfo", {})

        books.append({
            "Título": info.get("title", "Sem título"),
            "Autores": ", ".join(info.get("authors", ["Desconhecido"])),
            "Ano": str(info.get("publishedDate", "Não informado"))[:4],
            "Categorias": ", ".join(info.get("categories", ["Não informado"])),
            "Editora": info.get("publisher", "Não informada"),
            "Link": info.get("infoLink", "")
        })

    return pd.DataFrame(books)


if st.button("🔎 Buscar livros"):
    if not query.strip():
        st.warning("Digite um título ou autor.")
    else:
        try:
            df = search_books(query, max_results)

            if df.empty:
                st.warning("Nenhum livro encontrado.")
            else:
                st.session_state["books"] = df

        except requests.RequestException as error:
            st.error(f"Erro ao consultar Google Books: {error}")


if "books" in st.session_state:
    df = st.session_state["books"]

    st.subheader(f"📖 {len(df)} livros encontrados")
    st.dataframe(df, use_container_width=True)

    st.subheader("🏆 Os 10 livros mais antigos")

    dated = df[df["Ano"].str.fullmatch(r"\d{4}", na=False)].copy()
    dated["Ano_num"] = pd.to_numeric(dated["Ano"])

    oldest = dated.sort_values("Ano_num").head(10)
    st.dataframe(
        oldest.drop(columns=["Ano_num"]),
        use_container_width=True
    )

    st.subheader("📊 Livros por ano de publicação")

    if not dated.empty:
        year_counts = dated["Ano"].value_counts().sort_index()
        fig, ax = plt.subplots()
        year_counts.plot(kind="bar", ax=ax, color="steelblue")
        ax.set_xlabel("Ano")
        ax.set_ylabel("Quantidade")
        st.pyplot(fig)

    st.subheader("📚 Gêneros mais encontrados")

    categories = (
        df["Categorias"]
        .str.split(", ")
        .explode()
    )

    categories = categories[categories != "Não informado"]

    if not categories.empty:
        genre_counts = categories.value_counts().head(10)
        fig, ax = plt.subplots()
        genre_counts.plot(kind="barh", ax=ax, color="orange")
        ax.set_xlabel("Quantidade")
        st.pyplot(fig)

    csv = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "⬇️ Baixar resultados em CSV",
        csv,
        "livros.csv",
        "text/csv"
    )
