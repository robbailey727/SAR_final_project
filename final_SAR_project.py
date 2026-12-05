import numpy as np
from sarpy.io.phase_history.converter import open_phase_history

# Necessary Functions

def build_ENU_grid(chip_rows,chip_cols,chip_spacing):
    # Generate the east/west values and north/south values for a grid of pixels given
    # the number of rows, columns, and spacing between pixels (assumes uniform spacing)

    east_vals = chip_spacing * np.linspace(-(chip_cols-1)/2,(chip_cols-1)/2,chip_cols)
    print(east_vals)

    north_vals = chip_spacing * np.linspace(-(chip_rows-1)/2,(chip_rows-1)/2,chip_rows)
    print(north_vals)

    enu_grid = []

    for row_index in range(chip_rows):
        for col_index in range(chip_cols):
            enu_grid[row_index,col_index] = [east_vals[col_index], north_vals[row_index]]

    return[enu_grid]

def LLA_to_ECEF(lat_in_deg,lon_in_deg,alt_in_meters):
    # Translate LLA coordinates to ECEF coordinates (used on our target locations)
    # Assumes input in degrees (for latitude and longitude) and meters (for altitude)
    # Returns ECEF coordinates in meters

    a = 6378137.0
    f = 1.0 / 298.257223563
    b = a * (1.0 - f)
    e2 = 1.0 - (b / a) ** 2

    lat = np.deg2rad(lat_in_deg)
    lon = np.deg2rad(lon_in_deg)
    h0 = alt_in_meters

    sin_lat, cos_lat = np.sin(lat), np.cos(lat)
    sin_lon, cos_lon = np.sin(lon), np.cos(lon)

    # Build ECEF coordinates x0,y0,z0 of the given LLA point
    n_phi = a / np.sqrt(1.0 - e2 * sin_lat**2)
    x0 = (n_phi + h0) * cos_lat * cos_lon
    y0 = (n_phi + h0) * cos_lat * sin_lon
    z0 = ((b**2 / a**2) * n_phi + h0) * sin_lat

    # Build rotation matrix (to be used for ENU-to-ECEF transforms relative to this LLA point)
    r = np.array([
        [-sin_lon, -sin_lat * cos_lon, cos_lat * cos_lon],
        [cos_lon, -sin_lat * sin_lon, cos_lat * sin_lon],
        [0.0, cos_lat, sin_lat],
    ])

    return([np.array([x0,y0,z0]),r])

def ENU_to_ECEF(enu_vals,center,r):
    # Given a point's ENU coordinates relative to a center point, compute its ECEF coordinates

    e = enu_vals[0]
    n = enu_vals[1]
    u = 0

    x0 = center[0]
    y0 = center[1]
    z0 = center[2]

    ecef = np.array([x0, y0, z0]) + r @ np.array([e, n, u])
    
    return(ecef)


# Main Block of Code


feet_to_m = 0.3048

target_A_latitude = 40.1177206
target_A_longitude = -82.7137536
target_A_altitude = 1167 * feet_to_m

target_B_latitude = 40.1172344
target_B_longitude = -82.7026038
target_B_altitude = 1169 * feet_to_m


# Define scene center - are we looking at target A or target B?

# Read in Umbra Data

reader = open_phase_history('Final_Project_Data_Umbra/2023-11-19-15-11-27_UMBRA-04_CPHD.cphd')

print('reader type = {}'.format(type(reader)))  # see the explicit reader type

print('image size = {}'.format(reader.data_size))
print('image size as tuple = {}'.format(reader.get_data_size_as_tuple()))

# Note you can read in a "support block" but I don't think we need to
# support_test = reader.read_support_block()


pvp_keys = list(reader.cphd_meta.PVP.to_dict().keys())
print("Available PVP fields:", pvp_keys)

channel_index = 0
if "TxPos" in pvp_keys and "RcvPos" in pvp_keys:
    # CPHD 1.0 separates Transmit and Receive Aperture Reference Point (ARP) positions
    tx_coords = reader.read_pvp_variable("TxPos", index=channel_index)
    rcv_coords = reader.read_pvp_variable("RcvPos", index=channel_index)

    print("Transmit Antenna Coords (ECEF):", tx_coords.shape)
    print("Receive Antenna Coords (ECEF):", rcv_coords.shape)

    fx_1 = reader.read_pvp_variable("FX1", index=channel_index)
    fx_2 = reader.read_pvp_variable("FX2", index=channel_index)

    print("FX1:", fx_1.shape)
    print("FX2:", fx_2.shape)
    

for index in range(10):
    print ("Index ",index, ", TX Coordinates: ", tx_coords[index])

for index in range(10):
    print ("Index ",index, ", RX Coordinates: ", rcv_coords[index])


# Make pixel grid

chip_rows = 5 # Number of rows in the chip
chip_cols = 5 # Number of columns in the chip
chip_spacing = 0.25 # Spacing between pixels, in meters

test_grid = build_ENU_grid(chip_rows,chip_cols,chip_spacing)

print(test_grid)


[center_in_ECEF,rotation_matrix] = LLA_to_ECEF(target_A_latitude,target_A_longitude,target_A_altitude)


# make an array for pixel locations

# Great big loop to build image - Loop over each pixel
for row_index in range(chip_rows):

    for col_index in range(chip_cols):

        # Determine coordinates of the given pixel (ENU to ECEF transform)

        e = test_grid[row_index,col_index,0]
        n = test_grid[row_index,col_index,1]
        u = 0

        ecef = ENU_to_ECEF(np.array([e,n,u]),center_in_ECEF,rotation_matrix)

        print(ecef)
        



# Initialize empty array for image
image_chip = np.zeros([chip_rows,chip_cols],"complex64")

# feed the pixel array and the data array to a single backprojection function
# write backprojection function


# display image
