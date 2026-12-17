"""Praktik 2: analisis data 50 karyawan dengan Pandas dan Seaborn.

Data dibuat deterministik dengan seed tetap, disimpan ke data_karyawan.csv,
lalu dianalisis: rata-rata gaji per departemen, karyawan dengan gaji
tertinggi, dan distribusi masa kerja terhadap tahun 2026.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent
GRAFIK = BASE / "grafik"
GRAFIK.mkdir(exist_ok=True)

TAHUN_SEKARANG = 2026

NAMA_DEPAN = [
    "Andi", "Budi", "Citra", "Dewi", "Eko", "Fitri", "Galih", "Hana",
    "Irfan", "Joko", "Kartika", "Lukman", "Maya", "Nanda", "Putri",
    "Rizky", "Sari", "Teguh", "Utami", "Vina", "Wahyu", "Yusuf",
    "Zahra", "Agus", "Bella", "Dimas", "Eka", "Fajar", "Gita", "Hendra",
]
NAMA_BELAKANG = [
    "Pratama", "Santoso", "Lestari", "Anggara", "Wijaya", "Nugroho",
    "Saputra", "Rahman", "Hidayat", "Nugraha", "Puspita", "Ramadhan",
    "Handoko", "Permana", "Kurniawan", "Setiawan", "Maulana", "Fauzi",
    "Hartono", "Salim",
]

# Rata-rata dan standar deviasi gaji (Rupiah) per departemen.
GAJI_DEPARTEMEN = {
    "Teknologi Informasi": (12_000_000, 2_000_000),
    "Keuangan": (10_000_000, 1_700_000),
    "Pemasaran": (9_000_000, 1_800_000),
    "Operasional": (8_000_000, 1_400_000),
    "Sumber Daya Manusia": (8_500_000, 1_500_000),
}


def buat_data() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    nama_terpakai = set()
    nama_list = []
    while len(nama_list) < 50:
        nama = f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}"
        if nama not in nama_terpakai:
            nama_terpakai.add(nama)
            nama_list.append(nama)

    departemen_list = list(GAJI_DEPARTEMEN) * 10  # 10 karyawan per departemen
    rng.shuffle(departemen_list)

    gaji_list = []
    for departemen in departemen_list:
        mean, std = GAJI_DEPARTEMEN[departemen]
        gaji = rng.normal(mean, std)
        gaji = max(gaji, 4_500_000)
        gaji_list.append(int(round(gaji / 50_000) * 50_000))

    return pd.DataFrame(
        {
            "NIP": [f"K{1001 + i}" for i in range(50)],
            "Nama": nama_list,
            "Departemen": departemen_list,
            "Gaji": gaji_list,
            "Tahun_Masuk": rng.integers(2012, 2026, size=50),
        }
    )


def format_rupiah(nilai: float) -> str:
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def main() -> None:
    sns.set_theme(style="whitegrid")
    df = buat_data()
    df.to_csv(BASE / "data_karyawan.csv", index=False)
    print(f"Data {len(df)} karyawan disimpan ke data_karyawan.csv")
    print()

    ringkasan = (
        df.groupby("Departemen")["Gaji"]
        .agg(["count", "mean", "median", "min", "max"])
        .sort_values("mean", ascending=False)
    )
    print("Rata-rata gaji per departemen:")
    for departemen, baris in ringkasan.iterrows():
        print(
            f"  {departemen:<22}: {int(baris['count'])} karyawan, "
            f"rata-rata {format_rupiah(baris['mean'])}, "
            f"median {format_rupiah(baris['median'])}"
        )
    print()

    tertinggi = df.loc[df["Gaji"].idxmax()]
    print(
        f"Karyawan gaji tertinggi: {tertinggi['Nama']} ({tertinggi['NIP']}), "
        f"departemen {tertinggi['Departemen']}, "
        f"gaji {format_rupiah(tertinggi['Gaji'])}, "
        f"masuk tahun {int(tertinggi['Tahun_Masuk'])}"
    )
    print()

    df["Masa_Kerja"] = TAHUN_SEKARANG - df["Tahun_Masuk"]
    print(f"Distribusi masa kerja terhadap tahun {TAHUN_SEKARANG}:")
    print(
        f"  Rata-rata {df['Masa_Kerja'].mean():.2f} tahun, "
        f"median {df['Masa_Kerja'].median():.0f} tahun, "
        f"paling singkat {df['Masa_Kerja'].min()} tahun, "
        f"paling lama {df['Masa_Kerja'].max()} tahun"
    )
    kelompok = pd.cut(
        df["Masa_Kerja"],
        bins=[-1, 2, 5, 10, 100],
        labels=["0 sampai 2 tahun", "3 sampai 5 tahun", "6 sampai 10 tahun", "11 tahun ke atas"],
    )
    for label, jumlah in kelompok.value_counts().sort_index().items():
        print(f"  {label:<18}: {jumlah} karyawan")

    label_singkat = {
        "Teknologi Informasi": "Teknologi\nInformasi",
        "Sumber Daya Manusia": "Sumber Daya\nManusia",
    }
    plot_df = df.copy()
    plot_df["Departemen_Label"] = plot_df["Departemen"].replace(label_singkat)
    plot_df["Gaji_Juta"] = plot_df["Gaji"] / 1_000_000
    urutan = [label_singkat.get(d, d) for d in ringkasan.index]

    rata = (
        plot_df.groupby("Departemen_Label", as_index=False)["Gaji_Juta"]
        .mean()
        .rename(columns={"Gaji_Juta": "Rata_Gaji_Juta"})
    )
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(data=rata, x="Departemen_Label", y="Rata_Gaji_Juta",
                order=urutan, hue="Departemen_Label", legend=False,
                palette="Blues_d", ax=ax)
    for wadah in ax.containers:
        ax.bar_label(wadah, fmt="%.2f", padding=3)
    ax.set_title("Rata-rata Gaji per Departemen")
    ax.set_xlabel("Departemen")
    ax.set_ylabel("Rata-rata gaji (juta Rupiah)")
    ax.set_ylim(0, rata["Rata_Gaji_Juta"].max() * 1.15)
    fig.tight_layout()
    fig.savefig(GRAFIK / "bar_rata_gaji_departemen.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.boxplot(data=plot_df, x="Departemen_Label", y="Gaji_Juta",
                order=urutan, hue="Departemen_Label", legend=False,
                palette="Blues", ax=ax)
    ax.set_title("Distribusi Gaji per Departemen")
    ax.set_xlabel("Departemen")
    ax.set_ylabel("Gaji (juta Rupiah)")
    fig.tight_layout()
    fig.savefig(GRAFIK / "box_gaji_departemen.png", dpi=150)
    plt.close(fig)

    print()
    print("Grafik disimpan ke grafik/bar_rata_gaji_departemen.png")
    print("Grafik disimpan ke grafik/box_gaji_departemen.png")


if __name__ == "__main__":
    main()
