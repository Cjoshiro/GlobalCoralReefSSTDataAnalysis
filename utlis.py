import numpy as np
from datetime import datetime, timedelta

def convert_to_celsius(data_raw):
    # netCDF4 automatically applies scale_factor and add_offset
    # data_raw is already in Kelvin, just subtract 273.15
    data_celsius = data_raw - 273.15
    # Mask invalid values (land/missing data will be very negative)
    data_celsius = np.ma.masked_less(data_celsius, -10)
    return data_celsius

def get_date_from_time_index(time_array, time_idx):
    """Convert time index to readable date"""
    base_date = datetime(1981, 12, 31)
    days_since = time_array[time_idx]
    date = base_date + timedelta(days=int(days_since))
    return date

def classify_coral_health_anomaly(sst_current, sst_mean_baseline):
    """
    Classify coral health based on temperature anomaly from historical mean.
    Based on NOAA methodology: bleaching occurs when SST exceeds climatological mean by ~1-2°C.
    
    Parameters:
    -----------
    sst_current : array
        Current SST in Celsius
    sst_mean_baseline : array
        Historical mean SST (climatological baseline) in Celsius
    
    Returns:
    --------
    health : array
        Health classification (0-6)
    """
    # Calculate anomaly (how much warmer/cooler than historical mean)
    anomaly = sst_current - sst_mean_baseline
    
    health = np.zeros_like(sst_current)
    
    # Too cold (more than 5°C below mean - unlikely in ocean)
    health[anomaly < -5] = 0
    # Cool (2-5°C below mean)
    health[(anomaly >= -5) & (anomaly < -2)] = 1
    # Optimal (within ±1°C of mean)
    health[(anomaly >= -2) & (anomaly < 1.0)] = 2
    # Warm (1-2°C above mean - approaching stress)
    health[(anomaly >= 1.0) & (anomaly < 2.0)] = 3
    # Stress (2-3°C above mean - bleaching begins)
    health[(anomaly >= 2.0) & (anomaly < 3.0)] = 4
    # Severe stress (3-4°C above mean)
    health[(anomaly >= 3.0) & (anomaly < 4.0)] = 5
    # Critical bleaching (>4°C above mean)
    health[anomaly >= 4.0] = 6
    
    return health