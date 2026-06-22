from integrating import yield_computation
from lectura_datos import obtain_spectrum_path
from recalibracion import renorm_abs
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import dill



'''
Script for the producing of the yields of interest in Ar/CF4 mixtures. The final yields are the mean of both calibrations (Pablo and mine). We have two sources of uncertainty.
Sistematic uncertainty comes from the difference between the setups (closed/open), which affects the calibration. It is basically the semidifference between the yields in both calibrations.
Statistic uncertainty comes from the aleatory variation that a spectrum can have between two measurements. Pablo computed it for Ar/CF4 and we are using it for all mixtures (the results are on 'path_stat_errors')
'''

concs = [0, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]

pressures = [1, 2, 3, 4, 5]

path_stat_errors = r'C:\Users\rauls\Desktop\Lab\Programas_analisis_CERN\Datos\Yields_results_Raul_ERRORS_UV_VIS.xlsx'
stat_errors_df = pd.read_excel(path_stat_errors)

def stat_uncertainty(value:float, concentration:float, pressure:int, region:str) -> float:
    """
    Function that computes the statistical uncertainty for a given yield of interest.

    Args:
        value (float): Yield whose uncertainty wants to be calculated
        concentration (float): Concentration of the wavelength-shifter gas
        pressure (int): Pressure of the mixture
        region (str): Region of the spectrum where the yield has been computed. Accepts 'uv' for yields below 400 nm
            and 'vis' for yields above 400 nm
 
    Returns:
        float: Statistical uncertainty of value
    """
    #We transform region into the strings that define the columns of statistical errors in de .xlsx
    dic_regions = {'uv': 'Err [210, 400]', 'vis': 'Err [400, 700]'}
    mask_conc_stat = stat_errors_df['Concentration'].apply(lambda x: np.isclose(x, concentration + 0.01, rtol=43e-2))#The tolerance is selected to work on this df
    mask_press_stat = stat_errors_df['Pressure'].apply(lambda x: np.isclose(x, pressure, rtol=43e-2))
    return value * stat_errors_df[mask_conc_stat & mask_press_stat][dic_regions[region]].iloc[0]



rows = []
for conc in concs:
    if conc == 20 or conc == 50:
        run = 'Raul'
        recal = 'abs'
    else: 
        run = 'Pablo'
        recal = None

    pressures_conc = [1, 2.5, 4] if conc == 100 else pressures

    for P in pressures_conc:
        yield_vis_C1, yield_uv_C1, yields_ir_C1 = yield_computation('CF4', conc, P, '_C1', recal, 'path', run)
        yield_vis_C2, yield_uv_C2, yields_ir_C2 = yield_computation('CF4', conc, P, '_C2', recal, 'path', run)

        # print(conc, P , yield_uv_C1, yield_uv_C2)

        yield_vis = (yield_vis_C1 + yield_vis_C2) / 2
        yield_uv = (yield_uv_C1 + yield_uv_C2) / 2 
        yields_ir = {key: (yields_ir_C1[key] + yields_ir_C2[key]) / 2 for key in yields_ir_C2.keys()}

        u_yield_vis_sis = abs(yield_vis_C1 - yield_vis_C2) / 2
        u_yield_vis_stat = stat_uncertainty(yield_vis, conc, P, 'vis')
        u_yield_vis_combined = np.sqrt(u_yield_vis_sis ** 2 + u_yield_vis_stat ** 2)

        u_yield_uv_sis = abs(yield_uv_C1 - yield_uv_C2) / 2
        u_yield_uv_stat = stat_uncertainty(yield_uv, conc, P, 'uv')
        u_yield_uv_combined = np.sqrt(u_yield_uv_sis ** 2 + u_yield_uv_stat ** 2)

        us_yields_ir_sis = {key: abs(yields_ir_C1[key] - yields_ir_C2[key]) / 2 for key in yields_ir_C2.keys()}
        us_yields_ir_stat = {key: stat_uncertainty(yields_ir[key],conc, P, 'vis') for key in yields_ir_C2.keys()}
        us_yields_ir_combined = {key: np.sqrt(us_yields_ir_sis[key] ** 2 + us_yields_ir_stat[key] ** 2) for key in yields_ir_C2.keys()}

        wavelength_refer_C1, intensity_refer_C1 = obtain_spectrum_path('CF4', 5, 1, '_C1', 'Pablo')
        wavelength_C1, intensity_C1 = obtain_spectrum_path('CF4', conc, P, '_C1', run)
        wavelength_refer_C2, intensity_refer_C2 = obtain_spectrum_path('CF4', 5, 1, '_C2', 'Pablo')
        wavelength_C2, intensity_C2 = obtain_spectrum_path('CF4', conc, P, '_C2', run)

        if conc == 20 or conc == 50:
            intensity_C1_renorm = renorm_abs(intensity_C1) / max(intensity_refer_C1[400:1400])
            intensity_C2_renorm = renorm_abs(intensity_C2) / max(intensity_refer_C2[400:1400])
        else:
            intensity_C1_renorm = intensity_C1 / max(intensity_refer_C1[400:1400])
            intensity_C2_renorm = intensity_C2 / max(intensity_refer_C2[400:1400])

        mean_intensity = (intensity_C1_renorm + intensity_C2_renorm) / 2
        mean_spectrum = {'wavelength': wavelength_C1, 'intensity': mean_intensity}
        C1_spectrum = {'wavelength': wavelength_C1, 'intensity': intensity_C1_renorm}
        C2_spectrum = {'wavelength': wavelength_C2, 'intensity': intensity_C2_renorm}


        rows.append({'concentration_CF4': conc, 'P (bar)': P, 'yields_zonas': {'vis': yield_vis, 'uv': yield_uv, 'ir': yields_ir},
                     'u_yields_zonas': {'vis': u_yield_vis_combined, 'uv': u_yield_uv_combined, 'ir': us_yields_ir_combined}, 
                     'u_yields_zonas_sis': {'vis': u_yield_vis_sis, 'uv': u_yield_uv_sis, 'ir': us_yields_ir_sis},
                     'u_yields_zonas_stat': {'vis': u_yield_vis_stat, 'uv': u_yield_uv_stat, 'ir': us_yields_ir_stat},
                     'mean_spectrum': mean_spectrum, 'C1_spectrum': C1_spectrum, 'C2_spectrum': C2_spectrum})


df = pd.DataFrame(rows)

fig, ax = plt.subplots(dpi = 300)
fig2, ax2 = plt.subplots(dpi = 300)

for P in pressures:
    yields_vis = []
    yields_uv = []
    for conc in concs[1:-1]:
        mask = (df['concentration_CF4'] == conc) & (df['P (bar)'] == P)
        yields_uv.append(df[mask].iloc[0]['yields_zonas']['uv'])
        yields_vis.append(df[mask].iloc[0]['yields_zonas']['vis'])
        # print(yield_N2)
    
    ax.plot(concs[1:-1], yields_vis, '.-', label=f'P: {P} bar')
    ax2.plot(concs[1:-1], yields_uv, '.-', label=f'P: {P} bar')
    

ax.legend()
ax.set_yscale('log')
ax.set_xscale('log')

ax2.legend()
ax2.set_yscale('log')
ax2.set_xscale('log')

ax.set_title('Vis yields')
ax2.set_title('uv yields')

path_save = 'Resultados/CF4_data_pure_CF4_nomalised.pkl'

with open(path_save, 'wb') as f:
    dill.dump(df, f)