
import pandas as pd
import webbrowser
import pyautogui
import pyperclip
import time
import os
from datetime import datetime

# ---------------- CONFIGURACIÓN ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RUTA_EXCEL = os.path.join(BASE_DIR, "clientes.xlsx")

RUTA_CONSTANCIAS = r"C:\Users\Antonio  Alejandro\Dropbox\Clientes\02 Reportes envio a clientes\03 Constancia de Situacion Fiscal"

ARCHIVO_HISTORIAL = os.path.join(BASE_DIR, "historial_envios.csv")

# ---------------- HISTORIAL ----------------

def registrar_envio(cliente, telefono):

    nuevo = pd.DataFrame([{
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "cliente": cliente,
        "telefono": telefono,
        "tipo": "constancia"
    }])

    if os.path.exists(ARCHIVO_HISTORIAL):

        historial = pd.read_csv(ARCHIVO_HISTORIAL)
        historial = pd.concat([historial, nuevo], ignore_index=True)

    else:

        historial = nuevo

    historial.to_csv(ARCHIVO_HISTORIAL, index=False)

# ---------------- BUSCAR ICONOS ----------------

def buscar_y_clic(nombre_archivo, descripcion, espera=2):

    ruta_imagen = os.path.join(BASE_DIR, nombre_archivo)

    try:

        pos = pyautogui.locateCenterOnScreen(ruta_imagen, confidence=0.8)

        if pos:

            pyautogui.click(pos)
            time.sleep(espera)
            return True

        print(f"No se encontró {descripcion}")
        return False

    except Exception as e:

        print(f"Error buscando {descripcion}: {e}")
        return False

# ---------------- ENVIO WHATSAPP ----------------

def enviar_whatsapp(telefono, mensaje, archivo, cliente):

    print(f"Enviando constancia a {cliente} ({telefono})")

    webbrowser.open(f"https://web.whatsapp.com/send?phone={telefono}")

    time.sleep(20)

    if buscar_y_clic("btn_plus.png", "botón más"):

        if buscar_y_clic("btn_doc.png", "documento", 4):

            pyperclip.copy(os.path.abspath(archivo))
            pyautogui.hotkey("ctrl", "v")
            pyautogui.press("enter")

            time.sleep(6)

            pyperclip.copy(mensaje)
            pyautogui.hotkey("ctrl", "v")

            pyautogui.press("enter")

            print(f"✔ Constancia enviada a {cliente}")

            registrar_envio(cliente, telefono)

    time.sleep(3)
    pyautogui.hotkey("ctrl", "w")

# ---------------- PROCESO PRINCIPAL ----------------

def ejecutar():

    print("\nIniciando envío de constancias\n")

    if not os.path.exists(RUTA_CONSTANCIAS):

        print("❌ No existe la carpeta de constancias")
        print(RUTA_CONSTANCIAS)
        return

    df = pd.read_excel(RUTA_EXCEL, dtype=str)

    df.columns = df.columns.str.strip().str.lower()

    for _, fila in df.iterrows():

        cliente = str(fila.get("nombre", "")).strip()
        telefono = str(fila.get("telefono", "")).strip()
        rfc = str(fila.get("rfc", "")).strip()

        if rfc == "":
            continue

        archivo = os.path.join(RUTA_CONSTANCIAS, f"{rfc}_Constancia.pdf")

        print(f"Buscando archivo: {archivo}")

        if os.path.exists(archivo) and telefono != "":

            mensaje = f"Hola {cliente}, te envío tu constancia de situación fiscal."

            enviar_whatsapp(telefono, mensaje, archivo, cliente)

        else:

            print(f"⚠ No se encontró constancia para {cliente}")

# ---------------- EJECUCIÓN ----------------

if __name__ == "__main__":

    ejecutar()
