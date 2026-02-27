from brping import PingParser

def extract_depth_series(logfile):
    """
    Extract depth + confidence from Ping Viewer binary log.
    Returns list of dicts: [{depth, confidence}, ...]
    """

    parser = PingParser()
    samples = []

    with open(logfile, "rb") as f:
        data = f.read()

    for b in data:
        msg = parser.parse_byte(b)

        if msg and hasattr(msg, "distance_mm"):
            samples.append({
                "depth": msg.distance_mm / 1000.0,   # meters
                "confidence": int(msg.confidence)
            })

    if not samples:
        raise RuntimeError("No sonar samples decoded from log")

    print(f"Loaded {len(samples)} sonar samples")

    return samples
