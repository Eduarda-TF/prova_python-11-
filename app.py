import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Transporte Coletivo de BH", layout="wide")

@st.cache_data
def carregar_dados():
    df = pd.read_csv("dados_transporte_bh.csv", sep=";", skipinitialspace=True)
    df.columns = df.columns.str.strip()
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    df["LINHA"] = df["LINHA"].astype(str).str.strip()
    df["TOTAL USUARIOS"] = pd.to_numeric(df["TOTAL USUARIOS"], errors="coerce").fillna(0)
    df_linhas = df.groupby("LINHA", as_index=False)["TOTAL USUARIOS"].sum()
    df_linhas = df_linhas.sort_values("TOTAL USUARIOS", ascending=False)
    return df_linhas

st.title("Transporte Coletivo de Belo Horizonte")
st.header("Total de usuários por linha de ônibus")

try:
    df_linhas = carregar_dados()

    opcao = st.sidebar.radio(
        "Selecione a visualização:",
        ["Tabela", "Gráficos"]
    )

    if opcao == "Tabela":
        st.header("Tabela de usuários por linha")
        st.dataframe(df_linhas, use_container_width=True, hide_index=True)

    elif opcao == "Gráficos":
        st.header("Linhas com mais usuários")
        top5 = df_linhas.nlargest(5, "TOTAL USUARIOS").sort_values("TOTAL USUARIOS", ascending=True)
        fig_top = px.bar(
            top5,
            x="TOTAL USUARIOS",
            y="LINHA",
            orientation="h",
            title="5 linhas que transportam mais usuários",
            labels={"LINHA": "Linha de ônibus", "TOTAL USUARIOS": "Total de usuários"}
        )
        st.plotly_chart(fig_top, use_container_width=True)

        st.header("Linhas com menos usuários")
        bottom5 = df_linhas.nsmallest(5, "TOTAL USUARIOS").sort_values("TOTAL USUARIOS", ascending=False)
        fig_bottom = px.bar(
            bottom5,
            x="TOTAL USUARIOS",
            y="LINHA",
            orientation="h",
            title="5 linhas que transportam menos usuários",
            labels={"LINHA": "Linha de ônibus", "TOTAL USUARIOS": "Total de usuários"}
        )
        st.plotly_chart(fig_bottom, use_container_width=True)

    st.markdown("---")
    st.caption("Fonte: Dados abertos da Prefeitura de Belo Horizonte — https://dados.pbh.gov.br/")

except FileNotFoundError:
    st.error("Não foi possível encontrar o arquivo dados_transporte_bh.csv. Coloque-o na mesma pasta do app.py.")
except Exception as erro:
    st.error(f"Ocorreu um erro ao carregar os dados: {erro}")
