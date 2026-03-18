import ctypes
import time
import pyautogui
import pandas as pd
import pygetwindow as gw

# ---------------- CONFIGURACIÓN ----------------

RUTA_CONTPAQI = r"C:\Program Files (x86)\compac\XML en línea+\XMLenLinea.exe"

ARCHIVO_CLIENTES = "clientes.xlsx"

IMAGEN_NUBE = "icono_nube.png"

IMAGEN_BUSQUEDA = "barra_busqueda.png"

TIEMPO_CARGA = 60
TIEMPO_ENTRE_CLIENTES = 60

# ---------------- ABRIR CONTPAQi ----------------

def abrir_contpaqi():

    print("Abriendo CONTPAQi...")

    ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        RUTA_CONTPAQI,
        None,
        None,
        1
    )

    print("Esperando que cargue el sistema (60s)...")

    time.sleep(TIEMPO_CARGA)

# ---------------- ACTIVAR VENTANA ----------------

def activar_ventana():

    ventanas = gw.getWindowsWithTitle("CONTPAQi")

    if ventanas:

        ventana = ventanas[0]

        ventana.activate()

        print("Ventana activada")

# ---------------- LEER CLIENTES ----------------

def leer_clientes():

    df = pd.read_excel(ARCHIVO_CLIENTES)

    return df["RFC"].tolist()

# ---------------- BUSCAR CLIENTE ----------------

def buscar_cliente(rfc):

    print("Esperando antes de buscar cliente...")

    time.sleep(TIEMPO_ENTRE_CLIENTES)

    print("Buscando RFC:", rfc)

    barra = pyautogui.locateOnScreen(
        IMAGEN_BUSQUEDA,
        confidence=0.8
    )

    if barra:

        x, y = pyautogui.center(barra)

        pyautogui.click(x, y)

        time.sleep(1)

        pyautogui.hotkey("ctrl", "a")

        pyautogui.press("backspace")

        pyautogui.write(rfc)

        time.sleep(3)

    else:

        print("No se encontró la barra de búsqueda")

# ---------------- CLIC NUBE ----------------

def clic_descarga():

    print("Buscando icono de descarga...")

    nube = pyautogui.locateOnScreen(
        IMAGEN_NUBE,
        confidence=0.8
    )

    if nube:

        x, y = pyautogui.center(nube)

        pyautogui.click(x, y)

        print("Descargando comprobantes")

        time.sleep(5)

    else:

        print("No se encontró icono nube")

# ---------------- PROCESAR CLIENTES ----------------

def procesar_clientes():

    clientes = leer_clientes()

    for rfc in clientes:

        buscar_cliente(rfc)

        clic_descarga()

# ---------------- MAIN ----------------

def main():

    abrir_contpaqi()

    activar_ventana()

    procesar_clientes()

    print("Proceso terminado")

if __name__ == "__main__":

    try:

        main()

    except Exception as e:

        print("Error:", e)

    input("Presiona ENTER para cerrar...")