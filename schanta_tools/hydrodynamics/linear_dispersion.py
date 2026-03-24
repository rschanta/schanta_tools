import numpy as np
from scipy.optimize import brentq

def calculate_linear_dispersion(T=None,
                                   h=None):
    '''
    Solve the linear dispersion relation given period `T` and depth `h`
    using iterative root finding. Returns a tuple (k,L) of wavenumbe and 
    wavelength.
    '''
    # Define gravity and fluid density
    g = 9.81
    
    # Define orbital period
    omega = 2 * np.pi / T

    # Linear dispersion relation used for root finding
    def disp_relation(k):
        return omega**2 - g * k * np.tanh(k * h)
    
    # Use Brent's Method to solve for wave number k, define wavelength
    k = brentq(disp_relation, 1e-12, 10)
    L = 2 * np.pi / k
    


    return k,L
