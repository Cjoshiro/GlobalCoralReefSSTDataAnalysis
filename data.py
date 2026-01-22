from netCDF4 import Dataset
import numpy as np

# Open netCDF file
rootgrp = Dataset("/Users/codyoshiro/Desktop/CoralReef/raw_data/cortadv6_FilledSST.nc", "r", format="NETCDF4")

# Inspect Dimensions
print(rootgrp.dimensions)

# Inspect Variables, will use for data visualization
print(rootgrp.variables)





