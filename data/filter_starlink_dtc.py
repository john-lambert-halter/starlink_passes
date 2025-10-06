starlink_tle_path = "data/starlink.tle"
starlink_dtc_tle_path = "data/starlink_dtc.tle"

with open(starlink_tle_path) as tle_file:
    lines = tle_file.readlines()

with open(starlink_dtc_tle_path, "w") as tle_file:
    for i in range(0, len(lines), 3):
        name, l1, l2 = lines[i], lines[i+1], lines[i+2]
        name = lines[i]
        if "[DTC]" in name:
            tle_file.writelines(lines[i:i+3])
