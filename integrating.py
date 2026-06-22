import numpy as np
import matplotlib.pyplot as plt
import lmfit as lm

import lectura_datos as ld
import recalibracion as re


'''
Module that can be used to obtain the yield of a certain spectrum
'''

#Positions and limits of the Nitrogen UV peaks and of teh Argon Ir peaks
positions_UV = {310: (295, 320), 333: (325, 345), 355: (345, 365), 375: (365, 388), 405: (392, 412)}
positions_ir = {696: (5,6), 727: (4.5,3), 750: (5,6.5), 763: (6.5,3.5), 772: (5.5,4)}


def integral(wavelength:list, intensity:list) -> float:
    """
    Function that computes the yield of a certain spectrum and returns 0 if it's less than 0

    Args:
        wavelength (list): Array-like of wavelength points
        intensity (list): Array-like of intensity points

    Returns:
        float: Yield computed through the trapezoid rule
    """
    integral = np.trapezoid(intensity, wavelength)
    return integral if integral > 0 else 0


def skewed_gaussian_fit(wavelength:list, intensity:list) -> lm.model.ModelResult:
    """
    Function that fits the CF4 visible peak to a skewed gaussian in order to substract it
    from a certain spectrum to compute the Ar IR peaks' yields

    Args:
        wavelength (list): Wavelength of the spectrum
        intensity (list): Intensity of the spectrum

    Returns:
        lm.models.result: Result object of the fit to the visible peak
    """

    mask_fit = (wavelength >= 540) & (wavelength <= 680)
    wavelength_fit = wavelength[mask_fit]
    intensity_fit = intensity[mask_fit]


    skewed_model = lm.models.SkewedGaussianModel()
    params = skewed_model.make_params(
        amplitude=np.max(intensity_fit),
        center=630,
        sigma=30,
        gamma=0.5   # controls assymetry (positive = right)
    )

    # params['gamma'].set(max=1.2)


    # Ajuste
    result = skewed_model.fit(intensity_fit, params, x=wavelength_fit)


    #Plotting and other debugging logic-------------------------------------------


    # x_plot = np.linspace(500, 800, 2000)
    # plt.plot(x_plot, result.eval(x=x_plot), 'r')
    # print(result.fit_report())
    return result


