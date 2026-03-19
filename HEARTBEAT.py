import time
import os
import sys

log_file = "HEARTBEAT_LOG.txt"
print(f"HEARTBEAT STARTED. Writing to {log_file}...")

if os.path.exists(log_file):
    os.remove(log_file)

try:
    for i in range(1, 61):
        with open(log_file, "a") as f:
            f.write(f"Heartbeat {i} at {time.ctime()}\n")
        print(f"Pulse {i}...")
        time.sleep(1)
except Exception as e:
    with open("HEARTBEAT_ERROR.txt", "w") as f:
        f.write(str(e))
    print(f"FAILED: {e}")
