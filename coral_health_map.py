from netCDF4 import Dataset
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from utlis import convert_to_celsius, get_date_from_time_index, classify_coral_health_anomaly

# Coral reef health thresholds (°C)
OPTIMAL_MIN = 23
OPTIMAL_MAX = 29
STRESS_THRESHOLD = 30
SEVERE_STRESS = 31
BLEACHING_THRESHOLD = 32

print("Loading SST data for coral reef health analysis...")

# Open netCDF file
nc_file = Dataset("/Users/codyoshiro/Desktop/CoralReef/raw_data/cortadv6_FilledSST.nc", "r", format="NETCDF4")

# Extract variables
lat = nc_file.variables['lat'][:]
lon = nc_file.variables['lon'][:]
time = nc_file.variables['time'][:]
sst_data = nc_file.variables['FilledSST']
sst_mean_raw = nc_file.variables['FilledSSTmean'][:]
print(f"Dataset: {len(time)} time steps from 1982-2017")
print(f"Spatial resolution: {len(lat)} x {len(lon)} pixels")
print("Using anomaly-based methodology: comparing current SST to historical mean")

# Downsample for manageable DataFrame size
# Smaller downsampling = more points = smoother appearance
downsample = 20
lat_idx = np.arange(0, len(lat), downsample)
lon_idx = np.arange(0, len(lon), downsample)

lat_grid, lon_grid = np.meshgrid(lat[lat_idx], lon[lon_idx], indexing='ij')

# Load multiple time steps
time_steps = [0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, -1]
dfs = []

print(f"Loading {len(time_steps)} time steps...")

# Convert baseline mean to Celsius
sst_mean_celsius = convert_to_celsius(sst_mean_raw)
sst_mean_grid = sst_mean_celsius[lat_idx, :][:, lon_idx]

for i, time_idx in enumerate(time_steps):
    sst_single = sst_data[time_idx, :, :]
    sst_celsius = convert_to_celsius(sst_single)
    sst_grid = sst_celsius[lat_idx, :][:, lon_idx]
    
    # Classify coral health using anomaly-based method (compare to mean)
    health_grid = classify_coral_health_anomaly(sst_grid, sst_mean_grid)
    
    date = get_date_from_time_index(time, time_idx)
    
    temp_df = pd.DataFrame({
        'lat': lat_grid.flatten(),
        'lon': lon_grid.flatten(),
        'sst': sst_grid.flatten(),
        'health': health_grid.flatten(),
        'date': date.strftime('%Y-%m-%d')
    })
    
    # Remove masked/invalid values
    temp_df = temp_df[temp_df['sst'] > -10]
    
    # Add health category labels (anomaly-based)
    health_labels = {
        0: 'Too Cold (>5°C below mean)',
        1: 'Cool (2-5°C below mean)',
        2: 'Optimal (within ±1°C of mean)',
        3: 'Warm (+1-2°C above mean)',
        4: 'Stress (+2-3°C - Bleaching)',
        5: 'Severe (+3-4°C)',
        6: 'Critical (>4°C above mean)'
    }
    temp_df['health_label'] = temp_df['health'].map(health_labels)
    
    dfs.append(temp_df)
    
    if (i + 1) % 5 == 0:
        print(f"  Loaded {i + 1}/{len(time_steps)} time steps...")

df_time = pd.concat(dfs, ignore_index=True)

print(f"\nDataFrame created with {len(df_time)} data points")
print(f"Health distribution:")
print(df_time['health_label'].value_counts().sort_index())

# Create custom color scale for coral health
# Green = healthy, Yellow = warm, Orange/Red = stress/danger
coral_health_colors = [
    [0.0, '#2E4057'],   # Too cold (dark blue)
    [0.14, '#4A90E2'],  # Cool (light blue)
    [0.28, '#50C878'],  # Optimal (green)
    [0.42, '#FFD700'],  # Warm (yellow)
    [0.57, '#FF8C00'],  # Stress (orange)
    [0.71, '#FF4500'],  # Severe (red-orange)
    [1.0, '#8B0000']    # Bleaching (dark red)
]

# Create animated coral health map with dense scatter points
fig = px.scatter_mapbox(df_time, 
                        lat='lat', 
                        lon='lon', 
                        color='health',
                        animation_frame='date',
                        color_continuous_scale=coral_health_colors,
                        range_color=(0, 6),
                        title='Coral Reef Health Risk Map Over Time',
                        labels={'health': 'Coral Health Status'},
                        mapbox_style='open-street-map',
                        zoom=1,
                        center=dict(lat=0, lon=0),
                        hover_data={'sst': ':.1f', 'health_label': True})

# Adjust point size and opacity for better coverage
fig.update_traces(marker=dict(size=8, opacity=0.7))

# Update colorbar to show health categories (anomaly-based)
fig.update_coloraxes(
    colorbar=dict(
        title="Coral Health (vs. Historical Mean)",
        tickvals=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5],
        ticktext=['Too Cold', 'Cool', 'OPTIMAL', 'Warm', 'BLEACHING', 'SEVERE', 'CRITICAL']
    )
)

print("\nOpening interactive coral health map...")
print("Now comparing to historical MEAN (not maximum)")
print("Green = Optimal | Yellow = Warm (+1-2°C) | Orange/Red = Bleaching Risk (+2°C+)")
fig.show()

nc_file.close()
