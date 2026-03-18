import os
import shutil
import pandas as pd
import glob
import time

def organizar_archivos_contpaqi(archivo_clientes='clientes.xlsx'):
    print("--- 📂 Iniciando Clasificación de Archivos ---")

    # 🚨 1. CONFIGURA TUS RUTAS EXACTAS AQUI (Usa r'...') 🚨
    # Ruta donde están las carpetas con los RFCs de Contpaqi (ej. C:\DescargasXMLenlinea)
    RUTA_ORIGEN_BASE = r'C:\DescargasXMLenlinea' 
    # Ruta donde están las carpetas de tus clientes en Dropbox (ej. C:\Users\LAPTOP\Dropbox\Clientes)
    RUTA_DESTINO_BASE = r'C:\Users\LAPTOP\Dropbox\Clientes' 
    # --------------------------------------------------------

    # 2. Leer Excel
    try:
        # Usaremos .upper() para forzar que el RFC del Excel coincida con la carpeta de Windows (MAYÚSCULAS)
        df = pd.read_excel(archivo_clientes, dtype=str)
    except Exception as e:
        print(f"❌ Error al leer Excel: {e}. Asegúrate de que existe el archivo 'clientes.xlsx' y está cerrado.")
        return

    archivos_copiados = 0

    # 3. Iterar por cada cliente
    for index, cliente in df.iterrows():
        try:
            nombre_carpeta_dropbox = str(cliente['Carpeta']).strip()
            # MODIFICACIÓN CLAVE: Aseguramos que el RFC esté en mayúsculas
            rfc_carpeta_origen = str(cliente['RFC']).strip().upper() 
        except KeyError as e:
            print(f"❌ ERROR: Falta la columna {e} en tu archivo clientes.xlsx. Deteniendo script.")
            return

        print(f"\n--> Buscando RFC: {rfc_carpeta_origen} | Destino: {nombre_carpeta_dropbox}")

        path_cliente_origen = os.path.join(RUTA_ORIGEN_BASE, rfc_carpeta_origen)
        path_cliente_destino = os.path.join(RUTA_DESTINO_BASE, nombre_carpeta_dropbox, "Ejercicio 2026", "01 Reporte ingresos")

        # 4. Verificar origen y destino
        if not os.path.exists(path_cliente_origen):
            print(f"    [!] No existe carpeta de RFC: {rfc_carpeta_origen}. Saltando.")
            continue

        if not os.path.exists(path_cliente_destino):
            print(f"    [!] Creando carpeta en Dropbox: {nombre_carpeta_dropbox}")
            os.makedirs(path_cliente_destino)

        # 5. Búsqueda Recursiva (Busca en la carpeta del RFC y todas sus subcarpetas)
        # Esto busca cualquier archivo que termine en .xls o .xlsx dentro de toda la jerarquía
        patron_busqueda = os.path.join(path_cliente_origen, "**", "*.xls*")
        archivos_excel = glob.glob(patron_busqueda, recursive=True)
        
        if not archivos_excel:
            print(f"    [!] No se encontraron archivos Excel en: {path_cliente_origen}")
            continue

        for archivo_origen in archivos_excel:
            nombre_archivo = os.path.basename(archivo_origen)
            archivo_destino = os.path.join(path_cliente_destino, nombre_archivo)

            try:
                shutil.move(archivo_origen, archivo_destino)
                print(f"    ✅ Copiado (Ruta completa): {nombre_archivo}")
                archivos_copiados += 1
            except Exception as e:
                print(f"    ❌ Error al copiar {nombre_archivo}: {e}")

    print(f"\n--- 🏁 Proceso Finalizado. Se copiaron {archivos_copiados} archivos. ---")

if __name__ == "__main__":
    organizar_archivos_contpaqi()