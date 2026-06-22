import numpy as np
import pandas as pd
import os



path_pablo = "Datos\Dataframe_Spectra_ArCF4_water_corrected"
datos_pablo = pd.read_pickle(path_pablo)

def generate_paths(gas:str, concentrations, pressures, cal:str, run:str):
    """

    Function that generates the path or list of paths where the spectrum or list of spectra are located

    Args:
        gas (str): Name of the gas mixed with Argon. It accepts N2, CF4, ... (check spectra folder to see the gases)
        concentrations (float or list of floats): concentration or list of concentrations of gas
        pressures (float or list of floats): pressure or list of pressures of the mixture
        cal (str): Name of the calibration used to transform the raw data (the raw data is always the same). Accepts '_C1' and '_C2' for the moment
        run (str): Set of data to be used. Accepts 'Raul' and 'Pablo'

    Returns:
        os.path: path or list of paths of the spectra that the user requests
    """
    if run == 'Pablo':
        base_dir = 'Datos\Spectra_Pablo'

    elif run == 'Raul':
        base_dir = "Datos\Spectra_2025_Pablo_Raul_Genaro"

    #Case of a list of spectra-------------------------------------------------
    if isinstance(concentrations, list):
        paths = {}
        for conc in concentrations:
            # if conc == 0.1:
            #     folder = '0-1'
            # elif conc == 0.5:
            #     folder = '0-5'
            # elif conc == 0.2:
            #     folder = '0-2'
            # else:
            #     folder = str(conc)
            for P in pressures:
                path = os.path.join(
                    base_dir,
                    gas,
                    str(conc).replace('.', '-'),                  # concentration folde
                    f"{str(P).replace('.', '-')}_bar",              # pressure folder
                    "40kV40mA", "0V", f"Results{cal}",
                    "0V-0.97uA-calibratedResults.csv"
                )
                paths[(conc, P)] = path

    #case of a single spectrum------------------------------------------------
    else:
        # if concentrations == 0.1:
        #         folder = '0-1'
        # elif concentrations == 0.5:
        #     folder = '0-5'
        # else:
        #         folder = str(concentrations)

        paths = path = os.path.join(
                    base_dir,
                    gas,
                    str(concentrations).replace('.', '-'),                  # concentration folder
                    f"{str(pressures).replace('.', '-')}_bar",              # pressure folder
                    "40kV40mA", "0V", f"Results{cal}",
                    "0V-0.97uA-calibratedResults.csv"
                )
        
    return paths



def obtain_spectrum_path(gas:str, concentration:float, pressure:float, cal:str, run:str) -> tuple[list, list]:
    """

    Function that obtains the desired spectrum

    Args:
        gas (str): Name of the gas mixed with Argon. It accepts N2, CF4, ... (check spectra folder to see the gases)
        concentration (float): concentration of gas
        pressure (float): pressure or list of pressures of the mixture
        cal (str): Name of the calibration used to transform the raw data (the raw data is always the same). Accepts '_C1' and '_C2' for the moment
        run (str): Set of data to be used. Accepts 'Raul' and 'Pablo'

    Returns:
        tuple[list, list]: Two lists with the wavelength and current normalised intensity of the spectrum requested
    """

    path = generate_paths(gas, concentration, pressure, cal, run)

    if run == 'Pablo':
        path_logbook = 'Datos\Spectra_Pablo\logbook_pablo.xlsx'
    elif run == 'Raul':
        path_logbook = 'Datos\Spectra_2025_Pablo_Raul_Genaro\Whole_Data.xlsx'

    df = pd.read_csv(path)
    df_logbook = pd.read_excel(path_logbook)

    wavelength = df['wavelength']
    intensity = df['intensity']

    mask_gas = df_logbook['Element B'] == gas
    mask_concentration = df_logbook['Concentration B'] == concentration
    mask_pressure = df_logbook['Pressure (bar)'] == pressure
    current = df_logbook['SC'][mask_concentration & mask_gas & mask_pressure]
    
    intensity_norm = intensity / (abs(current.values[0]) ) #* t) Pablo no tiene el tiempo así que para comparar medidas lo normalizamos a corriente

    return wavelength, intensity_norm


def obtain_spectrum_pickle(pickle:pd.DataFrame, concentration:float, pressure:float) -> tuple[list, list]:
    """
    Deprecated function that reads the data of Pablo in a pickle and obtain the spectrum from it

    Args:
        pickle (pd.DataFrame): Dataframe that contains the spectra
        concentration (float): Concentration of gas
        pressure (float): Pressure of the mixture

    Returns:
        tuple[list, list]: Two lists with the wavelength and current normalised intensity of the spectrum requested
    """

    #It only reads for the format in Pablo's data pickle
    mask_conc = pickle['CF4 Concentration'] == concentration
    mask_P = pickle['Pressure'] == pressure
    mask_tube = pickle['Tube Intensity'] == '40kV40mA'
    mask_V = pickle['Voltages'] == 0

    row = pickle[mask_conc & mask_P & mask_tube & mask_V].iloc[0]

    spectrum = row['Data']
    current = row['Currents']

    wavelength = spectrum[:, 0]
    intensity = spectrum[:, 1]

    intensity_norm = intensity / current 

    return wavelength, intensity_norm


