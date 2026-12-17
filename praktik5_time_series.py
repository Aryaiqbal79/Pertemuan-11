"""Praktik 5: analisis time series transaksi harian.

Data transaksi harian 1 Januari sampai 30 Juni 2026 dibuat deterministik
dengan tren naik dan pola mingguan (akhir pekan lebih sepi), disimpan ke
data_transaksi_harian.csv. Analisisnya: resampling mingguan dan bulanan,
moving average 7 hari, dan grafik tren dengan pita keyakinan sederhana
berupa rolling mean 7 hari plus minus rolling standar deviasi 7 hari.
Pita ini menunjukkan sebaran nilai harian di sekitar rata-rata bergeraknya,
bukan interval kepercayaan statistik formal.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent
GRAFIK = BASE / "grafik"
GRAFIK.mkdir(exist_ok=True)

NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
              "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def format_rupiah(nilai: float) -> str:
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def buat_data() -> pd.DataFrame:
    rng = np.random.default_rng(123)
    tanggal = pd.date_range("2026-01-01", "2026-06-30", freq="D")
    hari = np.arange(len(tanggal))
    pola_mingguan = np.array([60, 40, 30, 40, 80, -120, -90])  # Senin sampai Minggu
    musiman = 50 * np.sin(2 * np.pi * hari / 30)
    transaksi = (
        800 + 1.2 * hari + pola_mingguan[tanggal.dayofweek]
        + musiman + rng.normal(0, 45, len(tanggal))
    )
    transaksi = np.maximum(np.round(transaksi), 100).astype(int)
    nilai_per_transaksi = 150_000 + 80 * hari + rng.normal(0, 8_000, len(tanggal))
    total_nilai = np.round(transaksi * nilai_per_transaksi / 1000) * 1000
    return pd.DataFrame(
        {
            "Tanggal": tanggal.strftime("%Y-%m-%d"),
            "Jumlah_Transaksi": transaksi,
            "Total_Nilai": total_nilai.astype(int),
        }
    )


def main() -> None:
    sns.set_theme(style="whitegrid")
    df = buat_data()
    df.to_csv(BASE / "data_transaksi_harian.csv", index=False)
    print(f"Data {len(df)} hari transaksi disimpan ke data_transaksi_harian.csv "
          f"(1 Januari sampai 30 Juni 2026)")
    print()

    df["Tanggal"] = pd.to_datetime(df["Tanggal"])
    df = df.set_index("Tanggal").sort_index()

    mingguan = df.resample("W").sum(numeric_only=True)
    try:
        bulanan = df.resample("ME").sum(numeric_only=True)
    except ValueError:
        # pandas versi lama memakai alias "M" untuk akhir bulan.
        bulanan = df.resample("M").sum(numeric_only=True)

    print("Resampling bulanan (total per bulan):")
    for tanggal, baris in bulanan.iterrows():
        nama = f"{NAMA_BULAN[tanggal.month - 1]} {tanggal.year}"
        print(f"  {nama:<16}: {int(baris['Jumlah_Transaksi']):>7} transaksi, "
              f"total nilai {format_rupiah(baris['Total_Nilai'])}")
    print()
    minggu_tertinggi = mingguan["Jumlah_Transaksi"].idxmax()
    print("Resampling mingguan (total per minggu):")
    print(f"  Jumlah minggu          : {len(mingguan)} minggu")
    print(f"  Rata-rata per minggu   : {mingguan['Jumlah_Transaksi'].mean():,.0f} transaksi"
          .replace(",", "."))
    print(f"  Minggu tertinggi       : minggu berakhir "
          f"{minggu_tertinggi.strftime('%d-%m-%Y')} dengan "
          f"{int(mingguan['Jumlah_Transaksi'].max())} transaksi")
    print(f"  Minggu terendah        : {int(mingguan['Jumlah_Transaksi'].min())} transaksi "
          f"(minggu pertama parsial, hanya 4 hari)")
    print("  Catatan: minggu pertama dan terakhir parsial karena rentang data "
          "tidak tepat mulai dan berakhir pada batas minggu.")
    print()

    df["MA_7"] = df["Jumlah_Transaksi"].rolling(window=7).mean()
    df["STD_7"] = df["Jumlah_Transaksi"].rolling(window=7).std()
    print(f"Total transaksi 6 bulan  : {int(df['Jumlah_Transaksi'].sum())} transaksi")
    print(f"Rata-rata transaksi harian: {df['Jumlah_Transaksi'].mean():.1f} transaksi")
    print(f"Moving average 7 hari terakhir ({df.index[-1].strftime('%d-%m-%Y')}): "
          f"{df['MA_7'].iloc[-1]:.1f} transaksi")
    print(f"Total nilai 6 bulan      : {format_rupiah(df['Total_Nilai'].sum())}")

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(df.index, df["Jumlah_Transaksi"], color="#4C72B0", alpha=0.35,
            linewidth=1, label="Transaksi harian")
    ax.plot(df.index, df["MA_7"], color="#C44E52", linewidth=2.2,
            label="Moving average 7 hari")
    ax.fill_between(df.index, df["MA_7"] - df["STD_7"], df["MA_7"] + df["STD_7"],
                    color="#C44E52", alpha=0.15,
                    label="Pita rolling mean plus minus rolling std 7 hari")
    ax.set_title("Tren Transaksi Harian Januari sampai Juni 2026")
    ax.set_xlabel("Tanggal")
    ax.set_ylabel("Jumlah transaksi per hari")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    singkatan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
                 "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, pos: f"{singkatan[mdates.num2date(x).month - 1]} "
                                           f"{mdates.num2date(x).year}")
    )
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(GRAFIK / "tren_transaksi_harian.png", dpi=150)
    plt.close(fig)

    label_bulan = [f"{NAMA_BULAN[b.month - 1][:3]} {b.year}" for b in bulanan.index]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(x=label_bulan, y=bulanan["Jumlah_Transaksi"].values,
                hue=label_bulan, legend=False, palette="Blues_d", ax=ax)
    for wadah in ax.containers:
        ax.bar_label(wadah, fmt="%d", padding=3)
    ax.set_title("Total Transaksi per Bulan (Hasil Resampling Bulanan)")
    ax.set_xlabel("Bulan")
    ax.set_ylabel("Total jumlah transaksi")
    ax.set_ylim(0, bulanan["Jumlah_Transaksi"].max() * 1.12)
    fig.tight_layout()
    fig.savefig(GRAFIK / "bar_transaksi_bulanan.png", dpi=150)
    plt.close(fig)

    print()
    print("Grafik disimpan ke grafik/tren_transaksi_harian.png")
    print("Grafik disimpan ke grafik/bar_transaksi_bulanan.png")


if __name__ == "__main__":
    main()
