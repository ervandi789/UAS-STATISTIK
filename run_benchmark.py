import argparse
import csv
import json
import random
import socket
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import config
from collect_specs import write_specs

BASE = Path(__file__).resolve().parent
URL = f"http://{config.HOST}:{config.PORT}"
SERVERS = {"Flask": "app_flask.py", "FastAPI": "app_fastapi.py"}
NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def port_in_use():
    with socket.socket() as s:
        return s.connect_ex((config.HOST, config.PORT)) == 0


def start_server(script):
    if port_in_use():
        sys.exit(f"Port {config.PORT} sedang dipakai. Tutup prosesnya lalu ulangi.")
    proc = subprocess.Popen([sys.executable, str(BASE / script)], cwd=BASE)
    for _ in range(100):
        try:
            with NO_PROXY.open(URL + config.ENDPOINT, timeout=2) as resp:
                if json.load(resp) != config.PAYLOAD:
                    proc.terminate()
                    sys.exit(f"Payload {script} tidak identik dengan konfigurasi.")
            return proc
        except OSError:
            time.sleep(0.2)
    proc.terminate()
    sys.exit(f"Server {script} gagal menyala.")


def stop_server(proc):
    proc.terminate()
    proc.wait(timeout=10)


def run_locust(users, duration, csv_prefix=None):
    cmd = [sys.executable, "-m", "locust", "-f", str(BASE / "locustfile.py"),
           "--headless", "-u", str(users), "-r", str(users), "-t", f"{duration}s",
           "--host", URL, "--only-summary", "--loglevel", "WARNING"]
    if csv_prefix:
        cmd += ["--csv", str(csv_prefix), "--reset-stats"]  # buang fase ramp-up
    proc = subprocess.run(cmd, cwd=BASE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                          text=True, encoding="utf-8", errors="replace")
    if csv_prefix:
        Path(f"{csv_prefix}_locust.log").write_text(proc.stderr, encoding="utf-8")
        for line in proc.stderr.splitlines():
            if any(level in line for level in ("/WARNING/", "/ERROR/", "/CRITICAL/")):
                print(f"  [Locust] {line}", flush=True)
        if not Path(f"{csv_prefix}_stats.csv").exists():
            sys.exit(f"Locust gagal berjalan:\n{proc.stderr[-2000:]}")


def read_result(csv_prefix):
    with open(f"{csv_prefix}_stats.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["Name"] == "Aggregated":
                return {
                    "request": int(row["Request Count"]),
                    "gagal": int(row["Failure Count"]),
                    "latensi_ms": round(float(row["Average Response Time"]), 2),
                    "rps": round(float(row["Requests/s"]), 1),
                }
    sys.exit("Hasil Locust tidak ditemukan.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sesi", type=int, default=30)
    ap.add_argument("--users", type=int, default=100)
    ap.add_argument("--durasi", type=int, default=20, help="detik pengukuran")
    ap.add_argument("--warmup", type=int, default=5, help="detik pemanasan")
    ap.add_argument("--jeda", type=int, default=5, help="detik jeda antar-run")
    args = ap.parse_args()

    out = BASE / "hasil" / datetime.now().strftime("%Y%m%d_%H%M%S")
    raw = out / "locust"
    raw.mkdir(parents=True)
    write_specs(out / "spesifikasi.md")
    (out / "parameter.json").write_text(json.dumps(
        {**vars(args), "seed": config.SEED, "io_delay_s": config.IO_DELAY_S}, indent=2))

    # Urutan seimbang: separuh sesi Flask lebih dulu, separuh FastAPI lebih dulu,
    # lalu posisinya diacak dengan seed tetap agar dapat direproduksi.
    half = args.sesi // 2
    orders = ([["Flask", "FastAPI"]] * half
              + [["FastAPI", "Flask"]] * (args.sesi - half))
    random.Random(config.SEED).shuffle(orders)
    log_fields = ["waktu", "sesi", "urutan", "framework", "request", "gagal", "latensi_ms", "rps"]
    wide_fields = ["Sesi", "Flask_Latensi_ms", "FastAPI_Latensi_ms", "Flask_RPS", "FastAPI_RPS"]

    with open(out / "log_sesi.csv", "w", newline="", encoding="utf-8") as f_log, \
         open(out / "dataset_mentah.csv", "w", newline="", encoding="utf-8") as f_wide:
        log = csv.DictWriter(f_log, log_fields)
        wide = csv.DictWriter(f_wide, wide_fields)
        log.writeheader()
        wide.writeheader()

        for sesi, order in enumerate(orders, 1):
            row = {"Sesi": sesi}
            for urutan, name in enumerate(order, 1):
                server = start_server(SERVERS[name])
                try:
                    run_locust(args.users, args.warmup)
                    prefix = raw / f"sesi{sesi:02d}_{name}"
                    run_locust(args.users, args.durasi, prefix)
                    res = read_result(prefix)
                finally:
                    stop_server(server)
                log.writerow({"waktu": datetime.now().isoformat(timespec="seconds"),
                              "sesi": sesi, "urutan": urutan, "framework": name, **res})
                row[f"{name}_Latensi_ms"] = res["latensi_ms"]
                row[f"{name}_RPS"] = res["rps"]
                print(f"Sesi {sesi:2d} {name:8s} latensi={res['latensi_ms']:8.2f} ms  "
                      f"rps={res['rps']:8.1f}  gagal={res['gagal']}", flush=True)
                if res["gagal"] > 0:
                    f_log.flush()
                    sys.exit(f"Dihentikan: {res['gagal']} request gagal pada sesi {sesi} ({name}). "
                             "Perbaiki penyebabnya, lalu ulangi dari awal.")
                time.sleep(args.jeda)
            wide.writerow(row)
            f_log.flush()
            f_wide.flush()

    print(f"\nSelesai. Hasil tersimpan di: {out}")


if __name__ == "__main__":
    main()
