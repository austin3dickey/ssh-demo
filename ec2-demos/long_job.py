# Run this in the Console on the EC2 host, then disconnect (close the window or turn off wifi).
# Reconnect a few minutes later: the job is still running and the batch count has kept climbing.

import random
import socket
import time
from datetime import datetime

BATCHES = 600
SAMPLES_PER_BATCH = 200_000
SECONDS_BETWEEN_BATCHES = 1

print(f"Estimating pi on {socket.gethostname()}, started {datetime.now():%H:%M:%S}")

estimates = []
inside = 0
total = 0
for batch in range(1, BATCHES + 1):
    for _ in range(SAMPLES_PER_BATCH):
        x = random.random()
        y = random.random()
        if x * x + y * y <= 1:
            inside += 1
    total += SAMPLES_PER_BATCH
    estimates.append(4 * inside / total)
    print(f"{datetime.now():%H:%M:%S}  batch {batch}/{BATCHES}  pi ~ {estimates[-1]:.6f}")
    time.sleep(SECONDS_BETWEEN_BATCHES)

print(f"Finished {datetime.now():%H:%M:%S}")
