import pandas as pd
import plotly.express as px
import streamlit as st

TAXA_EUR = 0.007  # 1 Tk vale mais ou menos 0,007 €

carros = pd.read_csv("UsedCarInfo.csv")

# os km, os cc e o preço vêm como texto, por isso tiro as letras e as vírgulas
carros["kilometers_run"] = carros["kilometers_run"].str.replace(" km", "")
carros["kilometers_run"] = carros["kilometers_run"].str.replace(",", "")
carros["kilometers_run"] = pd.to_numeric(carros["kilometers_run"], errors="coerce")

carros["energy_capacity"] = carros["energy_capacity"].str.replace(" cc", "")
carros["energy_capacity"] = carros["energy_capacity"].str.replace(",", "")
carros["energy_capacity"] = pd.to_numeric(carros["energy_capacity"], errors="coerce")

carros["price"] = carros["price"].str.replace("Tk ", "")
carros["price"] = carros["price"].str.replace(",", "")
carros["price"] = pd.to_numeric(carros["price"], errors="coerce")

# havia uma linha com lixo, por isso tiro as linhas vazias
carros = carros.dropna(subset=["kilometers_run", "energy_capacity", "price"])

# o Range Rover é da Land Rover, por isso junto as duas
carros["brand"] = carros["brand"].str.replace("Range Rover", "Land Rover")

carros["price_eur"] = (carros["price"] * TAXA_EUR).round(0).astype(int)

# PÁGINA
st.title("Mercado de carros usados")
st.caption("Fonte dos dados: Mendeley Data. Preços convertidos de Tk para euros (valor aproximado).")

# filtros do lado esquerdo
st.sidebar.header("Filtros")

todas = sorted(carros["brand"].unique())
marcas = st.sidebar.multiselect("Marca", options=todas, default=todas)

ano_min = int(carros["year_of_manufacture"].min())
ano_max = int(carros["year_of_manufacture"].max())
anos = st.sidebar.slider("Ano de fabrico", ano_min, ano_max, (ano_min, ano_max))

sem_zero = st.sidebar.checkbox("Excluir carros com 0 km")

cond_marca = carros["brand"].isin(marcas)
cond_de = carros["year_of_manufacture"] >= anos[0]
cond_ate = carros["year_of_manufacture"] <= anos[1]
filtrados = carros[cond_marca & cond_de & cond_ate]

if sem_zero:
    filtrados = filtrados[filtrados["kilometers_run"] > 0]

# se não sobrar nenhum carro, paro a página
if len(filtrados) == 0:
    st.warning("Nenhum carro corresponde aos filtros.")
    st.stop()

# números principais
total = len(filtrados)
media = round(filtrados["price_eur"].mean())
mediana = round(filtrados["price_eur"].median())

col1, col2, col3 = st.columns(3)
col1.metric("Número de carros", total)
col2.metric("Preço médio (€)", media)
col3.metric("Preço mediano (€)", mediana)

# gráfico 1: preço médio por marca
preco_marca = filtrados.groupby("brand", as_index=False)["price_eur"].mean()
graf_preco = px.bar(preco_marca, x="brand", y="price_eur",
                    title="Preço médio por marca",
                    labels={"brand": "Marca", "price_eur": "Preço médio (€)"})
st.plotly_chart(graf_preco)

# gráfico 2: quilómetros médios por marca
km_marca = filtrados.groupby("brand", as_index=False)["kilometers_run"].mean()
graf_km = px.bar(km_marca, x="brand", y="kilometers_run",
                 title="Quilómetros médios por marca",
                 labels={"brand": "Marca", "kilometers_run": "Quilómetros"})
st.plotly_chart(graf_km)

# gráfico 3: só carros até 100 000 €, senão os muito caros estragam o gráfico
baratos = filtrados[filtrados["price_eur"] < 100000]
graf_preco_km = px.scatter(baratos, x="kilometers_run", y="price_eur",
                           title="Preço vs quilómetros (carros até 100 000 €)",
                           labels={"kilometers_run": "Quilómetros", "price_eur": "Preço (€)"})
st.plotly_chart(graf_preco_km)

# gráfico 4: preço médio por caixa de velocidades
preco_caixa = filtrados.groupby("transmission", as_index=False)["price_eur"].mean()
graf_caixa = px.bar(preco_caixa, x="transmission", y="price_eur",
                    title="Preço médio por caixa de velocidades",
                    labels={"transmission": "Caixa de velocidades", "price_eur": "Preço médio (€)"})
st.plotly_chart(graf_caixa)

# tabela com os dados
st.subheader("Dados")
st.dataframe(filtrados)