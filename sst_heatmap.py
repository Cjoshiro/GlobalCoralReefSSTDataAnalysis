from netCDF4 import Dataset
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from datetime import datetime, timedelta
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utlis import convert_to_celsius, get_date_from_time_index

print("Loading SST data for coral reef health analysis...")

# Open netCDF file
nc_file = Dataset("/Users/codyoshiro/Desktop/CoralReef/raw_data/cortadv6_FilledSST.nc", "r", format="NETCDF4")

# Extract variables
lat = nc_file.variables['lat'][:]
lon = nc_file.variables['lon'][:]
time = nc_file.variables['time'][:]
sst_data = nc_file.variables['FilledSST']
sst_mean_raw = nc_file.variables['FilledSSTmean'][:]

# Get metadata, tells how to convert data to Celsius
# For example, temp stored in kelvin but as int16, so 300.59K becomes 30059 in netCDF4 file.
# add_offset = 273.15 - standard Kelvin to Celsius conversion
# scale_factor = 0.01 - standard int16 to float conversion
# fill_value = -11000 - standard missing data value (no measurements for that point)
add_offset = sst_data.add_offset
scale_factor = sst_data.scale_factor
fill_value = sst_data._FillValue

sst_celsius = convert_to_celsius(sst_mean_raw)

# Flatten the 2D arrays for DataFrame
# Downsample for manageable DataFrame size
# Smaller downsampling = more points = smoother appearance
downsample = 10
lat_idx = np.arange(0, len(lat), downsample)
lon_idx = np.arange(0, len(lon), downsample)

lat_grid, lon_grid = np.meshgrid(lat[lat_idx], lon[lon_idx], indexing='ij')
sst_grid = sst_celsius[lat_idx, :][:, lon_idx]

# Flatten to 1D for DataFrame
df = pd.DataFrame({
    'lat': lat_grid.flatten(),
    'lon': lon_grid.flatten(),
    'sst': sst_grid.flatten()
})

#Remove masked/invalid values
df = df[df['sst'] > -10].reset_index(drop=True)


# Load multiple time steps
time_steps = [0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, -1]
dfs = []

for time_idx in time_steps:
    sst_single = sst_data[time_idx, :, :]
    sst_celsius = convert_to_celsius(sst_single)
    sst_grid = sst_celsius[lat_idx, :][:, lon_idx]
    
    date = get_date_from_time_index(time, time_idx)
    
    temp_df = pd.DataFrame({
        'lat': lat_grid.flatten(),
        'lon': lon_grid.flatten(),
        'sst': sst_grid.flatten(),
        'date': date.strftime('%Y-%m-%d')
    })
    temp_df = temp_df[temp_df['sst'] > -10]
    dfs.append(temp_df)

df_time = pd.concat(dfs, ignore_index=True)

# Create animated plot with dense scatter points for gradient effect
# Using scatter_mapbox with dense points and high opacity for zoom-stable colors
fig = px.scatter_mapbox(df_time, 
                        lat='lat', 
                        lon='lon', 
                        color='sst',
                        animation_frame='date',
                        color_continuous_scale='RdYlBu_r',
                        range_color=(0, 35),
                        title='Sea Surface Temperature Over Time',
                        labels={'sst': 'Temperature (°C)'},
                        mapbox_style='open-street-map',
                        zoom=1,
                        center=dict(lat=0, lon=0))

# Adjust point size and opacity for better coverage
fig.update_traces(marker=dict(size=8, opacity=0.7))

fig.show()
