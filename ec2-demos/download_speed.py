# Time downloading one month of NYC taxi data (~470 MB). Run it on the laptop and on the EC2 host
# with `uv run python download_speed.py` and compare. The file is served from S3 via CloudFront.

import socket
import tempfile
import time
from urllib.request import urlopen

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2009-01.parquet"
CHUNK_BYTES = 8 * 1024 * 1024

print(f"Downloading {URL}\non {socket.gethostname()}")

start = time.perf_counter()
downloaded = 0
with urlopen(URL) as response, tempfile.TemporaryFile() as out:
    total = int(response.headers["Content-Length"])
    while chunk := response.read(CHUNK_BYTES):
        out.write(chunk)
        downloaded += len(chunk)
        print(f"\r{100 * downloaded / total:5.1f}%", end="", flush=True)
elapsed = time.perf_counter() - start

print(f"\n{downloaded / 1e6:.0f} MB in {elapsed:.1f} s ({downloaded / 1e6 / elapsed:.0f} MB/s)")
