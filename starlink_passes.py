import polars
import copy

from datetime import datetime, timedelta
from pathlib import Path
from skyfield.api import load, wgs84, EarthSatellite


# TLE_PATH      = Path("data/starlink.tle")
# TLE_PATH      = Path("data/starlink_subset.tle")
TLE_PATH      = Path("data/starlink_dtc.tle")

# malrose
LATITUDE      = -37.6796
LONGITUDE     = 175.5886
ALTITUDE      = 0

# somewhere in america
# LATITUDE      = 41.1236
# LONGITUDE     = -103.2244
# ALTITUDE      = 1321

# LATITUDE      = 47.6581
# LONGITUDE     = -118.7510
# ALTITUDE      = 662

LOOK_AHEAD    = 48
ELEVATION_MIN = 25

timescale = load.timescale()
observer = wgs84.latlon(LATITUDE, LONGITUDE, ALTITUDE)

t_start = timescale.now()
t_stop = t_start + timedelta(hours=LOOK_AHEAD)

print(f"Time Start: {t_start.utc_datetime()}")
print(f"Time Stop:  {t_stop.utc_datetime()}")

satellites = []
with open(TLE_PATH) as tle_file:
    lines = tle_file.readlines()
for i in range(0, len(lines), 3):
    name, l1, l2 = lines[i].strip(), lines[i+1], lines[i+2]
    satellites.append(EarthSatellite(l1, l2, name, timescale))

# satellite_dataframe = polars.DataFrame(satellites)
# print(satellite_dataframe)

passes = []
for satellite in satellites:
    satellite_observer_difference = satellite - observer

    # find_events returns an array of times and and array events
    # the events are an integer representing either:
    # 0 - satellite rose above altitude_degrees
    # 1 - satellite culminated and started to descend again
    # 2 - satellite fell below altitude_degrees
    t, events = satellite.find_events(observer, t_start, t_stop, altitude_degrees=ELEVATION_MIN)

    current_pass = {}
    for ti, code in zip(t, events):
        if code == 0:
            current_pass["name"] = satellite.name
            current_pass["aos_utc"] = ti.utc_datetime()
        if code == 1 and "aos_utc" in current_pass:
            current_pass["cul_utc"] = ti.utc_datetime()
            topocentric = satellite_observer_difference.at(ti)
            altitude, azimuth, distance = topocentric.altaz()
            current_pass["max_elevation"] = round(altitude.degrees, 1)
        if code == 2 and "aos_utc" in current_pass:
            current_pass["los_utc"] = ti.utc_datetime()
            current_pass["duration"] = current_pass["los_utc"] - current_pass["aos_utc"]
            passes.append(copy.deepcopy(current_pass))
            current_pass.clear()

passes_dataframe = polars.DataFrame(passes)
passes_dataframe = passes_dataframe.sort("aos_utc")
print(passes_dataframe)

import matplotlib.pyplot
import matplotlib.dates
import matplotlib.colors

from matplotlib import colormaps

#--------------------------------------------------------------------------------------------------

# Unique satellites for y-axis positioning
unique_satellites  = passes_dataframe["name"].unique(maintain_order=True).to_list()
satellite_to_y = {satellite: i for i, satellite in enumerate(unique_satellites)}

# Normalize elevation to colormap
elevation_normalize = matplotlib.colors.Normalize(vmin=0, vmax=90)
elevation_colormap = colormaps.get_cmap('RdYlGn')

fig, ax = matplotlib.pyplot.subplots(figsize=(12,6))

for row in passes_dataframe.iter_rows(named=True):
    y = satellite_to_y[row["name"]]
    begin = row["aos_utc"]
    end = row["los_utc"]
    max_elevation = row["max_elevation"]
    color = elevation_colormap(elevation_normalize(max_elevation))

    ax.hlines(y, xmin=begin, xmax=end, color=color, linewidth=4)

# ax.set_yticks(list(satellite_to_y.values()))
# ax.set_yticklabels(list(satellite_to_y.keys()))

ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%H:%M"))
fig.autofmt_xdate()

ax.set_xlabel("UTC Time")
ax.set_ylabel("Satellite")
ax.set_title("Satellite Pass Timeline with Elevation Coloring")