def yield_computation(gas:str, concentration:float, pressure:float, cal:str, recal:str, function:str, run:str) -> tuple:
    """
    Function that calculates the yields of the peaks of interest of the mixture spectrum. If the mixture is with N2, it computes the global
    UV yield of the nitrogen peaks and the separate IR peaks of the Argon. If the mixture is with CF4 it computes the golbal yield of the UV
    of the CF4 peaks, the yield of the visible of CF4 and teh separate IR peaks of the Argon

    Args:
        gas (str): Gas of interest. For the moment only works with 'N2' and 'CF4'
        concentration (float): Concentration of gas 
        pressure (float): Pressure of the mixture
        cal (str): Calibration used on the raw data. Accepts '_C1' and '_C2' for the moment
        recal (str): Recalibration needs. Accepts 'abs' for absolute renomarlization, and 'renorm_recal' for both absolute an calibration renormalization
        function (str): Wether it's read from a pickle (outdated) or from a csv archive through a path. Accepts arguments 'pickle' and 'path'
        run (str): Set of data to be used. Accepts 'Raul' and 'Pablo'

    Returns:
        tuple: If gas is 'N2' returns the UV total yield and the Ar IR peaks' yields. If the gas is 'CF4' returns the UV and visible yields and the Ar IR peaks' yields
    """

    #Selecting the way of reading the spectrum. Pickle should now only be used for debugging purposes
    if function == 'path':
            wavelength, intensity = ld.obtain_spectrum_path(gas, concentration, pressure, cal, run)
    elif function == 'pickle':
        wavelength, intensity = ld.obtain_spectrum_pickle(ld.datos_pablo, concentration, pressure)

    #Recalibrating the spectrum if neccessary
    if recal == 'abs':
        intensity_norm = re.renorm_abs(intensity)
    elif recal == 'renorm_recal':
        intensity_norm = re.renorm_recal(intensity)
    else:
        intensity_norm = intensity

    #Used in a previous version of the code, not anymore
    # if cal == '_C2':
    #      intensity_norm *= re.ratio_C1_C2


    wavelength_refer, intensity_refer = ld.obtain_spectrum_path('CF4', 100, 1, cal, 'Pablo')
    mask_refer = (wavelength_refer >= 200) & (wavelength_refer <= 800)#(wavelength_refer >= 400) & (wavelength_refer <= 720)
    yield_refer = integral(wavelength_refer[mask_refer], intensity_refer[mask_refer])
    # yield_refer = np.trapezoid(intensity_refer[mask_refer], wavelength_refer[mask_refer])
    
    
    '''
    wavelength_refer_C1, intensity_refer_C1 = ld.obtain_spectrum_path('CF4', 5, 1, '_C1', 'Pablo')
    mask_refer = (wavelength_refer_C1 >= 400) & (wavelength_refer_C1 <= 720)
    yield_refer_C1 = np.trapezoid(intensity_refer_C1[mask_refer], wavelength_refer_C1[mask_refer])
    print(yield_refer_C1)

    wavelength_refer_C2, intensity_refer_C2 = ld.obtain_spectrum_path('CF4', 5, 1, '_C2', 'Pablo')
    mask_refer = (wavelength_refer_C2 >= 400) & (wavelength_refer_C2 <= 720)
    yield_refer_C2 = np.trapezoid(intensity_refer_C2[mask_refer], wavelength_refer_C2[mask_refer])
    print(yield_refer_C2)


    yield_refer = (yield_refer_C1 + yield_refer_C2 * re.ratio_C1_C2) / 2
    '''
    
    #Yields of interest for Ar/N2 mixtures
    if gas == 'N2':
         mask_N2 = (wavelength >= 323) & (wavelength<= 450)
         integral_N2 = integral(wavelength[mask_N2], intensity_norm[mask_N2])
        #  integral_N2 = np.trapezoid(intensity_norm[mask_N2], wavelength[mask_N2])
         integral_N2_norm = integral_N2 / yield_refer

         yields_ir = {}
         for peak, (lim_inf, lim_sup) in positions_ir.items():
            mask_ir = (wavelength >= peak - lim_inf) & (wavelength <= peak + lim_sup) 
            yields_ir[peak] = integral(intensity_norm[mask_ir], wavelength[mask_ir]) / yield_refer
            # yields_ir[peak] = np.trapezoid(intensity_norm[mask_ir], wavelength[mask_ir]) / yield_refer

    #Yields of interest for Ar/CF4 mixtures
    elif gas == 'CF4':
        mask_vis = (wavelength >= 400) & (wavelength <= 720)
        integral_vis = integral(wavelength[mask_vis], intensity_norm[mask_vis])
        # integral_vis = np.trapezoid(intensity_norm[mask_vis], wavelength[mask_vis])
        integral_vis_norm = integral_vis / yield_refer

        mask_UV = (wavelength >= 210) & (wavelength <= 400)
        integral_UV = integral(wavelength[mask_UV], intensity_norm[mask_UV])
        # integral_UV = np.trapezoid(intensity_norm[mask_UV], wavelength[mask_UV])
        integral_UV_norm = integral_UV / yield_refer

        #We fit the peak of visible CF4 to a skewed gaussian in order to substract it from
        #the spectrum; leaving only the Ar IR peaks
        skewed_gaussian_model = skewed_gaussian_fit(wavelength, intensity_norm)
        yields_ir = {}
        for peak, (lim_inf, lim_sup) in positions_ir.items():
           mask_ir = (wavelength >= peak - lim_inf) & (wavelength <= peak + lim_sup) 

           yield_ir_plus_cf4 = integral(wavelength[mask_ir], intensity_norm[mask_ir]) / yield_refer
        #    yield_ir_plus_cf4 = np.trapezoid(intensity_norm[mask_ir], wavelength[mask_ir]) / yield_refer
           yield_cf4 = integral(wavelength[mask_ir], skewed_gaussian_model.eval(x=wavelength[mask_ir] ) ) / yield_refer
        #    yield_cf4 = np.trapezoid(skewed_gaussian_model.eval(x=wavelength[mask_ir]), wavelength[mask_ir]) / yield_refer
           yield_ir = yield_ir_plus_cf4 - yield_cf4
           yields_ir[peak] = yield_ir if yield_ir > 0 else 0
        #    print(yield_ir_plus_cf4, yield_cf4)
        #    plt.plot(wavelength, intensity_norm)
        #    plt.plot(wavelength, skewed_gaussian_model.eval(x=wavelength))

    #---------Specific output for each mixture--------------------------------------
    if gas == 'N2':
         return integral_N2_norm, yields_ir
    
    elif gas == 'CF4':
         return integral_vis_norm, integral_UV_norm, yields_ir
    


