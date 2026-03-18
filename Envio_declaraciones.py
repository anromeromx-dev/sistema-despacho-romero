import pandas as pd
import webbrowser
import pyautogui
import pyperclip
import time
import os
from datetime import datetime

# --- CONFIGURACIÓN DE RUTAS ---
DIRECTORIO_RAIZ = os.path.dirname(os.path.abspath(__file__))
RUTA_EXCEL = os.path.join(DIRECTORIO_RAIZ, 'clientes.xlsx')
ARCHIVO_HISTORIAL = os.path.join(DIRECTORIO_RAIZ, "historial_envios.csv")

# Ruta PDFs
RUTA_IMPUESTOS = os.path.join(
    os.path.dirname(DIRECTORIO_RAIZ),
    "02 Reportes envio a clientes",
    "01 Declaraciones del mes"
)

# ---------------- REGISTRAR HISTORIAL ----------------

def registrar_envio(cliente, telefono, tipo):

    nuevo = pd.DataFrame([{
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "cliente": cliente,
        "telefono": telefono,
        "tipo": tipo
    }])

    if os.path.exists(ARCHIVO_HISTORIAL):

        historial = pd.read_csv(ARCHIVO_HISTORIAL)

        historial = pd.concat([historial, nuevo], ignore_index=True)

    else:

        historial = nuevo

    historial.to_csv(ARCHIVO_HISTORIAL, index=False)

# ---------------- BUSCAR ICONOS ----------------

def buscar_y_clic(nombre_archivo, descripcion, espera=2):

    ruta_imagen = os.path.join(DIRECTORIO_RAIZ, nombre_archivo)

    try:

        posicion = pyautogui.locateCenterOnScreen(ruta_imagen, confidence=0.8)

        if posicion:
            pyautogui.click(posicion)
            time.sleep(espera)
            return True

        print(f"No se encontró {descripcion}")
        return False

    except Exception as e:
        print(e)
        return False

# ---------------- ENVIO WHATSAPP ----------------

def enviar_por_whatsapp(telefono, mensaje, ruta_archivo, nombre_cliente):

    webbrowser.open(f"https://web.whatsapp.com/send?phone={telefono}")

    time.sleep(15)

    try:

        if buscar_y_clic('btn_plus.png', 'Botón Más'):

            if buscar_y_clic('btn_doc.png', 'Documento', espera=4):

                pyperclip.copy(os.path.abspath(ruta_archivo))
                pyautogui.hotkey('ctrl', 'v')
                pyautogui.press('enter')

                time.sleep(8)

                pyperclip.copy(mensaje)
                pyautogui.hotkey('ctrl', 'v')

                pyautogui.press('enter')

                print(f"Acuse enviado a {nombre_cliente}")

                registrar_envio(nombre_cliente, telefono, "declaracion")

        time.sleep(5)
        pyautogui.hotkey('ctrl', 'w')

    except Exception as e:

        print(e)

# ---------------- PROCESO PRINCIPAL ----------------

def ejecutar_proceso():

    print("Iniciando envío de declaraciones")

    df = pd.read_excel(RUTA_EXCEL, dtype={'Telefono': str})
    df.columns = df.columns.str.strip()

    for i, fila in df.iterrows():

        nombre = str(fila.get('Nombre','Cliente'))
        tel = str(fila.get('Telefono',''))
        rfc = str(fila.get('RFC',''))
        mes = str(fila.get('Mes',''))

        total = float(fila.get('Importe total a pagar',0) or 0)

        vencimiento = str(fila.get('Vencimiento',''))[:10]

        archivo = os.path.join(RUTA_IMPUESTOS,f"{rfc}_Declaracion.pdf")

        if os.path.exists(archivo) and tel != '':

            msg = (
                f"Hola {nombre}, te envío tu acuse de impuestos de *{mes}*.\n\n"
                f"Importe total a pagar: ${total:,.2f}\n"
                f"Vencimiento: {vencimiento}\n\n"
                f"Te adjunto el documento para realizar tu pago.\n\n"
                f"*Mensaje automático.*"
            )

            enviar_por_whatsapp(tel,msg,archivo,nombre)

    print("Proceso finalizado")

    input("Presiona Enter para cerrar")


if __name__ == "__main__":
    ejecutar_proceso()
