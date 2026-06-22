import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


'''
Script to do some debugging on the data results
'''

CF4_data = pd.read_pickle('Resultados/CF4_data.pkl')
N2_data = pd.read_pickle('Resultados/N2_data.pkl')


def data_reading(gas:str, concentration:float, pressure:int) -> pd.DataFrame:
    """
    Function that reads a specific row of concentration and pressure in the Dataframe of a given mixture

    Args:
        gas (str): Gas of the mixture
        concentration (float): Concentration of gas
        pressure (int): Pressure of the mixture

    Returns:
        pd.DataFrame: Row desired of the results Dataframe
    """
    if gas == 'CF4':
        data = CF4_data.copy()
    elif gas == 'N2':
        data = N2_data.copy()

    mask = (data[f'concentration_{gas}'] == concentration) & (data['P (bar)'] == pressure)
    row = data[mask].iloc[0]

    return row

row_CF4_5_1 = data_reading('CF4', 5, 1)
row_N2_100_1 = data_reading('N2', 100, 1)
row_N2_0_1 = data_reading('N2', 0, 1)
row_CF4_0_1 = data_reading('CF4', 0, 1)

fig, ax = plt.subplots(dpi = 300)

ax.plot(row_CF4_5_1['mean_spectrum']['wavelength'], row_CF4_5_1['mean_spectrum']['intensity'], label='5% CF4 1 bar')
ax.plot(row_N2_100_1['mean_spectrum']['wavelength'], row_N2_100_1['mean_spectrum']['intensity'], label='100% N2 1 bar' )
ax.plot(row_N2_0_1['mean_spectrum']['wavelength'], row_N2_0_1['mean_spectrum']['intensity'], label='0% N2 1 bar' )
ax.plot(row_CF4_0_1['mean_spectrum']['wavelength'], row_CF4_0_1['mean_spectrum']['intensity'], label='0% CF4 1 bar' )

ax.legend()



concentrations = [0, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50]
pressures = [1, 2, 3, 4, 5]



positions_ir = {696: (5,6), 727: (4.5,3), 750: (5,6.5), 763: (6.5,3.5), 772: (5.5,4)}

for key in positions_ir.keys():
    fig2, ax2 = plt.subplots(dpi = 300)
    ax2.set_title(f'IR CF4 yields: {key}nm peak')
    
    for P in pressures:
        list_ir = []
        for conc in concentrations:
            row = data_reading('CF4', conc, P)
        
            list_ir.append(row['yields_zonas']['ir'][key] )
        ax2.plot(concentrations, list_ir, '.-', label = f'P={P} bar')
    ax2.legend()
    ax2.set_xscale('symlog')
