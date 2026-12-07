# -*- coding: utf-8 -*-
"""
Script para el análisis de movimientos bancarios y proyección financiera.
Lee un archivo CSV, filtra por titular, calcula indicadores y exporta un informe.
"""

import unicodedata
import matplotlib.pyplot as plt
import pandas as pd


# 1. Definición de funciones auxiliares
def normalizar_texto(texto):
  """Elimina tildes y pasa el texto a minúsculas para facilitar búsquedas."""
  texto_str = str(texto)
  texto_sin_tildes = unicodedata.normalize("NFD", texto_str)
  resultado = ""
  for letra in texto_sin_tildes:
    if unicodedata.category(letra) != "Mn":
      resultado += letra
  return resultado.lower().strip()


# 2. Carga y limpieza de datos
archivo_entrada = "Datos.csv"

# Intentar leer con punto y coma (estándar de Excel en español)
try:
  datos = pd.read_csv(archivo_entrada, sep=";", encoding="utf-8")
except UnicodeDecodeError:
  datos = pd.read_csv(archivo_entrada, sep=";", encoding="latin-1")

# Si todo quedó en una sola columna, el separador era coma
if len(datos.columns) == 1:
  datos = pd.read_csv(archivo_entrada, sep=",", encoding="latin-1")

# Estandarizar nombres de columnas (sin espacios y en minúsculas)
datos.columns = datos.columns.str.strip().str.lower()

# Convertir la columna fecha y ordenar cronológicamente
datos["fecha"] = pd.to_datetime(
    datos["fecha"].astype(str).str.strip(), format="mixed", dayfirst=True
)
datos = datos.sort_values(by=["fecha", "id_transaccion"]).reset_index(drop=True)


# 3. Filtrado por titular
if "titular" not in datos.columns:
  print(f"Aviso: El archivo '{archivo_entrada}' no tiene columna 'titular'.")
  print("Columnas detectadas:", list(datos.columns))
  nombre_usuario = input(
      "\nIngresa el nombre del titular para este reporte: "
  ).strip()
  datos["titular"] = nombre_usuario
  df_filtrado = datos.copy()
else:
  print("\n--- TITULARES ENCONTRADOS ---")
  titulares_unicos = datos["titular"].dropna().unique()
  for idx, nombre in enumerate(titulares_unicos, start=1):
    print(f"{idx}. {nombre}")

  nombre_usuario = input(
      "\nEscribe el nombre del titular que deseas consultar: "
  ).strip()
  busqueda = normalizar_texto(nombre_usuario)

  # Crear columna temporal sin tildes para comparar
  datos["titular_norm"] = datos["titular"].apply(normalizar_texto)
  df_filtrado = datos[
      datos["titular_norm"].str.contains(busqueda, na=False)
  ].copy()


# 4. Cálculos financieros y generación de informe
if df_filtrado.empty:
  print(f"\nNo se encontraron movimientos para: '{nombre_usuario}'.")