matplotlib.pyplot.grid(True)
matplotlib.pyplot.tight_layout()

elevation_scalar_mappapble = matplotlib.pyplot.cm.ScalarMappable(cmap=elevation_colormap, norm=elevation_normalize)
elevation_scalar_mappapble.set_array([])
elevation_colorbar = matplotlib.pyplot.colorbar(elevation_scalar_mappapble, ax=ax)
elevation_colorbar.set_label("Max Elevation (°)")

#--------------------------------------------------------------------------------------------------

# fig, ax = matplotlib.pyplot.subplots(figsize=(12, 6))

# for row in passes_dataframe.iter_rows(named=True):
#     ax.barh(y = 0, 
#             left = row['aos_utc'], 
#             width = (row['duration']),
#             height = 0.3,
#             align= 'center',
#             alpha= 0.6,
#             label = row['name'])
    
# ax.xaxis_date()
# ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%H:%M"))
# matplotlib.pyplot.xlabel("UTC Time")
# matplotlib.pyplot.title(f"Starlink Pass Timeline ({LATITUDE}, {LONGITUDE})")
# matplotlib.pyplot.yticks([])
# matplotlib.pyplot.tight_layout()

#--------------------------------------------------------------------------------------------------

# start_time = passes_dataframe["aos_utc"].min()
# end_time = passes_dataframe["los_utc"].max()
# time_step = timedelta(seconds=15)

# time_bins = []
# current = start_time
# while current <= end_time:
#     time_bins.append(current)
#     current += time_step

# counts = []
# for t in time_bins:
#     visible = ((passes_dataframe["aos_utc"] <= t) & (passes_dataframe["los_utc"] >= t)).sum()
#     counts.append(visible)

# matplotlib.pyplot.figure(figsize=(12, 4))
# matplotlib.pyplot.plot(time_bins, counts, drawstyle='steps-post', color='blue')
# matplotlib.pyplot.fill_between(time_bins, counts, step='post', alpha=0.2, color='blue')
# matplotlib.pyplot.title("Satellite Coverage Over Time")
# matplotlib.pyplot.xlabel("UTC Time")
# matplotlib.pyplot.ylabel("Satellites Visible")
# matplotlib.pyplot.grid(True)
# matplotlib.pyplot.tight_layout()
# matplotlib.pyplot.gcf().autofmt_xdate()

#--------------------------------------------------------------------------------------------------

# start_time = passes_dataframe["aos_utc"].min()
# end_time = passes_dataframe["los_utc"].max()

# time_bins = polars.datetime_range(
#     start = start_time,
#     end = end_time,
#     interval = timedelta(seconds=15),
#     eager = True,
#     time_unit = "us"
# )

# def count_visible(timestamps, aos_list, los_list):
#     counts = []
#     for t in timestamps:
#         visible = ((aos_list <= t) & (los_list >= t)).sum()
#         counts.append(visible)
#     return counts

# counts = count_visible(time_bins, passes_dataframe["aos_utc"], passes_dataframe["los_utc"])

# colors = []
# for count in counts:
#     if count == 0:
#         colors.append("red")
#     elif count == 1:
#         colors.append("orange")
#     elif count <= 3:
#         colors.append("yellow")
#     else:
#         colors.append("green")

# fig, ax = matplotlib.pyplot.subplots(figsize=(12, 4))
# for i in range(len(time_bins) - 1):
#     ax.bar(
#         time_bins[i],
#         counts[i],
#         width=(time_bins[i + 1] - time_bins[i]),
#         align="edge",
#         color=colors[i],
#     )

# ax.set_title("Satellite Coverage Over Time")
# ax.set_xlabel("UTC Time")
# ax.set_ylabel("Satellites Overhead")
# ax.grid(True)
# fig.autofmt_xdate()
# matplotlib.pyplot.tight_layout() 

#--------------------------------------------------------------------------------------------------

output_path = Path("starlink_passes.png")
matplotlib.pyplot.savefig(output_path, dpi=200)
print(f"Saved plot to {output_path.resolve()}")
matplotlib.pyplot.close(fig)
