import numpy as np
from scipy.optimize import brentq
import pandas as pd
import matplotlib.pyplot as plt



def calculate_linear_hydrodynamics(T=None,
                                   h=None,
                                   H=None,
                                   rho = None):
    '''
    Solve the linear dispersion relation given period `T` and depth `h`
    using iterative root finding
    '''
    # Define gravity and fluid density
    g = 9.81
    if not rho:
        rho = 1000
    #print(f'rho used: {rho}')
    # Define orbital period
    omega = 2 * np.pi / T
    # Define amplitude
    a = H/2

    # Linear dispersion relation used for root finding
    def disp_relation(k):
        return omega**2 - g * k * np.tanh(k * h)
    
    # Use Brent's Method to solve for wave number k, define wavelength
    k = brentq(disp_relation, 1e-12, 10)
    L = 2 * np.pi / k
    
    # Calculate celerity and group velocity
    c = omega/k
    n = 0.5*(1+(2*k*h)/np.sinh(2*k*h))
    cg = n*c
    
    # Calculate wave energy and flux
    E = (1/2)*rho*g*a**2
    F = E*cg
    
    # Calculate SWL hydrostatic pressure and wave-induced hydrostatic pressure
    P_h = rho*g*h
    P_a = rho*g*a/np.cosh(k*h)
    
    # Calculate Stokes Drift about z = 0
    U_stokes = (a**2*omega*k/2)*np.cosh(2*k*(h+0))/((np.sinh(k*h))**2)
    
    # Define kh, a/h, d/L, H/L
    kh = k*h
    a_h = a/h
    d_L = h/L
    H_L = H/L
    
    # Particle Displacements at surface
    x_disp_surface = a*np.cosh(2*np.pi*(0+h)/L)/np.sinh(2*np.pi*h/L)
    z_disp_surface = a*np.sinh(2*np.pi*(0+h)/L)/np.sinh(2*np.pi*h/L)
    
    # Particle Displacements at bed
    x_disp_bed = a*np.cosh(2*np.pi*(-h+h)/L)/np.sinh(2*np.pi*h/L)
    z_disp_bed = a*np.sinh(2*np.pi*(-h+h)/L)/np.sinh(2*np.pi*h/L)

    return {'k': k,'L': L,
            'omega': omega,'T': T,
            'a': a, 'H': H,
            'h': h,
            'c': c, 'n': n,'cg': cg,
            'E': E,'F': F,
            'P_h': P_h,'P_a': P_a,
            'U_stokes':U_stokes,
            'kh': kh,'a_h':a_h, 'd_L':d_L,'H_L':H_L,
            'x_disp_surface': x_disp_surface,'z_disp_surface': z_disp_surface,
            'x_disp_bed':x_disp_bed, 'z_disp_bed': z_disp_bed}





