import pandas as pd
import webbrowser
import pyautogui
import pyperclip
import time
import os
import pdfplumber
import re
from datetime import datetime

# ---------------- CONFIGURACIÓN ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RUTA_EXCEL = os.path.join(BASE_DIR, "clientes.xlsx")

RUTA_OPINIONES = r"C:\Users\Antonio  Alejandro\Dropbox\Clientes\02 Reportes envio a clientes\02 Opinion de cumplimiento"

ARCHIVO_HISTORIAL = os.path.join(BASE_DIR, "historial_envios.csv")

# ---------------- LEER PDF ----------------

def leer_opinion_pdf(ruta_pdf):

    texto = ""

    with pdfplumber.open(ruta_pdf) as pdf:
        for page in pdf.pages:
            texto += page.extract_text() + "\n"

    texto_mayus = texto.upper()

    # detectar estado
    estado = "POSITIVO"

    if "NEGATIVO" in texto_mayus:
        estado = "NEGATIVO"

    # detectar fecha
    fecha = "fecha no detectada"

    match = re.search(r"\d{2}\sDE\s[A-Z]+\sDE\s\d{4}", texto_mayus)

    if match:
        fecha = match.group().lower()

    return estado, fecha


# ---------------- HISTORIAL ----------------

def registrar_envio(cliente, telefono):

    nuevo = pd.DataFrame([{
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "cliente": cliente,
        "telefono": telefono,
        "tipo": "opinion"
    }])

    if os.path.exists(ARCHIVO_HISTORIAL):

        historial = pd.read_csv(ARCHIVO_HISTORIAL)

        historial = pd.concat([historial, nuevo], ignore_index=True)

    else:

        historial = nuevo

    historial.to_csv(ARCHIVO_HISTORIAL, index=False)


# ---------------- FUNCION BOTONES ----------------

def buscar_y_clic(nombre_imagen, descripcion, espera=2):

    ruta = os.path.join(BASE_DIR, nombre_imagen)

    pos = pyautogui.locateCenterOnScreen(ruta, confidence=0.8)

    if pos:
        pyautogui.click(pos)
        time.sleep(espera)
        return True

    print(f"No se encontró {descripcion}")
    return False


# ---------------- ENVIO WHATSAPP ----------------

def enviar_whatsapp(telefono, mensaje, archivo, cliente):

    print(f"Enviando opinión a {cliente}")

    webbrowser.open(f"https://web.whatsapp.com/send?phone={telefono}")

    time.sleep(20)

    if buscar_y_clic("btn_plus.png","boton mas"):

        if buscar_y_clic("btn_doc.png","documento",4):

            pyperclip.copy(os.path.abspath(archivo))
            pyautogui.hotkey("ctrl","v")
            pyautogui.press("enter")

            time.sleep(6)

            pyperclip.copy(mensaje)
            pyautogui.hotkey("ctrl","v")

            pyautogui.press("enter")

            print(f"✔ Opinión enviada a {cliente}")

            registrar_envio(cliente, telefono)

    time.sleep(3)
    pyautogui.hotkey("ctrl","w")


# ---------------- PROCESO PRINCIPAL ----------------

def ejecutar():

    print("\nIniciando envío de opiniones\n")

    df = pd.read_excel(RUTA_EXCEL, dtype=str)

    df.columns = df.columns.str.strip().str.lower()

    for _, fila in df.iterrows():

        cliente = str(fila.get("nombre","")).strip()
        telefono = str(fila.get("telefono","")).strip()
        rfc = str(fila.get("rfc","")).strip()

        archivo = os.path.join(RUTA_OPINIONES, f"{rfc}_Opinion.pdf")

        print("Leyendo:", archivo)

        if os.path.exists(archivo):

            estado, fecha = leer_opinion_pdf(archivo)

            if estado == "POSITIVO":

                mensaje = (
                    f"Hola {cliente}, generé tu Opinión de Cumplimiento con fecha del {fecha}.\n\n"
                    "✅ El resultado es POSITIVO, lo que confirma que estás al corriente con el SAT.\n\n"
                    "Te adjunto el documento.\n\n"
                    "Este es un mensaje enviado de forma automática."
                )

            else:

                mensaje = (
                    f"Hola {cliente}, generé tu Opinión de Cumplimiento con fecha del {fecha} y el sistema del SAT la marca actualmente como NEGATIVA. ⚠️\n\n"
                    "🔍 ¿Qué significa esto?\n"
                    "El SAT detectó algunas inconsistencias o declaraciones pendientes (principalmente de ISR / IVA).\n\n"
                    "🤝 No te preocupes:\n"
                    "Ya estoy revisando el detalle de los periodos señalados para realizar las aclaraciones o declaraciones necesarias y volver a poner tu opinión en sentido POSITIVO a la brevedad.\n\n"
                    "Te adjunto el reporte para que lo tengas como referencia.\n\n"
                    "Este es un mensaje enviado de forma automática."
                )

            enviar_whatsapp(telefono, mensaje, archivo, cliente)

        else:

            print(f"No se encontró opinión para {cliente}")


# ---------------- EJECUTAR ----------------

if __name__ == "__main__":

    ejecutar()

    input("\nPresiona Enter para cerrar...")
