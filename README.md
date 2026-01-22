# CoralReef 🪸🌊

Interactive visualization tool for analyzing sea surface temperature (SST) data and coral reef health risk assessment using satellite oceanographic data.

## Overview

This project processes and visualizes global sea surface temperature data from NOAA's CoralTemp dataset to identify coral bleaching risks. It uses anomaly-based methodology to compare current ocean temperatures against historical baselines, helping researchers and conservationists monitor coral reef health worldwide.

## Features

- **Animated SST Heatmaps**: Interactive time-series visualization of global sea surface temperatures from 1982-2017
- **Coral Health Risk Assessment**: Anomaly-based classification system that identifies bleaching risk zones by comparing current temperatures to historical means
- **Interactive Maps**: Plotly-powered visualizations with zoom, pan, and hover capabilities
- **NOAA Methodology**: Implements established coral bleaching thresholds (bleaching occurs at +1-2°C above climatological mean)

## Project Structure

```
CoralReef/
├── sst_heatmap.py          # Animated SST visualization over time
├── coral_health_map.py     # Coral health risk assessment with 7-level classification
├── data.py                 # NetCDF data inspection utilities
├── utlis.py                # Helper functions for temperature conversion and health classification
└── raw_data/
    └── cortadv6_FilledSST.nc  # NOAA CoralTemp satellite data
```

## Health Classification System

The coral health assessment uses a 7-level anomaly-based classification:

- **Too Cold**: >5°C below historical mean
- **Cool**: 2-5°C below mean
- **Optimal**: Within ±1°C of mean (healthy range)
- **Warm**: +1-2°C above mean (approaching stress)
- **Stress**: +2-3°C above mean (bleaching begins)
- **Severe**: +3-4°C above mean
- **Critical**: >4°C above mean (severe bleaching)

## Requirements

- Python 3.x
- netCDF4
- numpy
- pandas
- matplotlib
- plotly

## Usage

```bash
# View animated SST heatmap
python sst_heatmap.py

# View coral health risk assessment
python coral_health_map.py

# Inspect raw data structure
python data.py
```

## Working with NetCDF Files

This project uses **NetCDF (Network Common Data Form)** files, a self-describing, machine-independent data format commonly used for scientific datasets, especially in climate and oceanographic research.

### What are NetCDF files?

NetCDF files (`.nc`) are designed to store large multidimensional arrays (like temperature data across latitude, longitude, and time) along with metadata describing the data. They're the standard format for distributing satellite and climate data.

### Key features of the implementation:

- **Data extraction**: Uses the `netCDF4` Python library to read multidimensional arrays (lat, lon, time, SST)
- **Metadata handling**: Automatically applies scale factors and offsets to convert raw integer values to actual temperatures
- **Efficient processing**: Handles large datasets (1800+ time steps, high spatial resolution) through downsampling
- **Masked arrays**: Properly handles missing data and land masks using NumPy masked arrays
- **Time conversion**: Converts NetCDF time format (days since 1981-12-31) to readable dates

### Data structure:
```python
# Variables in cortadv6_FilledSST.nc:
- FilledSST: 3D array (time, lat, lon) - daily SST measurements
- FilledSSTmean: 2D array (lat, lon) - historical mean baseline
- lat, lon: Coordinate arrays
- time: Days since base date (1981-12-31)
```

## Data Source

Uses NOAA Coral Reef Watch's CoralTemp v6 dataset, which provides daily 5km resolution sea surface temperature measurements derived from satellite observations.

**Note**: The raw NetCDF data file (~1-2 GB) is not included in this repository. Download it from [NOAA Coral Reef Watch](https://coralreefwatch.noaa.gov/product/5km/index_5km_sst.php) and place it in the `raw_data/` directory.

## Visualization Output

Both scripts generate interactive HTML visualizations that open in your default web browser, allowing you to:
- Animate through time periods
- Zoom into specific reef regions
- Hover over points to see exact temperature and health status
- Export visualizations as static images

<img width="1434" height="842" alt="image" src="https://github.com/user-attachments/assets/ed086e71-e929-4958-a086-2cfa274695eb" />

---

*Built for ocean conservation and coral reef monitoring* 🌊
