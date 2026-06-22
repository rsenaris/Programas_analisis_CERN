import numpy as np
import matplotlib.pyplot as plt
import lectura_datos as ld

'''
Module for spectrum recalibrating. The standard is to always bring the data to Pablo's conditions
For that we need to take into account the different calibrations with which the raw data can be 
proccessed, and the absolute difference between runs at the same calibration.
We use the spectra of Ar/CF4 95/5 at 5 bar as standard reference in the visible peak
'''

#3 spectra needed for recalibration. Pablo's spectrum (reference) and Raul's spectrum for both calibrations
wavelength_CF4_5_5_pablo, intensity_CF4_5_5_pablo = ld.obtain_spectrum_path('CF4', 5, 5, '_C1', 'Pablo')
wavelength_CF4_5_5_raul_C1, intensity_CF4_5_5_raul_C1 = ld.obtain_spectrum_path('CF4', 5, 5, '_C1', 'Raul')
wavelength_CF4_5_5_raul_C2, intensity_CF4_5_5_raul_C2 = ld.obtain_spectrum_path('CF4', 5, 5, '_C2', 'Raul')


#absolute difference between spectrums with the same calibration
ratio_recal_abs = max(intensity_CF4_5_5_pablo[400:1400]) / max(intensity_CF4_5_5_raul_C1[400:1400])

#Difference between calibrations at the visible peak
ratio_C1_C2 = max(intensity_CF4_5_5_raul_C1[400:1400]) / max(intensity_CF4_5_5_raul_C2[400:1400])

fig, ax =plt.subplots(dpi=300)

ax.plot(wavelength_CF4_5_5_pablo, intensity_CF4_5_5_pablo, label = 'Datos Pablo C1 5% CF4')
ax.plot(wavelength_CF4_5_5_raul_C1, intensity_CF4_5_5_raul_C1 * ratio_recal_abs, label= 'Datos Raul C1 5% CF4 renormalizados a Pablo')
ax.plot(wavelength_CF4_5_5_raul_C2, intensity_CF4_5_5_raul_C2 * ratio_C1_C2 * ratio_recal_abs, label= 'Datos Raul C2 5% CF4 renormalizados a Pablo')
ax.plot(wavelength_CF4_5_5_raul_C1, intensity_CF4_5_5_raul_C1 , label= 'Datos Raul C1 5% CF4 ')
ax.plot(wavelength_CF4_5_5_raul_C2, intensity_CF4_5_5_raul_C2 * ratio_C1_C2 , label= 'Datos Raul C2 5% CF4 recalibrados ')
ax.legend()



def renorm_abs(intensity:list) -> list:
    """
    Function that renormalizes a spectrum so that it matches the absolute scale of the visible
    peak of Ar/CF4 95/5 at 5 bar of Pablo

    Args:
        intensity (list): current normalised intensity

    Returns:
        list: renormalised intensity
    """
    return intensity * ratio_recal_abs

def recal(intensity:list) -> list:
    """
    Function that reaclibrates a sepctrum form C2 to C1

    Args:
        intensity (list): current normalised intensity

    Returns:
        list: renormalised intensity
    """
    return intensity * ratio_C1_C2

def renorm_recal(intensity:list) -> list:
    """
    Function that renormalizes a spectrum so that it matches the absolute scale of the visible
    peak of Ar/CF4 95/5 at 5 bar of Pablo and recalibrtes for C2 to C1

    Args:
        intensity (list): current normalised intensity

    Returns:
        list: renormalised intensity
    """
    return intensity * ratio_C1_C2 * ratio_recal_abs

