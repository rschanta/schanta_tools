import xarray as xr
import numpy as np
import pandas as pd
import re
import os

'''
Tools to "peek" inside FRF data files, displaying helpful outputs to the
console and returning as dataframes.

'''


#%% SURVEY LINE TOOLS
def get_list_profiles_survey(path):
    '''
    See the unique profiles and surveys within a .nc file from Duck
    '''
    
    
    # Open dataset
    print(f'Searching contents of {os.path.basename(path)}')
    ds = xr.open_dataset(path)
    
    # Get just the profile number and survey number
    ds = ds[['profileNumber', 'surveyNumber', 'elevation']]  
    # Extract profile and survey number
    pN = ds['profileNumber'].values.flatten()
    sN = ds['surveyNumber'].values.flatten()
    
    # Get unique combinations of survey/profile numbers
    unique_surveys = list(set(sN))
    unique_profiles = list(set(pN))

    
    # Get the date using regex, convert to pandas datetime
    match = re.search(r'_(\d{8})\.nc$', path)
    date_str = match.group(1)  
    date = pd.to_datetime(date_str, format='%Y%m%d')  # Timestamp object
    
    listdict = []
    for surv in unique_surveys:
        # Get this specific survey
        print(f'Survey Number: {surv}')
        ds_ = ds.where((ds.surveyNumber == surv),drop=True)
        
        # Get unique profiles
        pN = ds_['profileNumber'].values.flatten()
        unique_profiles = np.sort(list(set(pN)))
        
        for prof in unique_profiles:
            ds__ = ds_.where((ds.profileNumber == prof),drop=True)
            # Find offshore and onshore depths
            offshore = min(ds__['elevation'].values)
            onshore = max(ds__['elevation'].values)
            # Print
            print(f'\tProfile: {prof:4.0f} | Offshore: {offshore:6.2f} | Onshore: {onshore:5.2f}')
            # Append to list
            listdict.append({'profile': prof, 
                             'survey': surv,
                             'offshore_depth': offshore,
                             'onshore_height': onshore,
                             'date': date})

    df = pd.DataFrame(listdict)
    
    return df



#%% 8-m WAVE ARRAY TOOLS
def summarize_wave_file(path,day=None):
    ds = xr.open_dataset(path)
    

    year = np.unique(ds.time.dt.year)[0]
    month = np.unique(ds.time.dt.month)[0]
    unique_days = np.unique(ds.time.dt.day)
    
    if day is None:
        print(f'Year: {year}, Month: {month}')
        print('\tDay|Hours|H_s range|T_s range |MeanDir range |MeanDir@PeakFr|PeakDir@PeakFr|')
        print('='*80)
        for day in unique_days:
            fee = ds.where(ds.time.dt.day == day , drop=True)
            # Get number of hours in the dataset
            hours = len(fee.time.values)
            # Range of significant wave heights
            Hmin, Hmax = min(fee.waveHs.values), max(fee.waveHs.values)
            # Range of wave periods
            Tmin, Tmax = min(fee.waveTp.values), max(fee.waveTp.values)
            # Range of mean directions
            Dirmin, Dirmax = min(fee.waveMeanDirection.values), max(fee.waveMeanDirection.values)
            # Range of mean directions at peak
            Dirminp, Dirmaxp = min(fee.waveMeanDirectionPeakFrequency.values), max(fee.waveMeanDirectionPeakFrequency.values)
            # Range of peak directions at peak frequency
            Dirminf, Dirmaxf = min(fee.wavePeakDirectionPeakFrequency.values), max(fee.wavePeakDirectionPeakFrequency.values)
            
            
            print(f'\t{day:2.0f} | {hours:2.0f}  |{Hmin:3.2f}-{Hmax:3.2f}|{Tmin:4.1f} -{Tmax:4.1f}|{Dirmin:5.1f} - {Dirmax:5.1f} |{Dirminp:5.1f} - {Dirmaxp:5.1f} |{Dirminf:5.1f} - {Dirmaxf:5.1f} |')

    else:
        print(f'Year: {year}, Month: {month}, Day: {day}')
        print('\tHour | H_s  |  T_s  |   θm   |θm @ fp |θp @ fp |')
        print('='*80)
        
        day_ds = ds.where(ds.time.dt.day == day , drop=True)
        for time in day_ds.time.values:
            hour_ds = day_ds.where(day_ds.time == time , drop=True)
            
            # ROUNDED TIME
            ts = hour_ds.time.values[0]
            ts = pd.to_datetime(ts).round('h')
            ts = ts.strftime('%H:%M')
            
            # Wave period
            T = hour_ds.waveTp.values[0]
            # Significant Wave Height
            H =  hour_ds.waveHs.values[0] 
            # Mean Direction
            MD = hour_ds.waveMeanDirection.values[0] 
            # Mean Direction at Peak Frequency
            MDF = hour_ds.waveMeanDirectionPeakFrequency.values[0] 
            # Peak Direction at Peak Frequency
            PDF = hour_ds.wavePeakDirectionPeakFrequency.values[0] 
            
            print(f'\t{ts}| {H:4.2f} | {T:5.2f} | {MD:6.2f} | {MDF:6.2f} | {PDF:6.2f} |')
            #print(f'{hour_ds.waveTp.values[0]}')
    return
