import streamlit as st
import pandas as pd
import plotly.express as px
from fpdf import FPDF
import datetime
import os

# ---------------- CONFIGURACIÓN ----------------

st.set_page_config(
    page_title="Dashboard Ejecutivo — Despacho Contable",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_EXCEL = os.path.join(BASE_DIR, "clientes.xlsx")

# ---------------- ORDEN DE MESES ----------------

orden_meses = [
"Enero","Febrero","Marzo","Abril","Mayo","Junio",
"Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"
]

# ---------------- CARGAR DATOS ----------------

@st.cache_data
def cargar_datos():

    df = pd.read_excel(ARCHIVO_EXCEL, sheet_name="Dashboard")

    df.columns = df.columns.str.strip().str.lower()

    # limpiar guiones
    df = df.replace("-", 0)

    columnas = ["ingreso","gasto","isr_estimado","iva_estimado"]

    for col in columnas:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["utilidad"] = df["ingreso"] - df["gasto"]

    df["mes"] = pd.Categorical(
        df["mes"],
        categories=orden_meses,
        ordered=True
    )

    return df

df = cargar_datos()

# ---------------- SIDEBAR ----------------

st.sidebar.title("Controles")

cliente_sel = st.sidebar.selectbox(
    "Seleccionar Cliente",
    ["Todos"] + sorted(df["nombre"].dropna().unique())
)

mes_sel = st.sidebar.selectbox(
    "Seleccionar Mes",
    ["Todos"] + orden_meses
)

# ---------------- FILTROS ----------------

df_view = df.copy()

if cliente_sel != "Todos":
    df_view = df_view[df_view["nombre"] == cliente_sel]

if mes_sel != "Todos":
    df_view = df_view[df_view["mes"] == mes_sel]

# ---------------- HEADER ----------------

st.title("📊 Dashboard Ejecutivo")

st.caption(f"Cliente: **{cliente_sel}** | Mes: **{mes_sel}**")

# ---------------- KPIs ----------------

col1,col2,col3,col4,col5 = st.columns(5)

total_ing = df_view["ingreso"].sum()
total_gas = df_view["gasto"].sum()
total_util = df_view["utilidad"].sum()
total_isr = df_view["isr_estimado"].sum()
total_iva = df_view["iva_estimado"].sum()

with col1:
    st.metric("Ingresos", f"${total_ing:,.0f}")

with col2:
    st.metric("Gastos", f"${total_gas:,.0f}")

with col3:
    st.metric("Utilidad", f"${total_util:,.0f}")

with col4:
    st.metric("ISR Estimado", f"${total_isr:,.0f}")

with col5:
    st.metric("IVA Estimado", f"${total_iva:,.0f}")

st.divider()

# ---------------- RENDIMIENTO MENSUAL ----------------

colA, colB = st.columns(2)

with colA:

    st.subheader("Ingresos vs Gastos")

    df_plot = df_view.groupby("mes")[["ingreso","gasto","utilidad"]].sum().reset_index()

    fig = px.bar(
        df_plot,
        x="mes",
        y=["ingreso","gasto"],
        barmode="group"
    )

    fig.add_scatter(
        x=df_plot["mes"],
        y=df_plot["utilidad"],
        name="Utilidad"
    )

    st.plotly_chart(fig, width="stretch")


with colB:

    st.subheader("Carga Fiscal")

    df_imp = df_view.groupby("mes")[["isr_estimado","iva_estimado"]].sum().reset_index()

    fig2 = px.bar(
        df_imp,
        x="mes",
        y=["isr_estimado","iva_estimado"],
        barmode="group"
    )

    st.plotly_chart(fig2, width="stretch")

# ---------------- ANALISIS CLIENTES ----------------

st.divider()

st.subheader("Comparativo de Clientes")

df_cli = df.groupby("nombre")[["ingreso","gasto","utilidad"]].sum().reset_index()

fig3 = px.bar(
    df_cli,
    x="nombre",
    y=["ingreso","gasto"],
    barmode="group"
)

st.plotly_chart(fig3, width="stretch")

# ---------------- TABLA ----------------

st.divider()

st.subheader("Detalle")

st.dataframe(
    df_view[[
        "mes",
        "nombre",
        "ingreso",
        "gasto",
        "utilidad",
        "isr_estimado",
        "iva_estimado"
    ]],
    width="stretch"
)
