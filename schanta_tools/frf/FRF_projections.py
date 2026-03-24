import numpy as np
import geopandas as gpd
from shapely.geometry import LineString
from shapely.geometry import Point

def convert_FRF_to_lat_long(xFRF,yFRF):
    '''
    Takes (xFRF,yFRF) coordinates  and converts to (lat,lon) pairs based
    on the 2019 manual released by FRF staff.
    '''
    
    
    m_degLat = 110963.357
    m_degLon = 89953.364
    grid_angle_deg = 18.1465
     
    origin_lon ,origin_lat  = -75.749685973,36.177597484
    
    
    theta = np.deg2rad(grid_angle_deg)
    dx =  xFRF * np.cos(theta) - yFRF * np.sin(theta)
    dy =  xFRF * np.sin(theta) + yFRF * np.cos(theta)
    
    # Step 2: Convert meters back to degrees
    dlon = dx / m_degLon
    dlat = dy / m_degLat
    
    # Step 3: Add to origin
    long = origin_lon + dlon
    lat = origin_lat + dlat
    
    return long,lat


def make_FRF_line_xy(xFRF,yFRF,projection=3857):
    '''
    Take xFRF and yFRF values and convert to the projection specified. 
    '''
    
    # Convert xFRF to yFRF
    longX,latX = convert_FRF_to_lat_long(xFRF,yFRF)
    
    # Create a single LineString geometry
    line = LineString(zip(longX, latX))
    
    # Wrap it in a GeoDataFrame
    gdf_line = gpd.GeoDataFrame(geometry=[line], crs="EPSG:6318")
    
    # Project to WebMercator
    gdf_line = gdf_line.to_crs(epsg=3857)
    
    return gdf_line

def make_FRF_points_xy(xFRF, yFRF, projection=3857):
    '''
    Take xFRF and yFRF values and convert to the projection specified.
    Return GeoDataFrame of points.
    '''
    # Convert to geographic coordinates (lon, lat)
    longX, latX = convert_FRF_to_lat_long(xFRF, yFRF)
    
    # Create Point geometries
    points = [Point(lon, lat) for lon, lat in zip(longX, latX)]
    
    # Create GeoDataFrame in FRF CRS
    gdf_points = gpd.GeoDataFrame(geometry=points, crs="EPSG:6318")
    
    # Project to desired output projection
    gdf_points = gdf_points.to_crs(epsg=projection)
    
    return gdf_points

def make_FRF_line_sp(ds,projection=3857): 
    '''
    Take the northing and easting from the xarray file directly and convert
    from NC state plan to the projection specified (Web Mercator: 3857)
    '''
    # Get the easting and northing
    easting = ds['easting'].values
    northing = ds['northing'].values
    
    # Create LineString geometry
    line = LineString(zip(northing, easting))
    
    # GeoDataFrame in NC State Plane (32119)
    gdf_line = gpd.GeoDataFrame(geometry=[line], crs="EPSG:32119")
    # Project to Web Mercator
    gdf_line = gdf_line.to_crs(epsg=projection)
    
    return gdf_line