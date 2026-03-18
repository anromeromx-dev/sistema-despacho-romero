import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Cotizador de Honorarios", layout="centered")

st.title("💰 Cotizador Interno de Honorarios")

st.write("Completa la información del cliente para obtener una recomendación de honorarios.")

# -------------------------
# FORMULARIO
# -------------------------

tipo = st.selectbox(
    "Tipo de contribuyente",
    ["Persona Física", "Persona Moral", "RESICO"]
)

actividad = st.selectbox(
    "Actividad",
    ["Servicios", "Comercio", "E-commerce", "Importaciones", "Consultorio médico", "Arrendamiento"]
)

facturas = st.selectbox(
    "Facturas emitidas al mes",
    ["0-20", "20-50", "50-100", "100+"]
)

gastos = st.selectbox(
    "Cantidad de gastos al mes",
    ["0-20", "20-50", "50-100", "100+"]
)

empleados = st.selectbox(
    "Número de empleados",
    ["0", "1-3", "4-10", "10+"]
)

situacion = st.selectbox(
    "Situación fiscal",
    ["Al corriente", "1-6 meses sin declarar", "6-12 meses", "Más de 12 meses"]
)

auxiliar = st.text_input("Nombre del auxiliar que cotiza")

cliente = st.text_input("Nombre del cliente (opcional)")

# -------------------------
# BOTON CALCULAR
# -------------------------

if st.button("Calcular honorarios"):

    precio = 0

    # Tipo de contribuyente
    if tipo == "Persona Física":
        precio += 1500
    elif tipo == "RESICO":
        precio += 1200
    elif tipo == "Persona Moral":
        precio += 3000

    # Facturación
    if facturas == "20-50":
        precio += 500
    elif facturas == "50-100":
        precio += 1000
    elif facturas == "100+":
        precio += 2000

    # Gastos
    if gastos == "20-50":
        precio += 300
    elif gastos == "50-100":
        precio += 700
    elif gastos == "100+":
        precio += 1200

    # Nómina
    if empleados == "1-3":
        precio += 400
    elif empleados == "4-10":
        precio += 900
    elif empleados == "10+":
        precio += 1500

    # Actividad compleja
    if actividad == "Importaciones":
        precio += 2000
    elif actividad == "E-commerce":
        precio += 1000

    # Situación fiscal atrasada
    regularizacion = 0

    if situacion == "1-6 meses sin declarar":
        regularizacion = 3000
    elif situacion == "6-12 meses":
        regularizacion = 6000
    elif situacion == "Más de 12 meses":
        regularizacion = 10000

    # Reglas mínimas
    if tipo == "Persona Moral" and precio < 3000:
        precio = 3000

    if actividad == "Importaciones" and precio < 5000:
        precio = 5000

    # Rangos sugeridos
    minimo = int(precio * 0.9)
    ideal = precio
    maximo = int(precio * 1.2)

    st.divider()

    st.subheader("💰 Honorarios sugeridos")

    st.success(f"Precio ideal mensual: ${ideal:,.0f} MXN")

    st.write(f"Precio mínimo sugerido: ${minimo:,.0f}")
    st.write(f"Precio máximo sugerido: ${maximo:,.0f}")

    if regularizacion > 0:
        st.warning(f"💼 Posible regularización inicial: ${regularizacion:,.0f}")

    # -------------------------
    # GUARDAR COTIZACION
    # -------------------------

    datos = {
        "fecha": datetime.now(),
        "auxiliar": auxiliar,
        "cliente": cliente,
        "tipo": tipo,
        "actividad": actividad,
        "facturas": facturas,
        "gastos": gastos,
        "empleados": empleados,
        "situacion": situacion,
        "precio_ideal": ideal,
        "regularizacion": regularizacion
    }

    df = pd.DataFrame([datos])

    archivo = "cotizaciones.csv"

    if os.path.exists(archivo):
        df_existente = pd.read_csv(archivo)
        df_total = pd.concat([df_existente, df], ignore_index=True)
        df_total.to_csv(archivo, index=False)
    else:
        df.to_csv(archivo, index=False)

    st.info("Cotización guardada en historial.")
