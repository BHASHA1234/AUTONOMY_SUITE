import csv

def load_gps_csv(filename):
    """
    Reads GPS CSV and returns:
    [
      { "t": seconds, "lat": deg, "lon": deg }
    ]
    """
    gps = []

    with open(filename, newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            gps.append({
                "t": float(r["TimeUS"]) * 1e-6,
                "lat": float(r["Latitude_deg"]),
                "lon": float(r["Longitude_deg"])
            })

    return gps