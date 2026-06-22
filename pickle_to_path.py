import pandas as pd
import numpy as np
import os

 
# ── Rutas ────────────────────────────────────────────────────────────────────
PICKLE_PATH = r"C:\Users\rauls\Desktop\Lab\Programas_analisis_CERN\Datos\Dataframe_Spectra_ArCF4_water_corrected"
OUTPUT_ROOT = r"C:\Users\rauls\Desktop\Lab\Programas_analisis_CERN\Datos\Spectra_Pablo\CF4"
EXCEL_PATH  = os.path.join(os.path.dirname(OUTPUT_ROOT), "logbook_pablo.xlsx")
 
# ── Limpia strings para nombres de carpeta válidos en Windows ─────────────────
def safe(val):
    return str(val).replace("/", "_").replace("\\", "_").replace(":", "_").replace('.', '-')
 
# ── Carga del pickle ──────────────────────────────────────────────────────────
print("Cargando pickle...")
df = pd.read_pickle(PICKLE_PATH)
print(f"  {len(df)} filas cargadas.")
 
# ── Construye el logbook: una fila por concentración, corriente a 0V ──────────
logbook_rows = []
for (conc_raw, pressure), group in df.groupby(['CF4 Concentration', 'Pressure']):
    row_0v = group[(group['Voltages'] == 0) & (group['Tube Intensity'] == '40kV40mA')].iloc[0]
    current = row_0v['Currents']

    conc_fmt = int(conc_raw) if float(conc_raw).is_integer() else conc_raw

    logbook_rows.append({
        'Element A':       'Ar',
        'Concentration A': 100 - conc_raw,
        'Element B':       'CF4',
        'Concentration B': conc_raw,
        'Pressure (bar)':  pressure,
        'SC':              current,
    })
 
logbook_df = pd.DataFrame(logbook_rows).sort_values('Concentration B').reset_index(drop=True)
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
logbook_df.to_excel(EXCEL_PATH, index=False)
print(f"  Logbook guardado: {EXCEL_PATH}")
 
# ── Recorre todas las filas y guarda los CSVs ─────────────────────────────────
for idx, row in df.iterrows():
    conc     = row['CF4 Concentration']
    pressure = row['Pressure']
    tube     = row['Tube Intensity']
    voltage  = row['Voltages']
    current  = row['Currents']
    spectrum = row['Data']  # array (N, 2)
 
    wavelength = spectrum[:, 0]
    intensity  = spectrum[:, 1]
 
    # ── Formato de valores numéricos ─────────────────────────────────────────
    conc    = int(conc)    if float(conc).is_integer()    else conc
    pressure= int(pressure)    if float(pressure).is_integer()    else pressure
    voltage = int(voltage) if float(voltage).is_integer() else voltage
    current = int(current) if float(current).is_integer() else current
 
    v_str = f"{voltage}V"
    c_str = f"{current}uA"
 
    # ── Nombre del CSV ────────────────────────────────────────────────────────
    csv_name = f"{v_str}-0.97uA-calibratedResults.csv"
 
    # ── Ruta: OUTPUT_ROOT/conc/P/tube/voltage/ ────────────────────────────────
    dir_path = os.path.join(
        OUTPUT_ROOT,
        safe(conc),
        safe(pressure) + '_bar',
        safe(tube),
        safe(v_str),
        'Results_C1'
    )
    os.makedirs(dir_path, exist_ok=True)
 
    csv_path = os.path.join(dir_path, csv_name)
 
    # ── Guarda el CSV ─────────────────────────────────────────────────────────
    pd.DataFrame({'wavelength': wavelength, 'intensity': intensity}).to_csv(csv_path, index=False)
    print(f"  [{idx}] Guardado: {csv_path}")
 
print("\n✅ Proceso completado.")