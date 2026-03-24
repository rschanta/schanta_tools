import numpy as np
import pandas as pd
import pyvista as pv
import xarray as xr
from scipy.optimize import brentq
import matplotlib.pyplot as plt
"""
This contains functionality to compress and post-process wavegages from the 
.txt files and the .vtu file outputs.
"""

def make_gage_netcdf(txt_paths = None,
                     vtu_path = None):
    '''
    Use the .txt wavegage output and a single WaveGage_00000.vtu file. Note that
    txt_paths is assumed to be a LIST, since it can in multiple files from
    hot starts and then merges them together
    '''
    
    ## Read in x from .vtu
    mesh = pv.read(vtu_path)
    x_gage = np.sort(mesh.points[:, 0])  # (gage,)

    ## Read in and concatenate all gage files
    dfs = [pd.read_csv(p, delim_whitespace=True) for p in txt_paths]
    df = pd.concat(dfs, ignore_index=True)

    ## Drop duplicate times but keep first occurence
    df = df.drop_duplicates(subset="time", keep="first").sort_values("time").reset_index(drop=True)

    ## Convert to arrays
    t = df["time"].to_numpy()
    Z = df.drop(columns="time").to_numpy()  # (time, gage)

    ## Build dataset for xarray
    ds = xr.Dataset(
        data_vars=dict(
            eta=(["time", "gage"], Z),
        ),
        coords=dict(
            time=t,
            gage=np.arange(len(x_gage)),
            x=("gage", x_gage),
        ),
    )

    return ds

def add_gage_propagation_time_brent(ds, x_wavemaker, h, T, g=9.81):
    """
    Assuming a flume setup, calculates the estimated propagation time from the
    wavemaker position to the position of the wave gages. The ds xarray must 
    have already been created by `make_gage_netcdf`
    
    AThis applies Airy Theory to use the group velocity as the relevant 
    velocity in the calculation for a given constant water depth h and 
    period T. Of course, this is approximate.
    """
    x_gage = ds["x"].values.astype(float)

    omega = 2.0 * np.pi / float(T)

    # Dispersion: omega^2 = g k tanh(k h)  ->  f(k)=0
    def f(k):
        return g * k * np.tanh(k * float(h)) - omega**2

    # Bracket for k:
    # small k -> f(k) ~ g*k^2*h - omega^2 < 0
    # large k -> f(k) ~ g*k - omega^2 > 0
    k_lo = 1e-12
    k_hi = max(1.0, (omega**2) / g * 100.0)  # generous upper bound

    # If not bracketed initially, expand until it is (assume it will work)
    while f(k_lo) * f(k_hi) > 0:
        k_hi *= 2.0

    k = brentq(f, k_lo, k_hi)

    # Phase + group velocity (Airy)
    c = omega / k
    kh = k * float(h)
    n = 0.5 * (1.0 + (2.0 * kh) / np.sinh(2.0 * kh))
    cg = n * c

    # Travel time from wavemaker to each gage
    dx = x_gage - float(x_wavemaker)
    t_prop = dx / cg

    ds = ds.copy()
    ds["t_prop"] = ("gage", t_prop)
    ds["t_prop"].attrs.update(
        dict(
            long_name="Airy linear group-velocity propagation time from wavemaker",
            units="s",
            x_wavemaker=float(x_wavemaker),
            h=float(h),
            T=float(T),
            g=float(g),
        )
    )

    ds.attrs["cg_used"] = float(cg)
    ds.attrs["k_used"] = float(k)
    ds.attrs["c_used"] = float(c)
    ds.attrs["n_used"] = float(n)
    ds.attrs["x_wavemaker"] = float(x_wavemaker)
    ds.attrs["h_used_for_cg"] = float(h)
    ds.attrs["T_used_for_cg"] = float(T)

    return ds



def add_raw_psd_and_hmo(ds, t_start=0.0, detrend=True, demean=True):
    """
    From the output of `make_gage_netcdf`, calculates the PSD and associated 
    bulk parameters at each gage. It adds the following parameters to the dataset:
        - ds["freq"](freq)
        - ds["psd_eta"](freq, gage)
        - ds["H"](gage)

    It operates the following way:
      1) Drop time < t_start
      2) Raw one-sided PSD via single FFT over the remaining record
         (same frequency grid for all gages)
      3) Integrates S(f) numerically to get m0, then H = 2*sqrt(2m0)
    """
    ds2 = ds.sel(time=slice(t_start, None)).copy()

    t = ds2["time"].values.astype(float)
    eta = ds2["eta"].values.astype(float)  # (nt, ng)
    mask = np.isclose(eta, 0.0)   # True where value ≈ 0
    eta[mask] += 6
    
    nt, ng = eta.shape
    dt = float(np.median(np.diff(t)))
    fs = 1.0 / dt

    # --- preprocess each gage time series ---
    if demean:
        eta = eta - np.mean(eta, axis=0, keepdims=True)

    if detrend:
        # remove best-fit line per gage: eta -= (a*t + b)
        # build design matrix [t, 1]
        A = np.vstack([t, np.ones_like(t)]).T  # (nt, 2)
        # least squares for all gages at once
        coeff, _, _, _ = np.linalg.lstsq(A, eta, rcond=None)  # (2, ng)
        trend = A @ coeff  # (nt, ng)
        eta = eta - trend

    # --- FFT ---
    X = np.fft.rfft(eta, axis=0)  # (nf, ng)
    freq = np.fft.rfftfreq(nt, d=dt)  # (nf,)

    # --- one-sided PSD S(f) such that var ≈ ∫_0^{fN} S(f) df ---
    # two-sided PSD: |X|^2 / (fs * N)
    # one-sided: double interior bins (not DC or Nyquist)
    psd = (np.abs(X) ** 2) / (fs * nt)  # (nf, ng)

    if psd.shape[0] > 2:
        psd[1:-1, :] *= 2.0
    elif psd.shape[0] == 2:
        # only DC + Nyquist
        pass

    # Calculate wave height (assume linear theory)
    E = np.trapz(psd, freq, axis=0)        
    Hmo = 2.0 * np.sqrt(2*E)                 

    # --- attach to dataset ---
    ds2 = ds2.assign_coords(freq=("freq", freq))
    ds2["psd_eta"] = (("freq", "gage"), psd)
    ds2["psd_eta"].attrs.update(dict(long_name="One-sided PSD of eta (raw FFT)", units="eta^2/Hz"))

    ds2["Hmo"] = ("gage", Hmo)
    ds2["Hmo"].attrs.update(dict(long_name="Spectral significant wave height", units="eta"))

    # helpful metadata
    ds2.attrs["psd_method"] = "raw_fft"
    ds2.attrs["t_start_used"] = float(t_start)
    ds2.attrs["dt_used"] = float(dt)
    ds2.attrs["fs_used"] = float(fs)
    ds2.attrs["nt_used_for_psd"] = int(nt)

    return ds2