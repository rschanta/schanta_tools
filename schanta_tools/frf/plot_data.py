import schanta_tools as sch
import pandas as pd
import matplotlib.pyplot as plt
import xarray as xr
import numpy as np

'''
This file contains tools to PLOT relevant data from the FRF database as-is once
it is loaded in. This requires some knowledge of what's actually in the file.
The current functions are:
    
    - plot_survey_line: plot survey line data from a transect file, given the
        path, surveyNumber, and profileNumber
        
        
    - plot_spectra_rose: plot the polar coordinate directional spectra of the 
        8-meter array data
        
    - 

'''


#%% SURVEY LINE TOOLS
def plot_survey_line(path,
                     profileNumber = None,
                     surveyNumber = None):
    
    '''
    Take a beach profile (specified by a given profileNumber and surveyNumber)
    within a dataset and plot its 1D transect along the line. Marks out the 
    MWL as 0 and shows where an 8-m depth is reached.
    '''
    
    # Open dataset and load in just variables that we need
    ds = xr.open_dataset(path)
    ds = ds[['profileNumber','xFRF', 'surveyNumber', 'elevation','time']]  
    
    # Index out specific profile of interest
    dsx = ds.where((ds.profileNumber==profileNumber) 
                   & (ds.surveyNumber==surveyNumber) ,drop=True)
    
    # Get date
    date = ds['time'].values[0]
    date_str = pd.to_datetime(date).strftime('%Y-%m-%d') 
    
    # Get (x,z)
    x = dsx['xFRF'].values
    z = dsx['elevation'].values
    
    # Sort in x
    sort_idx = np.argsort(x)
    # Apply sorting to both arrays
    x = x[sort_idx]
    z = z[sort_idx]
    
    # Find coastline
    coast_i = np.argmin(np.abs(z))
    
    # Find wet region
    wet_x = x[coast_i:]
    wet_z = z[coast_i:]
    
    # Find 8-meter array position in x
    eight_m_i = np.argmin(np.abs(z+8))
    eight_m_x = x[eight_m_i]
    
    fig,ax = plt.subplots(dpi=120)
    ax.set_facecolor('white')
    
    # Plot beach
    ax.plot(x,z,color='goldenrod',zorder=4)
    # Fill in wet region
    ax.fill_between(wet_x, wet_z,
                    np.zeros(len(wet_z))
                    ,color='skyblue')
    # Fill in dry region
    ax.fill_between(x, z,
                    z[-1]*np.ones(len(z))
                    ,color='wheat')
    
    # Plot water line
    ax.plot(wet_x,np.zeros(len(wet_x)),color='blue')
    
    # Fix limits
    ax.set_xlim(min(x),max(x))
    ax.set_ylim(min(z),max(z))
    
    # 8-m reference line
    ax.axhline(-8,zorder=10,ls='--',color='grey',label='8-m array position')
    ax.axvline(eight_m_x,zorder=10,ls='--',color='grey')
    ax.set_xlabel('xFRF (position in Cross-Shore) (m)')
    ax.set_ylabel('z (from NAVD88) (m)')
    ax.legend(loc='lower left',facecolor='white',framealpha=1)
    ax.set_title(f'Profile #{profileNumber} from Survey {surveyNumber} on {date_str}')
    fig.tight_layout()
    
    return fig,ax


#%% 8-m wave array tools
def plot_spectra_rose(ds,threshold=10e-6):
    # Unpack spectra
    f = ds.waveFrequency.values
    theta = np.radians(ds.waveDirectionBins.values)
    E = ds.directionalWaveEnergyDensity.values


    # Wrap around 360 to complete the circle
    theta = np.append(theta,theta[0])
    E = np.hstack([E, E[:, [0]]])


    # Remove points below threshold
    E[E<threshold]=np.nan
    idx = np.where(~np.all(np.isnan(E), axis=1))[0]
    f = f[idx]
    E = E[idx,:]


    # Unpack important angles related to energy
    meanDir = np.radians(ds.waveMeanDirection.values)
    MeanDirPeakFr = np.radians(ds.waveMeanDirectionPeakFrequency.values)
    PeakDirPeakFr = np.radians(ds.wavePeakDirectionPeakFrequency.values)
    
    # Unpack cross-shore and shoreline angles
    CS = ds.cross_shore_angle
    shoreline_south = CS + 90
    shoreline_north = CS - 90
    
    
    # Create meshgrid
    THETA, F = np.meshgrid(theta,f)
    
    # Make plot
    fig,ax = plt.subplots(figsize=(8, 4),dpi=200,subplot_kw={'polar': True})
    
    # Main contour
    cf = ax.contourf(THETA, F, E, cmap='PuBu')

    # Add colorbar and control placement
    cbar = fig.colorbar(cf, ax=ax, orientation='vertical',shrink=0.7) #, pad=-0.5)
    cbar.set_label('Energy',fontsize=8)
    cbar.ax.tick_params(labelsize=8, size=3)  # font size and tick size
    cbar.ax.yaxis.set_ticks_position('left')
    cbar.ax.yaxis.set_label_position('left')
    # Formatting
    ax.set_theta_offset(np.radians(90)+np.radians(shoreline_north))
    ax.set_theta_direction(-1)
    ax.set_thetamin(shoreline_north)
    ax.set_thetamax(shoreline_south)
    
    # Important Angle Lines
    ax.axvline(meanDir,color='red',label='Mean Direction')
    ax.axvline(MeanDirPeakFr,color='green',label='Mean Direction \nPeak Frequency')
    ax.axvline(PeakDirPeakFr,color='purple',label='Peak Direction \nPeak Frequency')
    
    # Shoreline
    ax.axvline(np.radians(shoreline_south),color='black',lw=5)
    ax.axvline(np.radians(shoreline_north),color='black',lw=5)
    #ax.text(np.radians(45), 0.6, '$\\theta$ (angle from N)', ha='center', va='center', fontsize=12)
    ax.legend(loc='lower left',fontsize=6,bbox_to_anchor=(-0.1,0))
    dt = ds.time.values
    rounded = pd.to_datetime(dt).round('H')
    ax.set_title(f'Date: {rounded}')
    
    ax.text(
    x=0.075,          # x-position (left of y-axis)
    y=0.75,           # y-position in data or axis coords
    s='Frequency (Hz)', 
    transform=ax.transAxes,  # Use axes coords: (0,0) is bottom-left, (1,1) is top-right
    rotation='vertical',
    va='center',
    ha='center',
    fontsize=9
)
