"""Konfigurasi bersama. Kedua server memakai modul ini agar logika & payload identik."""
import random
import sys

# Windows: tanpa ini, asyncio.sleep(30 ms) lebih lama daripada time.sleep(30 ms).
# Modul ini dipakai kedua server, jadi keduanya mendapat resolusi timer 1 ms yang sama.
if sys.platform == "win32":
    import ctypes
    ctypes.windll.winmm.timeBeginPeriod(1)

HOST = "127.0.0.1"
PORT = 5055
ENDPOINT = "/api/data"
SEED = 42
IO_DELAY_S = 0.030  # simulasi operasi I/O ringan (30 ms)

_rng = random.Random(SEED)
PAYLOAD = {
    "status": "ok",
    "items": [
        {"id": i, "nama": f"item-{i:03d}", "nilai": round(_rng.uniform(0, 100), 2)}
        for i in range(1, 21)
    ],
}