import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
import contextily as ctx
import numpy as np
import schanta_tools as sch
from shapely.geometry import LineString
from matplotlib.cm import ScalarMappable
import pandas as pd
from matplotlib.colors import Normalize
from scipy.interpolate import griddata

#%% ORIGIN AND PIER
def get_FRF_origin(ax=None):
    '''
    Get a geodataframe of the point location of the FRF database in WebMercator.
    If `ax` is provided, plot it as well

    '''
    # In state-plane system
    easting,northing = 901951.680, 274093.156
    
    
    # In state-plane
    gdf_o_st = gpd.GeoDataFrame({'geometry': 
                                  [Point(easting, northing)]}, crs="EPSG:32119")
    
    # Convert to web mercator
    gdf_o_st = gdf_o_st.to_crs(epsg=3857)
    
    if ax:
        gdf_o_st.plot(ax=ax, color='fuchsia', markersize=100, label='FRF Origin')
        ax.legend()
        return gdf_o_st
    else:
    
        return gdf_o_st
    
def get_FRF_pier(ax=None):
    longshore_x = np.linspace(80,600,100)
    longshore_y = 515*np.ones(100)
    coord_axis = sch.make_FRF_line_xy(longshore_x,longshore_y)
    
    if ax:
        coord_axis.plot(ax=ax, color='Yellow',lw=4,markersize=100,zorder=100,label='Pier')
        ax.legend()
        return coord_axis
    else:
        return coord_axis

#%% CONTOUR MAPPING

def map_bathy_contours(ds,show_pier=True,show_origin=True):
    # Assert that only one survey is here
    assert(len(np.unique(ds.surveyNumber.values)) == 1),"Only one survey can be plotted at a time"
    
    # Set up the figure
    fig, ax = plt.subplots(figsize=(10, 10),dpi=350)
    if show_pier:
        get_FRF_pier(ax=ax)
    if show_origin:
        get_FRF_origin(ax=ax)
        
    
    # Get the relevant things to plot
    x = ds['northing'].values
    y = ds['easting'].values
    z = ds['elevation'].values  

    # Create a meshgrid in (northing,easting)
    xi = np.linspace(x.min(), x.max(), 300)
    yi = np.linspace(y.min(), y.max(), 300)
    xi, yi = np.meshgrid(xi, yi)

    # Interpolate elevation values on the grid
    zi = griddata((x, y), z, (xi, yi), method='linear')  
    
    
    # Create contour line objects- note that we just want the objects, not the
    # actual plot, so we immediately close it.
    fig2,ax2=plt.subplots()
    contours = ax2.contour(xi, yi, zi, levels=20)
    plt.close(fig2)
    
    # Color mapping
    cmap = plt.get_cmap('RdYlBu')
    norm = Normalize(vmin=min(contours.levels), vmax=max(contours.levels))

    """
    The structure here is a bit confusing: `foo = contours.allsegs` returns a list 
    of lists. Each list in `foo` corresponds to a level of the plot. So foo[i] 
    is a list of all segments at level i. Each segment itself is a [M,2] numpy 
    array. So the task is effectively to extract of these segments and associate
    it with the correct level.
    
    
    Each list in `.allseg` contains several (X,2) numpy arrays, which is essentially
    a list of (x,y) points. 
    """
    
    
    
    # Loop through each level/segment
    for seg,level in zip(contours.allsegs,contours.levels):
        for seg_ in seg:
            # Get northing and easting
            easting = seg_[:,1]
            northing = seg_[:,0]
            
            # Form a line from then
            line2 = LineString(zip(northing, easting))
            
            # Make a geodataframe and plot
            gdf_line = gpd.GeoDataFrame(geometry=[line2], crs="EPSG:32119")
            gdf_line = gdf_line.to_crs(epsg=3857)
            color = cmap(norm(level))
            gdf_line.plot(ax=ax, color=color,lw=2,markersize=100)
         
    # Add the survey lines
    lines_given = []
    for pr in np.unique(ds.profileNumber.values):
        dsp = ds.where(ds.profileNumber == pr,drop=True)
        gdf_line_given = sch.make_FRF_line_sp(dsp)
        lines_given.append(gdf_line_given)
        
    for line in lines_given:
        line.plot(ax=ax, color='black',lw=1.5,ls='--',markersize=100)
        
    # Add the colorbar
    sm = ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])  # dummy array, needed for colorbar
    cbar = plt.colorbar(sm, ax=ax, shrink=0.6)
    cbar.set_label("Depth (m) [NAVD88]")

    # Add the basemap
    ctx.add_basemap(ax, source=ctx.providers.Esri.WorldImagery)
    
    
        
    # Formatting
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(loc='lower right',framealpha=1,facecolor='darkgrey')
    rounded_time = pd.to_datetime(ds.time.values[0])
    ax.set_title(f'Bathymetry at Duck, North Carolina {rounded_time.strftime("%Y-%m-%d")}')
    fig.tight_layout()
    
    return fig,ax



