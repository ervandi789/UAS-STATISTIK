# Benchmark Topik 06: Flask vs FastAPI

Proyek UAS Statistik (PIF251314), Teknik Informatika, UIN Sultan Syarif Kasim Riau.

Program ini mengukur latensi (ms) dan throughput (request per detik, RPS) dua REST API dengan logika dan payload JSON yang sama, di bawah 100 pengguna serentak.

## Hipotesis

- **H0:** μ_FastAPI = μ_Flask
- **H1:** μ_FastAPI < μ_Flask (uji satu arah)
- **α = 0,05**, uji Welch's two-sample t-test

## Isi folder

| Berkas | Fungsi |
|---|---|
| `app_flask.py` | API Flask, dijalankan dengan Waitress |
| `app_fastapi.py` | API FastAPI, dijalankan dengan Uvicorn |
| `config.py` | Konfigurasi bersama: alamat, endpoint, payload, seed, delay I/O |
| `locustfile.py` | Skenario beban Locust |
| `run_benchmark.py` | Menjalankan seluruh sesi pengujian dan menyimpan hasil |
| `collect_specs.py` | Mencatat spesifikasi hardware dan software |
| `requirements.txt` | Versi pustaka yang dipakai |
| `uji_hipotesis.py` | Uji asumsi dan uji hipotesis (Anggota 3) |
| `dataset_mentah.csv` | Data mentah pengujian final (30 sesi) |
| `log_sesi.csv` | Catatan tiap run pengujian final |
| `parameter.json` | Parameter pengujian final |
| `spesifikasi.md` | Spesifikasi laptop penguji |
| `hasil_uji.txt` | Keluaran uji hipotesis |

## Kebutuhan

Python 3.11 atau lebih baru. Versi pustaka ada di `requirements.txt`.

## Instalasi

Jalankan semua perintah dari folder utama repositori ini.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Jika PowerShell menolak menjalankan `Activate.ps1`, jalankan dulu:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

macOS atau Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Menjalankan pengujian

Sebelum pengujian penuh:

1. Colok charger dan pilih mode daya performa tinggi.
2. Tutup aplikasi lain dan matikan mode sleep.
3. Jangan memakai laptop sampai muncul tulisan `Selesai`.

```bash
python run_benchmark.py --sesi 2 --durasi 5   # uji coba singkat
python run_benchmark.py                       # pengujian penuh, sekitar 35 menit
```

Spesifikasi laptop dicatat otomatis di folder hasil. Untuk mencatatnya saja, jalankan `python collect_specs.py`.

## Kondisi saat pengujian final

| Kondisi | Keterangan |
|---|---|
| Charger terpasang | ya |
| Mode daya | ya |
| Aplikasi lain ditutup | ya |
| Mode sleep dimatikan | ya |
| Koneksi internet | aktif |

## Menjalankan uji hipotesis (Anggota 3)

Aktifkan `.venv`, lalu jalankan:

```bash
python uji_hipotesis.py
```

Script membaca `dataset_mentah.csv` dan menulis `hasil_uji.txt` di folder yang sama. Jika ada pengujian baru, salin dulu `dataset_mentah.csv` dari `hasil/<tanggal_jam>/` ke folder utama.

## Parameter

| Opsi | Bawaan | Arti |
|---|---|---|
| `--sesi` | 30 | Jumlah sesi; tiap framework diuji sekali per sesi |
| `--users` | 100 | Jumlah pengguna serentak |
| `--durasi` | 20 | Lama pengukuran per run (detik) |
| `--warmup` | 5 | Lama pemanasan, tidak dicatat (detik) |
| `--jeda` | 5 | Jeda antar-run (detik) |

## Desain pengujian

- Kedua server berjalan di `http://127.0.0.1:5055/api/data`, bergantian dan tidak bersamaan.
- Payload berisi status dan 20 item yang dibangkitkan dengan seed 42. Kesamaannya diperiksa setiap server menyala.
- Setiap request mensimulasikan I/O selama 30 ms (`time.sleep` pada Flask, `asyncio.sleep` pada FastAPI).
- Flask memakai Waitress dengan 100 thread. FastAPI memakai Uvicorn dengan 1 worker.
- Urutan uji seimbang: separuh sesi Flask lebih dulu, separuh FastAPI lebih dulu, diacak dengan seed 42.
- Di Windows, resolusi timer kedua server diatur ke 1 ms (`timeBeginPeriod(1)`). Tanpa pengaturan ini, `asyncio.sleep(30 ms)` berlangsung lebih lama daripada `time.sleep(30 ms)`.
- Setiap run diawali pemanasan 5 detik yang tidak dicatat, dan server dinyalakan ulang untuk setiap run.
- Statistik Locust direset setelah semua pengguna aktif.
- Pengujian berhenti otomatis jika ada request gagal.

## Hasil keluaran

Setiap pengujian tersimpan di `hasil/<tanggal_jam>/`:

| Berkas | Isi |
|---|---|
| `dataset_mentah.csv` | Satu baris per sesi: latensi rata-rata dan RPS kedua framework |
| `log_sesi.csv` | Waktu, urutan uji, jumlah request dan kegagalan tiap run |
| `parameter.json` | Parameter yang dipakai |
| `spesifikasi.md` | Spesifikasi hardware dan software |
| `locust/` | Keluaran asli Locust beserta pesan peringatannya |

## Hasil pengujian final

Data: `dataset_mentah.csv` (pengujian 27 Desember 2026), 30 sesi, 0 request gagal.

| Ukuran (rata-rata 30 sesi) | Flask | FastAPI |
|---|---|---|
| Latensi (ms) | 55,25 | 41,51 |
| Throughput (RPS) | 1.765,90 | 2.382,26 |

Welch's t-test: t = -16,12; df = 29,69; p satu arah < 0,001. **Keputusan: tolak H0.** Pada konfigurasi ini, rata-rata latensi FastAPI lebih rendah daripada Flask.

Pengujian 25 Desember 2026 tidak dipakai. Data tersebut diambil sebelum resolusi timer Windows disamakan di `config.py`, sehingga jeda I/O 30 ms pada kedua server belum setara.

Analisis statistik lengkap dikerjakan terpisah oleh Anggota 2 (deskriptif) dan Anggota 3 (inferensial).

## Keterbatasan

- Locust dan server berjalan di laptop yang sama sehingga berbagi CPU.
- Pengujian lewat localhost, tanpa latensi jaringan nyata.
- Operasi I/O hanya disimulasikan.
- Hasil berlaku untuk konfigurasi server di atas, bukan untuk semua aplikasi Flask dan FastAPI.
- Model konkurensi kedua server berbeda (100 thread pada Waitress, 1 event loop pada Uvicorn).
- Uvicorn dipasang tanpa extra `standard`, sehingga memakai parser HTTP `h11` (Python murni).
- Di Windows, `config.py` mengatur resolusi timer 1 ms untuk kedua server. Selisih kecil antara `time.sleep` dan `asyncio.sleep` masih mungkin terjadi.
- Hasil dapat berbeda pada komputer atau sistem operasi lain karena pengujian hanya dilakukan di satu laptop.

## Jika ada masalah

| Pesan | Penyelesaian |
|---|---|
| `No such file or directory` | Pindah dulu ke folder utama repositori |
| `Port 5055 sedang dipakai` | Tutup server atau terminal lain yang masih berjalan |
| `ModuleNotFoundError` | Aktifkan `.venv`, lalu jalankan `pip install -r requirements.txt` |
| `Dihentikan: ... request gagal` | Perbaiki penyebabnya, lalu ulangi pengujian dari awal |
