import pandas as pd
import plotly.express as px
import streamlit as st

TAXA_EUR = 0.007  # 1 Tk ≈ 0,007 €

df = pd.read_csv("UsedCarInfo.csv")

# km, cc e preço vêm como texto
df["kilometers_run"] = df["kilometers_run"].str.replace(" km", "")
df["kilometers_run"] = df["kilometers_run"].str.replace(",", "")
df["kilometers_run"] = pd.to_numeric(df["kilometers_run"], errors="coerce")

df["energy_capacity"] = df["energy_capacity"].str.replace(" cc", "")
df["energy_capacity"] = df["energy_capacity"].str.replace(",", "")
df["energy_capacity"] = pd.to_numeric(df["energy_capacity"], errors="coerce")

df["price"] = df["price"].str.replace("Tk ", "")
df["price"] = df["price"].str.replace(",", "")
df["price"] = pd.to_numeric(df["price"], errors="coerce")

# havia uma linha suja, por isso removo as vazias
df = df.dropna(subset=["kilometers_run", "energy_capacity", "price"])

df["brand"] = df["brand"].str.replace(
    "Range Rover", "Land Rover"
)  # Range Rover faz parte da Land Rover

df["price_eur"] = (df["price"] * TAXA_EUR).round(0).astype(int)

# PÁGINA
st.title("Mercado de carros usados")
st.caption("Fonte dos dados: Mendeley Data (Used Car Price Prediction Dataset). "
           "Preços originais em Tk, convertidos em euros a 0,007 (valor aproximado).")

# filtros na barra lateral
st.sidebar.header("Filtros")

todas_marcas = sorted(df["brand"].unique())
marcas = st.sidebar.multiselect("Marca", options=todas_marcas, default=todas_marcas)

ano_min = int(df["year_of_manufacture"].min())
ano_max = int(df["year_of_manufacture"].max())
anos = st.sidebar.slider("Ano de fabrico", ano_min, ano_max, (ano_min, ano_max))

cond_marca = df["brand"].isin(marcas)
cond_ano = (df["year_of_manufacture"] >= anos[0]) & (
    df["year_of_manufacture"] <= anos[1]
)
df_filtrado = df[cond_marca & cond_ano]
excluir_zero = st.sidebar.checkbox("Excluir carros com 0 km")
if excluir_zero:
    df_filtrado = df_filtrado[df_filtrado["kilometers_run"] > 0]

# se o filtro não deixar nenhum carro, paro a página
if len(df_filtrado) == 0:
    st.warning("Nenhum carro corresponde aos filtros.")
    st.stop()

# números principais
col1, col2, col3 = st.columns(3)
col1.metric("Número de carros", len(df_filtrado))
col2.metric("Preço médio", f"{df_filtrado['price_eur'].mean():,.0f} €")
col3.metric("Preço mediano", f"{df_filtrado['price_eur'].median():,.0f} €")

# gráfico 1
avg_price = df_filtrado.groupby("brand", as_index=False)["price_eur"].mean()
fig_price = px.bar(
    avg_price,
    x="brand",
    y="price_eur",
    title="Preço médio por marca",
    labels={"brand": "Marca", "price_eur": "Preço médio (€)"},
)
st.plotly_chart(fig_price)

# gráfico 2
avg_km = df_filtrado.groupby("brand", as_index=False)["kilometers_run"].mean()
fig_km = px.bar(
    avg_km,
    x="brand",
    y="kilometers_run",
    title="Quilómetros médios por marca",
    labels={"brand": "Marca", "kilometers_run": "Quilómetros"},
)
st.plotly_chart(fig_km)

# gráfico 3: preço vs quilómetros
fig_scatter = px.scatter(
    df_filtrado,
    x="kilometers_run",
    y="price_eur",
    color="fuel_type",
    title="Preço vs quilómetros",
    labels={
        "kilometers_run": "Quilómetros",
        "price_eur": "Preço (€)",
        "fuel_type": "Combustível",
    },
)
st.plotly_chart(fig_scatter)

# gráfico 4: combustíveis mais comuns
fuel_count = df_filtrado.groupby("fuel_type", as_index=False).size()
fuel_count = fuel_count.sort_values("size", ascending=False).head(6)
fuel_count = fuel_count.sort_values("size")
fig_fuel = px.bar(
    fuel_count,
    x="size",
    y="fuel_type",
    orientation="h",
    title="Combustíveis mais comuns",
    labels={"size": "Número de carros", "fuel_type": "Combustível"},
)
st.plotly_chart(fig_fuel)

# gráfico 5: distribuição dos preços
fig_hist = px.histogram(df_filtrado, x="price_eur", nbins=40,
                        title="Distribuição dos preços",
                        labels={"price_eur": "Preço (€)"})
fig_hist.update_layout(yaxis_title="Número de carros")
st.plotly_chart(fig_hist)

#tabela de dados
with st.expander("Ver dados"):
    st.dataframe(df_filtrado[["brand", "model", "year_of_manufacture",
                              "kilometers_run", "price_eur"]])

st.subheader("Conclusões")
st.write("- A marca mais cara em média é ... .")
st.write("- Os carros com mais quilómetros tendem a ser ... .")
st.write("- Os combustíveis mais comuns são ... .")