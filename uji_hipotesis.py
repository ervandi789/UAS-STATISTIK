"""Anggota 3: uji asumsi dan uji hipotesis latensi Flask vs FastAPI (Topik 06).

H0: mu_FastAPI = mu_Flask     H1: mu_FastAPI < mu_Flask     alpha = 0,05
Jalankan dari folder ini:  python uji_hipotesis.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05
BASE = Path(__file__).resolve().parent
df = pd.read_csv(BASE / "dataset_mentah.csv")
flask = df["Flask_Latensi_ms"].to_numpy()
fast = df["FastAPI_Latensi_ms"].to_numpy()
n1, n2 = len(fast), len(flask)
baris = []


def catat(teks=""):
    baris.append(teks)
    print(teks)


catat("1. Uji asumsi")
for nama, x in (("Flask", flask), ("FastAPI", fast)):
    w, p = stats.shapiro(x)
    catat(f"   Shapiro-Wilk {nama:8s} W = {w:.4f}  p = {p:.6f}")
for pusat in ("median", "mean"):
    f, p = stats.levene(fast, flask, center=pusat)
    catat(f"   Levene (pusat {pusat:6s})  F(1, {n1 + n2 - 2}) = {f:.4f}  p = {p:.4f}")

catat("\n2. Welch t-test satu arah (uji utama)")
v1, v2 = fast.var(ddof=1) / n1, flask.var(ddof=1) / n2
selisih = fast.mean() - flask.mean()
se = np.sqrt(v1 + v2)
dof = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
t, p = stats.ttest_ind(fast, flask, equal_var=False, alternative="less")
t_kritis = stats.t.ppf(ALPHA, dof)
catat(f"   t = {t:.4f}  df = {dof:.2f}  t kritis = {t_kritis:.4f}  p = {p:.6f}")
catat(f"   Keputusan: {'Tolak H0' if p < ALPHA else 'Gagal tolak H0'}")

catat("\n3. Mann-Whitney U satu arah (pembanding)")
u, p_u = stats.mannwhitneyu(fast, flask, alternative="less")
catat(f"   U = {u:.1f}  p = {p_u:.6f}  -> {'Tolak H0' if p_u < ALPHA else 'Gagal tolak H0'}")

catat("\n4. Ukuran efek (FastAPI - Flask)")
margin = stats.t.ppf(0.975, dof) * se
sd_gabungan = np.sqrt(((n1 - 1) * fast.var(ddof=1) + (n2 - 1) * flask.var(ddof=1)) / (n1 + n2 - 2))
catat(f"   Selisih mean = {selisih:.4f} ms, 95% CI [{selisih - margin:.4f}; {selisih + margin:.4f}]")
catat(f"   Cohen's d = {selisih / sd_gabungan:.4f}")
catat(f"   Cliff's delta = {2 * u / (n1 * n2) - 1:.4f}")
catat(f"   Latensi FastAPI relatif terhadap Flask = {selisih / flask.mean() * 100:+.2f}%")
catat(f"   Speedup FastAPI (Flask / FastAPI) = {flask.mean() / fast.mean():.4f} kali")

(BASE / "hasil_uji.txt").write_text("\n".join(baris) + "\n", encoding="utf-8")
