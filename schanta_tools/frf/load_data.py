import schanta_tools as sch
import pandas as pd
import matplotlib.pyplot as plt
import xarray as xr
import numpy as np

'''
This file contains tools to load relevant data from the FRF database as 
specified

'''


def load_profile_data(path,
                      profileNumber = None,
                      surveyNumber = None):
    # Load in the data
    ds = xr.load_dataset(path)
    # If surveyNumber not None, narrow done
    if surveyNumber:
        ds = ds.where(ds.surveyNumber==surveyNumber,drop=True)
    # If profileNumber not None, narrow done
    if profileNumber:
        ds = ds.where(ds.profileNumber==profileNumber,drop=True)
        
    return ds


def get_wave_data(path,day,hour):
    with xr.open_dataset(path) as ds:
        year = path[-9:-5]
        month = path[-5:-3]
        target_time = pd.Timestamp(f"{year}-{month}-{day:02d} {hour:02d}:00")
        nearest_ds = ds.sel(time=target_time, method='nearest').load()
    return nearest_ds
    




