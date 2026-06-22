import matplotlib.pyplot as plt
import lectura_datos as ld
import recalibracion as re

'''
Module for spectrum plotting. Any spectrum functions should be added here
'''
def spectra_galery(dic_spectra:dict) -> tuple[plt.figure, plt.axes]:
    """
    Function that plots an arbitrary number of spectra together

    Args:
        dic_spectra (dict): Dictionary that contains the instructions for the plotting. The key is the label in the legend. Then the 
            there is a tuple with (gas, concentration, pressure, calibration folder, recalibartion necessities, wether it's read through pickle or path, set of data) 

    Returns:
        tuple[plt.figure, plt.axes]: figure and axes pruduced
    """
    fig, ax = plt.subplots(dpi=300)

    for label, (gas, conc, P, cal, recal, function, run) in dic_spectra.items():
        #Logic for reading the different types of data-------------------------
        if function == 'path':
            wavelength, intensity = ld.obtain_spectrum_path(gas, conc, P, cal, run)
        elif function == 'pickle':
            wavelength, intensity = ld.obtain_spectrum_pickle(ld.datos_pablo, conc, P)

        #Recalibrating the data if needed--------------------------------------
        if recal == 'abs':
            intensity_norm = re.renorm_abs(intensity)
        elif recal == 'renorm_recal':
            intensity_norm = re.renorm_recal(intensity)
        else:
            intensity_norm = intensity

        # wavelength_refer, intensity_refer = ld.obtain_spectrum_pickle(ld.datos_pablo, 5, 1)

        ax.plot(wavelength, intensity_norm , label=label)
        # ax.axvline(420, color ='r')
    ax.legend()
    ax.set_xlabel('Wavelength (nm)')
    ax.set_ylabel('Intensity (a.u.)')

    return fig, ax


dic_spectra = {'Pure Ar Pablo': ('CF4', 0, 1, '', None, 'pickle', 'Pablo'),
               'Pure Ar Raúl': ('N2', 0, 1, '_C1', 'abs', 'path', 'Raul'),
               'ArCF4 95/5 Pablo': ('CF4', 5, 1, '', None, 'pickle', 'Pablo'),
               'ArCF4 95/5 Raúl': ('CF4', 5, 1, '_C1', 'abs', 'path', 'Raul'),
               'Pure CF4 Pablo': ('CF4', 100, 1, '', None, 'pickle', 'Pablo'),
               'Pure CF4 Raúl': ('CF4', 100, 1, '_C1', 'abs', 'path', 'Raul')}


dic_spectra_2 = {
               'ArCF4 95/5 Raúl': ('CF4', 5, 1, '_C1', 'abs', 'path', 'Raul'),
               'Pure N2 Raúl': ('N2', 100, 1, '_C1', 'abs', 'path', 'Raul'),
               'Ar/N2 99/1  Raúl': ('N2', 1, 1, '_C1', 'abs', 'path', 'Raul'),
               }

dic_spectra_3 = {
               'ArCF4 95/5 Raúl': ('CF4', 5, 1, '_C1', 'abs', 'path', 'Raul'),
               'ArCF4 80/20 Raúl': ('CF4', 20, 1, '_C1', 'abs', 'path', 'Raul'),
               'Ar/CF4 50/50  Raúl': ('CF4', 50, 1, '_C1', 'abs', 'path', 'Raul'),
               'Pure CF4  Pablo': ('CF4', 100, 1, '_C1', None, 'path', 'Pablo')
               }

dic_spectra_4 = {
               'ArCF4 95/5 Raúl': ('CF4', 5, 1, '_C2', 'abs', 'path', 'Raul'),
               'ArCF4 80/20 Raúl': ('CF4', 20, 1, '_C2', 'abs', 'path', 'Raul'),
               'Ar/CF4 50/50  Raúl': ('CF4', 50, 1, '_C2', 'abs', 'path', 'Raul'),
               'Pure CF4 Pablo': ('CF4', 100, 1, '_C2', None, 'path', 'Pablo')
               }

spectra_galery(dic_spectra)

spectra_galery(dic_spectra_2)

spectra_galery(dic_spectra_3)

spectra_galery(dic_spectra_4)