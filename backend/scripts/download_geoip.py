"""Download a DB-IP City Lite MMDB at image build time, never per visitor."""
import gzip
import os
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

import maxminddb

destination = Path(os.environ.get("GEOIP_DATABASE", "/opt/bettor/geoip.mmdb"))
destination.parent.mkdir(parents=True, exist_ok=True)
temporary = destination.with_suffix(".tmp")
compressed = destination.with_suffix(".gz")
today = date.today()
previous_month = today.replace(day=1) - timedelta(days=1)
for month in (today.strftime("%Y-%m"), previous_month.strftime("%Y-%m")):
    try:
        url = f"https://download.db-ip.com/free/dbip-city-lite-{month}.mmdb.gz"
        subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--location",
            "--retry", "1", "--connect-timeout", "10", "--max-time", "120",
            "--output", str(compressed), url,
        ], check=True)
        with gzip.open(compressed, "rb") as source, temporary.open("wb") as target:
            shutil.copyfileobj(source, target)
        compressed.unlink()
        with maxminddb.open_database(str(temporary)) as reader:
            if not reader.get("8.8.8.8"):
                raise ValueError("GeoIP database validation failed")
        temporary.replace(destination)
        print(f"DB-IP City Lite {month} installed (CC BY 4.0)")
        break
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        temporary.unlink(missing_ok=True)
        compressed.unlink(missing_ok=True)
        print(f"DB-IP City Lite {month} unavailable: {type(exc).__name__}")
else:
    raise RuntimeError("Unable to install a valid DB-IP City Lite database")
