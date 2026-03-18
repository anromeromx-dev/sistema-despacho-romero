import streamlit as st
import pandas as pd
import plotly.express as px
import subprocess
import sys
import os

st.set_page_config(
    page_title="Sistema Despacho Contable Romero",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_EXCEL = os.path.join(BASE_DIR, "clientes.xlsx")

SCRIPTS = {
    "declaraciones": os.path.join(BASE_DIR, "scripts", "Envio_declaraciones.py"),
    "constancias": os.path.join(BASE_DIR, "scripts", "Envio_constancias.py"),
    "opinion": os.path.join(BASE_DIR, "scripts", "Envio_opinion.py"),
    "xml": os.path.join(BASE_DIR, "scripts", "organizador_xml.py"),
    "notificaciones": os.path.join(BASE_DIR, "scripts", "notificador_wa.py")
}

def ejecutar_script(script):

    try:

        subprocess.Popen([sys.executable, script])

        st.success("Proceso iniciado correctamente")

    except Exception as e:

        st.error(e)


@st.cache_data
def cargar_datos():

    df = pd.read_excel(ARCHIVO_EXCEL, sheet_name="Dashboard")

    df.columns = df.columns.str.strip().str.lower()

    df = df.replace("-", 0)

    columnas = ["ingreso","gasto","isr_estimado","iva_estimado"]

    for col in columnas:

        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["utilidad"] = df["ingreso"] - df["gasto"]

    return df


df = cargar_datos()

# ---------------- SIDEBAR ----------------

st.sidebar.title("Sistema Despacho Romero")

menu = st.sidebar.radio(

    "Menú",

    [
        "Inicio",
        "Dashboard Financiero",
        "Automatizaciones"
    ]

)

# ---------------- INICIO ----------------

if menu == "Inicio":

    st.title("Sistema Despacho Contable Romero")

    st.subheader("Clientes")

    st.dataframe(df.head(20), use_container_width=True)

# ---------------- DASHBOARD ----------------

if menu == "Dashboard Financiero":

    st.title("Dashboard Financiero")

    col1,col2,col3,col4,col5 = st.columns(5)

    with col1:

        st.metric("Ingresos", f"${df['ingreso'].sum():,.0f}")

    with col2:

        st.metric("Gastos", f"${df['gasto'].sum():,.0f}")

    with col3:

        st.metric("Utilidad", f"${df['utilidad'].sum():,.0f}")

    with col4:

        st.metric("ISR Estimado", f"${df['isr_estimado'].sum():,.0f}")

    with col5:

        st.metric("IVA Estimado", f"${df['iva_estimado'].sum():,.0f}")

    st.divider()

    st.subheader("Ingresos vs Gastos")

    df_clientes = df.groupby("nombre")[["ingreso","gasto"]].sum().reset_index()

    fig = px.bar(

        df_clientes,

        x="nombre",

        y=["ingreso","gasto"],

        barmode="group"

    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("ISR vs IVA")

    df_imp = df.groupby("nombre")[["isr_estimado","iva_estimado"]].sum().reset_index()

    fig2 = px.bar(

        df_imp,

        x="nombre",

        y=["isr_estimado","iva_estimado"],

        barmode="group"

    )

    st.plotly_chart(fig2, width="stretch")

# ---------------- AUTOMATIZACIONES ----------------

if menu == "Automatizaciones":

    st.title("Automatizaciones")

    col1,col2,col3 = st.columns(3)

    with col1:

        st.subheader("Declaraciones")

        if st.button("Enviar Declaraciones"):

            ejecutar_script(SCRIPTS["declaraciones"])

    with col2:

        st.subheader("Constancias SAT")

        if st.button("Enviar Constancias"):

            ejecutar_script(SCRIPTS["constancias"])

    with col3:

        st.subheader("Opinión Cumplimiento")

        if st.button("Enviar Opiniones"):

            ejecutar_script(SCRIPTS["opinion"])

    st.divider()

    col4,col5 = st.columns(2)

    with col4:

        st.subheader("Clasificar XML")

        if st.button("Organizar XML"):

            ejecutar_script(SCRIPTS["xml"])

    with col5:

        st.subheader("Notificaciones WhatsApp")

        if st.button("Enviar Notificaciones"):

            ejecutar_script(SCRIPTS["notificaciones"])
