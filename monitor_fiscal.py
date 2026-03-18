import pandas as pd
import traceback

try:

    print("=================================")
    print(" INICIANDO MOTOR FISCAL ")
    print("=================================")

    archivo = r"C:\Users\Antonio  Alejandro\Dropbox\Clientes\01 Envio automatico whatsapp\clientes.xlsx"

    # -------- LEER HOJAS --------

    dashboard = pd.read_excel(archivo, sheet_name="Dashboard", engine="openpyxl")
    tabla_resico = pd.read_excel(archivo, sheet_name="Tabla_Resico", engine="openpyxl")
    tabla_empresarial = pd.read_excel(archivo, sheet_name="Tabla_Empresarial", engine="openpyxl")

    # -------- LIMPIAR COLUMNAS --------

    dashboard.columns = dashboard.columns.str.strip().str.lower().str.replace(" ", "_")
    tabla_resico.columns = tabla_resico.columns.str.strip().str.lower().str.replace(" ", "_")
    tabla_empresarial.columns = tabla_empresarial.columns.str.strip().str.lower().str.replace(" ", "_")

    # -------- FUNCIONES --------

    def convertir_porcentaje(valor):

        if isinstance(valor, str):

            valor = valor.replace("%", "")

            return float(valor) / 100

        return float(valor)


    def calcular_isr_resico(ingreso):

        fila = tabla_resico[
            (tabla_resico["limite_inferior"] <= ingreso) &
            (tabla_resico["limite_superior"] >= ingreso)
        ]

        if fila.empty:
            return 0

        tasa = fila.iloc[0]["tasa"]

        tasa = convertir_porcentaje(tasa)

        return ingreso * tasa


    def calcular_isr_empresarial(utilidad):

        fila = tabla_empresarial[
            (tabla_empresarial["limite_inferior"] <= utilidad) &
            (tabla_empresarial["limite_superior"] >= utilidad)
        ]

        if fila.empty:
            return 0

        limite = fila.iloc[0]["limite_inferior"]
        cuota = fila.iloc[0]["cuota_fija"]
        tasa = fila.iloc[0]["porciento"]

        tasa = convertir_porcentaje(tasa)

        return cuota + (utilidad - limite) * tasa


    # -------- CALCULAR --------

    for i, row in dashboard.iterrows():

        ingreso = row["ingreso"]
        gasto = row["gasto"]
        regimen = str(row["regimen"]).lower()
        tasa_iva = convertir_porcentaje(row["tasa_iva"])

        utilidad = ingreso - gasto

        if "resico" in regimen:

            isr = calcular_isr_resico(ingreso)

        elif "empresarial" in regimen:

            isr = calcular_isr_empresarial(utilidad)

        else:

            isr = 0

        dashboard.loc[i, "isr_estimado"] = round(isr, 2)

        iva = (ingreso * tasa_iva) - (gasto * tasa_iva)

        dashboard.loc[i, "iva_estimado"] = round(iva, 2)

    print("Cálculo terminado")

    # -------- GUARDAR EN DASHBOARD --------

    with pd.ExcelWriter(archivo, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:

        dashboard.to_excel(writer, sheet_name="Dashboard", index=False)

    print("Dashboard actualizado en clientes.xlsx")

    print("=================================")
    print(" PROCESO TERMINADO ")
    print("=================================")

except Exception:

    print("=================================")
    print(" ERROR DETECTADO ")
    print("=================================")

    traceback.print_exc()

finally:

    input("\nPresiona ENTER para cerrar...")
