import streamlit as st
import subprocess
import os
import pandas as pd
from datetime import datetime
import webbrowser

# ---------------- CONFIGURACIÓN ----------------

st.set_page_config(
    page_title="Romero | Tax Management",
    page_icon="💎",
    layout="wide"
)

# ---------------- DISEÑO UI ----------------

st.markdown("""
<style>

.stApp {background-color: #f0f2f6;}

.metric-card{
background-color:white;
padding:20px;
border-radius:15px;
box-shadow:0 4px 15px rgba(0,0,0,0.05);
border-left:5px solid #007bff;
margin-bottom:10px;
}

h1,h2,h3{
color:#1e293b;
font-family:'Segoe UI',sans-serif;
}

</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("<h1 style='text-align:center;'>💼</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Despacho Romero</h3>", unsafe_allow_html=True)

    st.divider()

    menu = st.radio(
        "MENÚ PRINCIPAL",
        [
            "📈 Seguimiento",
            "⚡ Automatización",
            "📊 Dashboard Financiero",
            "📱 Notificaciones WhatsApp",
            "💰 Cotizador"
        ],
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Sesión: Administrador")

# ---------------- SEGUIMIENTO ----------------

if menu == "📈 Seguimiento":

    st.title("Seguimiento de envíos")

    archivo = os.path.join(BASE_DIR, "historial_envios.csv")

    if os.path.exists(archivo):

        df = pd.read_csv(archivo).dropna(how="all")

        # llenar estado vacío
        df["estado"] = df["estado"].fillna("enviado")

        # convertir fecha correctamente
        df["fecha"] = pd.to_datetime(df["fecha"], dayfirst=True, errors="coerce")

        # crear columna mes para filtro
        df["mes"] = df["fecha"].dt.to_period("M")

        # mostrar fecha bonita
        df["fecha"] = df["fecha"].dt.strftime("%d/%m/%Y")

        # filtro por mes
        mes = st.selectbox(
            "Filtrar por mes",
            sorted(df["mes"].astype(str).unique(), reverse=True)
        )

        df = df[df["mes"].astype(str) == mes]

        # separar tipos
        declaraciones = df[df["tipo"] == "declaracion"]
        constancias = df[df["tipo"] == "constancia"]
        opiniones = df[df["tipo"] == "opinion"]

        # quitar teléfono
        declaraciones = declaraciones.drop(columns=["telefono"], errors="ignore")
        constancias = constancias.drop(columns=["telefono"], errors="ignore")
        opiniones = opiniones.drop(columns=["telefono"], errors="ignore")

        # tablas
        st.subheader(f"Declaraciones enviadas ({len(declaraciones)})")
        st.dataframe(declaraciones, use_container_width=True)

        st.subheader(f"Constancias enviadas ({len(constancias)})")
        st.dataframe(constancias, use_container_width=True)

        st.subheader(f"Opiniones de cumplimiento ({len(opiniones)})")
        st.dataframe(opiniones, use_container_width=True)

    else:

        st.warning("Aún no hay registros de envíos.")

# ---------------- AUTOMATIZACIÓN ----------------

elif menu == "⚡ Automatización":

    st.title("Centro de Comandos")

    col1,col2,col3 = st.columns(3)

    with col1:

        st.subheader("SAT")

        if st.button("Enviar Declaraciones", use_container_width=True):

            subprocess.Popen(
                f'cmd /k python "{os.path.join(BASE_DIR,"Envio_declaraciones.py")}"',
                shell=True
            )

            st.success("Proceso iniciado")

    with col2:

        st.subheader("Constancias")

        if st.button("Enviar Constancias", use_container_width=True):

            subprocess.Popen(
                f'cmd /k python "{os.path.join(BASE_DIR,"Envio_constancias.py")}"',
                shell=True
            )

            st.success("Proceso iniciado")

    with col3:

        st.subheader("Opinión Cumplimiento")

        if st.button("Enviar Opiniones", use_container_width=True):

            subprocess.Popen(
                f'cmd /k python "{os.path.join(BASE_DIR,"Envio_opinion.py")}"',
                shell=True
            )

            st.success("Proceso iniciado")

    st.divider()

# ---------------- COTIZADOR ----------------

elif menu == "💰 Cotizador":

    import webbrowser
    import urllib.parse

    st.title("Cotizador Profesional")

    col1, col2 = st.columns(2)

    with col1:

        cliente = st.text_input("Nombre del cliente")
        telefono = st.text_input("Teléfono WhatsApp")

        ubicacion = st.selectbox(
            "Ubicación del cliente",
            ["Monterrey","Tamaulipas"]
        )

        tipo_servicio = st.radio(
            "Tipo de servicio",
            [
                "Servicio mensual",
                "Regularización"
            ]
        )

        # -------- SERVICIO MENSUAL --------

        if tipo_servicio == "Servicio mensual":

            facturas = st.slider(
                "Facturas mensuales",
                0,200,20
            )

            empleados = st.slider(
                "Número de empleados",
                0,20,0
            )

        # -------- REGULARIZACIÓN --------

        else:

            años = st.slider(
                "Años a regularizar",
                1,5,1
            )

            tipo_regularizacion = st.radio(
                "Tipo de regularización",
                [
                    "Declaraciones en ceros",
                    "Cálculo de impuestos"
                ]
            )

    # -------- CÁLCULO DE PRECIO --------

    with col2:

        st.subheader("Propuesta económica")

        if tipo_servicio == "Servicio mensual":

            if ubicacion == "Monterrey":

                if facturas <= 20:
                    precio = 1200
                elif facturas <= 50:
                    precio = 1800
                elif facturas <= 100:
                    precio = 2500
                else:
                    precio = 3500

            else:

                if facturas <= 20:
                    precio = 800
                elif facturas <= 50:
                    precio = 1200
                elif facturas <= 100:
                    precio = 1800
                else:
                    precio = 2500

            precio += empleados * 150

        else:

            if tipo_regularizacion == "Declaraciones en ceros":
                precio = años * 1000
            else:
                precio = años * 1800

        # -------- TARJETA VISUAL --------

        st.markdown(f"""
        <div style="
        background:#1e293b;
        color:white;
        padding:40px;
        border-radius:20px;
        text-align:center;
        ">
        <h2>Honorario estimado</h2>
        <h1 style="color:#4ade80;font-size:4rem;">
        ${precio:,.0f}
        </h1>
        </div>
        """, unsafe_allow_html=True)

        # -------- MENSAJE WHATSAPP --------

        if st.button("Enviar por WhatsApp"):

            telefono_limpio = telefono.replace(" ","").replace("-","")

            # MENSAJE DEPENDIENDO DEL SERVICIO
            if tipo_servicio == "Servicio mensual":

                mensaje = f"""Hola {cliente},

Te comparto la propuesta de servicios contables mensuales por ${precio:,.0f}.

Quedo atento a cualquier duda.

Saludos."""

            else:

                mensaje = f"""Hola {cliente},

Te comparto la propuesta de regularización fiscal por ${precio:,.0f}.

Quedo atento a cualquier duda.

Saludos."""

            mensaje_codificado = urllib.parse.quote(mensaje)

            url = f"https://web.whatsapp.com/send?phone=52{telefono_limpio}&text={mensaje_codificado}"

            webbrowser.open(url)
            
# ---------------- DASHBOARD FINANCIERO ----------------

elif menu == "📊 Dashboard Financiero":

    st.title("Dashboard Financiero")

    st.markdown("### Indicadores financieros del despacho")

    archivo = os.path.join(BASE_DIR, "clientes.xlsx")

    if os.path.exists(archivo):

        df = pd.read_excel(archivo, sheet_name="Dashboard")

        # -------- ORDEN CORRECTO DE MESES --------

        orden_meses = [
            "Enero","Febrero","Marzo","Abril",
            "Mayo","Junio","Julio","Agosto",
            "Septiembre","Octubre","Noviembre","Diciembre"
        ]

        df["mes"] = pd.Categorical(df["mes"], categories=orden_meses, ordered=True)
        df = df.sort_values("mes")

        import plotly.express as px

        # -------- FILTROS --------

        col_filtro1, col_filtro2 = st.columns(2)

        with col_filtro1:

            meses_disponibles = ["Todos"] + list(df["mes"].dropna().unique())
            filtro_mes = st.selectbox("Filtrar por mes", meses_disponibles)

        with col_filtro2:

            clientes_disponibles = ["Todos"] + sorted(df["nombre"].dropna().unique())
            filtro_cliente = st.selectbox("Filtrar por cliente", clientes_disponibles)

        # -------- APLICAR FILTROS --------

        df_filtrado = df.copy()

        if filtro_mes != "Todos":
            df_filtrado = df_filtrado[df_filtrado["mes"] == filtro_mes]

        if filtro_cliente != "Todos":
            df_filtrado = df_filtrado[df_filtrado["nombre"] == filtro_cliente]

        # -------- RESUMEN POR MES --------

        resumen = df_filtrado.groupby("mes").sum(numeric_only=True).reset_index()

        col1, col2 = st.columns(2)

        with col1:

            fig_ingresos = px.bar(
                resumen,
                x="mes",
                y="ingreso",
                title="Ingresos por mes",
                color="ingreso"
            )

            st.plotly_chart(fig_ingresos, use_container_width=True)

        with col2:

            fig_gastos = px.bar(
                resumen,
                x="mes",
                y="gasto",
                title="Gastos por mes",
                color="gasto"
            )

            st.plotly_chart(fig_gastos, use_container_width=True)

        # -------- IMPUESTOS --------

        col3, col4 = st.columns(2)

        with col3:

            fig_isr = px.line(
                resumen,
                x="mes",
                y="isr_estimado",
                markers=True,
                title="ISR estimado"
            )

            st.plotly_chart(fig_isr, use_container_width=True)

        with col4:

            fig_iva = px.line(
                resumen,
                x="mes",
                y="iva_estimado",
                markers=True,
                title="IVA estimado"
            )

            st.plotly_chart(fig_iva, use_container_width=True)

        # -------- INGRESOS POR CLIENTE --------

        ingreso_cliente = df_filtrado.groupby("nombre")["ingreso"].sum().reset_index()

        fig_clientes = px.bar(
            ingreso_cliente,
            x="nombre",
            y="ingreso",
            title="Ingresos por cliente"
        )

        st.plotly_chart(fig_clientes, use_container_width=True)

    else:

        st.info("No se encontró el archivo clientes.xlsx")

# ---------------- NOTIFICADOR WHATSAPP ----------------

elif menu == "📱 Notificaciones WhatsApp":

    st.title("Notificaciones automáticas por WhatsApp")

    st.markdown("""
Este módulo enviará automáticamente mensajes de corte financiero
a los clientes usando la información del archivo **clientes.xlsx**.
""")

    if st.button("Enviar notificaciones a clientes"):

        ruta_script = os.path.join(BASE_DIR, "notificador_wa.py")

        subprocess.Popen(
            f'cmd /k python "{ruta_script}"',
            shell=True
        )

        st.success("Proceso de envío iniciado. Revisa la consola para ver el avance.")
