import pandas as pd
import pywhatkit as kit
import time
import re          # Para limpiar el número de teléfono
import pyautogui   # Para forzar el envío
import sys
import os          # PARA RUTA DINÁMICA

# --- CONFIGURACIÓN DE LIBRERÍAS Y ENTORNO ---
pyautogui.FAILSAFE = False # Evita que el programa se detenga si el mouse toca una esquina

def enviar_notificaciones_whatsapp(nombre_archivo_excel='clientes.xlsx'):
    print("Iniciando proceso de notificaciones...")
    
    # --- 1. CONFIGURACIÓN DE RUTA DINÁMICA ---
    # Esto detecta automáticamente si estás en 'LAPTOP' o en 'Antonio Alejandro'
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_excel = os.path.join(directorio_actual, nombre_archivo_excel)
    
    # --- 2. CONFIGURACIÓN DE TIEMPOS Y COORDENADAS ---
    # 🚨 AJUSTA ESTAS COORDENADAS SI EL SERVIDOR TIENE OTRA RESOLUCIÓN 🚨
    CAMPO_TEXTO_X = 900 
    CAMPO_TEXTO_Y = 970
    
    # --- 3. LECTURA DE DATOS ---
    try:
        print(f"Buscando archivo en: {ruta_excel}")
        # Lee el archivo de Excel usando la ruta dinámica
        df = pd.read_excel(ruta_excel, dtype={'Telefono': str}) 
        print(f"Se encontraron {len(df)} clientes en el archivo.")
    except FileNotFoundError:
        print(f"ERROR: No se encontró el archivo en {ruta_excel}")
        return
    except Exception as e:
        print(f"ERROR al leer el archivo de Excel: {e}")
        return

    # --- 4. PROCESAMIENTO Y ENVÍO DE MENSAJES ---
    for index, cliente in df.iterrows():
        try:
            # Lógica de limpieza del número
            numero_leido = str(cliente['Telefono'])
            numero_limpio = re.sub(r'\D', '', numero_leido)
            
            if len(numero_limpio) == 10 and not numero_limpio.startswith('52'):
                 numero = "+52" + numero_limpio
            else:
                 numero = "+" + numero_limpio
            
            nombre = cliente['Nombre']
            ingresos = f"{cliente['Ingreso']:,.2f} MXN" 
            gastos = f"{cliente['Gasto']:,.2f} MXN"   
            
            mensaje = f"""
Hola {nombre}:

Adjunto te comparto el corte al día de hoy:

✅ Ingresos Totales: {ingresos}
💸 Gastos Totales: {gastos}

Por favor, cualquier duda estoy a tus ordenes.
Le recuerdo la importancia de compartirme sus ventas para generar la factura de público general.

*Este es un mensaje automático, no es necesario que lo responda.*

Saludos.
[ARD]
"""
            print(f"\nGenerando mensaje para: {nombre} ({numero})")

            # Abre WhatsApp Web (Asegúrate de tener la sesión iniciada en Firefox)
            kit.sendwhatmsg_instantly(numero, mensaje, 15, False, 10) 
            
            # --- INTERVENCIÓN DE PYAUTOGUI PARA EL ENVÍO FORZADO ---
            time.sleep(5) # Espera a que cargue el mensaje
            pyautogui.click(CAMPO_TEXTO_X, CAMPO_TEXTO_Y) # Clic en el campo de texto
            pyautogui.press('enter') # Presiona Enter para enviar
            
            print(f"Mensaje enviado a {nombre}")
            time.sleep(3) # Pausa entre clientes

        except Exception as e:
            print(f"No se pudo enviar mensaje a {cliente['Nombre']}: {e}")

# --- 5. EJECUCIÓN DEL SCRIPT ---
if __name__ == "__main__":
    enviar_notificaciones_whatsapp()