else:
  titular_real = df_filtrado["titular"].iloc[0]

  # Sumatorias por tipo de movimiento
  creditos = df_filtrado[df_filtrado["tipo"] == "Credito"]["monto_cop"].sum()
  debitos = df_filtrado[df_filtrado["tipo"] == "Debito"]["monto_cop"].sum()
  flujo_neto = creditos + debitos  # Se asume que los débitos vienen negativos

  # Saldos y variaciones
  saldo_inicial = (
      df_filtrado["saldo_cop"].iloc[0] - df_filtrado["monto_cop"].iloc[0]
  )
  saldo_final = df_filtrado["saldo_cop"].iloc[-1]
  diferencia_saldo = saldo_final - saldo_inicial

  if saldo_inicial != 0:
    variacion_pct = (diferencia_saldo / saldo_inicial) * 100
  else:
    variacion_pct = 0.0

  # Impuestos (4x1000 en Colombia sobre salidas de dinero) y proyecciones
  impuesto_gmf = abs(debitos) * 0.004
  proyeccion_mes = saldo_final + flujo_neto
  proyeccion_neta = proyeccion_mes - impuesto_gmf

  # Construir el texto del informe en una lista de líneas
  lineas_informe = [
      "=" * 60,
      f"INFORME FINANCIERO DE MOVIMIENTOS - {str(titular_real).upper()}",
      "=" * 60,
      f"Total de transacciones analizadas: {len(df_filtrado)}",
      "\nDETALLE DE MOVIMIENTOS:",
  ]

  for _, fila in df_filtrado.iterrows():
    fecha_str = fila["fecha"].strftime("%d/%m/%Y")
    linea_mov = (
        f" - {fecha_str} | {fila['categoria']} | {fila['descripcion']}: "
        f"${fila['monto_cop']:,.0f}"
    )
    lineas_informe.append(linea_mov)

  lineas_informe.extend([
      "-" * 60,
      "RESUMEN DE SALDOS:",
      f" Saldo Inicial:            ${saldo_inicial:,.0f}",
      f" Total Ingresos (Crédito): ${creditos:,.0f}",
      f" Total Egresos (Débito):   ${debitos:,.0f}",
      f" Flujo Neto del Periodo:   ${flujo_neto:,.0f}",
      (
          f" Saldo Final:              ${saldo_final:,.0f}"
          f" ({variacion_pct:+.2f}%)"
      ),
      "-" * 60,
      "PROYECCIÓN E IMPUESTOS:",
      f" Impuesto 4x1000 estimado: ${impuesto_gmf:,.0f}",
      f" Saldo proyectado (1 mes): ${proyeccion_mes:,.0f}",
      f" Proyección descontando GMF:${proyeccion_neta:,.0f}",
      "=" * 60,
  ])

  # Unir todo el texto para mostrarlo y guardarlo
  texto_final = "\n".join(lineas_informe)
  print("\n" + texto_final + "\n")

  # Exportar el informe a un archivo de texto en la misma carpeta
  nombre_archivo_txt = f"Informe_{normalizar_texto(titular_real)}.txt"
  with open(nombre_archivo_txt, "w", encoding="utf-8") as archivo_salida:
    archivo_salida.write(texto_final)
  print(f"-> Informe guardado exitosamente en: {nombre_archivo_txt}")

  # 5. Gráfica de resultados (se visualiza en el panel 'Plots' de Spyder)
  etiquetas = [
      "Saldo Inicial",
      "Créditos",
      "Débitos",
      "Saldo Final",
      "Proyección",
  ]
  montos = [
      saldo_inicial,
      creditos,
      abs(debitos),
      saldo_final,
      proyeccion_mes,
  ]
  colores_barras = ["#8c8c8c", "#2e8b57", "#cd5c5c", "#4682b4", "#6a5acd"]

  fig, ax = plt.subplots(figsize=(9, 5))
  barras = ax.bar(etiquetas, montos, color=colores_barras, width=0.55)

  ax.set_title(
      f"Resumen Financiero - {titular_real} (COP)", fontsize=12, pad=15
  )
  ax.set_ylabel("Monto en Pesos (COP)", fontsize=10)
  ax.grid(axis="y", linestyle=":", alpha=0.6)

  # Poner el valor exacto encima de cada barra
  margen_superior = max(montos) * 0.02 if max(montos) > 0 else 1000
  for barra in barras:
    altura = barra.get_height()
    ax.text(
        barra.get_x() + barra.get_width() / 2,
        altura + margen_superior,
        f"${altura:,.0f}",
        ha="center",
        va="bottom",
        fontsize=9,
    )

  ax.set_ylim(0, max(montos) * 1.18 if max(montos) > 0 else 10000)
  plt.tight_layout()

  # Guardar también la gráfica como imagen para adjuntar al informe
  nombre_grafica = f"Grafica_{normalizar_texto(titular_real)}.png"
  plt.savefig(nombre_grafica, dpi=300)
  print(f"-> Gráfica guardada exitosamente en: {nombre_grafica}")

  plt.show()
