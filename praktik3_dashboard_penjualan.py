"""Praktik 3: analisis data penjualan dan dashboard 2x2.

Fungsi analisis_data() membaca CSV penjualan, membersihkan baris duplikat
dan missing values, menghitung total pendapatan per bulan dan per kategori
produk, lalu membuat dashboard empat panel. File data_penjualan.csv memang
mengandung beberapa baris duplikat dan nilai kosong agar tahap pembersihan
terlihat hasilnya.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent

NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
              "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def nama_bulan(tanggal) -> str:
    return f"{NAMA_BULAN[tanggal.month - 1]} {tanggal.year}"
GRAFIK = BASE / "grafik"
GRAFIK.mkdir(exist_ok=True)


def format_rupiah(nilai: float) -> str:
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def bersihkan(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Hapus duplikat dan missing values, kembalikan data dan laporannya."""
    laporan = {"awal": len(df)}
    df = df.drop_duplicates()
    laporan["setelah_duplikat"] = len(df)
    df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="coerce")
    for kolom in ["Jumlah", "Harga_Satuan", "Total_Pendapatan"]:
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
    df = df.dropna(subset=["Tanggal", "Kategori", "Produk", "Jumlah",
                           "Harga_Satuan", "Total_Pendapatan"])
    laporan["setelah_missing"] = len(df)
    return df.sort_values("Tanggal").reset_index(drop=True), laporan


def analisis_data(csv_path) -> dict:
    """Analisis CSV penjualan dan buat dashboard 2x2.

    Mengembalikan dict berisi laporan pembersihan, total pendapatan per
    bulan, dan total pendapatan per kategori.
    """
    sns.set_theme(style="whitegrid")
    df, laporan = bersihkan(pd.read_csv(csv_path))

    df["Bulan"] = df["Tanggal"].dt.to_period("M").dt.to_timestamp()
    per_bulan = df.groupby("Bulan")["Total_Pendapatan"].sum()
    per_kategori = (
        df.groupby("Kategori")["Total_Pendapatan"].sum().sort_values(ascending=False)
    )
    transaksi_kategori = df["Kategori"].value_counts()

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Dashboard Penjualan 2026", fontsize=15, fontweight="bold")

    ax = axes[0, 0]
    ax.plot(per_bulan.index, per_bulan.values / 1_000_000, marker="o",
            color="#4C72B0", linewidth=2)
    ax.fill_between(per_bulan.index, per_bulan.values / 1_000_000,
                    alpha=0.15, color="#4C72B0")
    ax.set_title("Total Pendapatan per Bulan")
    ax.set_xlabel("Bulan")
    ax.set_ylabel("Pendapatan (juta Rupiah)")
    ax.set_xticks(per_bulan.index)
    ax.set_xticklabels([f"{NAMA_BULAN[b.month - 1][:3]} {b.year}" for b in per_bulan.index],
                       rotation=30)

    ax = axes[0, 1]
    sns.barplot(x=per_kategori.index, y=per_kategori.values / 1_000_000,
                hue=per_kategori.index, legend=False, palette="Greens_d", ax=ax)
    ax.set_title("Total Pendapatan per Kategori Produk")
    ax.set_xlabel("Kategori")
    ax.set_ylabel("Pendapatan (juta Rupiah)")
    ax.tick_params(axis="x", rotation=20)

    ax = axes[1, 0]
    sns.barplot(x=transaksi_kategori.index, y=transaksi_kategori.values,
                hue=transaksi_kategori.index, legend=False,
                palette="Oranges_d", ax=ax)
    ax.set_title("Jumlah Transaksi per Kategori")
    ax.set_xlabel("Kategori")
    ax.set_ylabel("Jumlah transaksi")
    ax.tick_params(axis="x", rotation=20)

    ax = axes[1, 1]
    sns.histplot(df["Total_Pendapatan"] / 1_000_000, bins=20,
                 color="#8172B2", ax=ax)
    ax.set_title("Distribusi Total Pendapatan per Transaksi")
    ax.set_xlabel("Total pendapatan per transaksi (juta Rupiah)")
    ax.set_ylabel("Jumlah transaksi")

    fig.tight_layout(rect=[0, 0, 1, 0.96])
    tujuan = GRAFIK / "dashboard_penjualan.png"
    fig.savefig(tujuan, dpi=150)
    plt.close(fig)

    return {
        "laporan": laporan,
        "per_bulan": per_bulan,
        "per_kategori": per_kategori,
        "total": float(df["Total_Pendapatan"].sum()),
        "grafik": tujuan,
    }


def main() -> None:
    hasil = analisis_data(BASE / "data_penjualan.csv")
    lap = hasil["laporan"]
    print("Pembersihan data penjualan:")
    print(f"  Baris awal                 : {lap['awal']}")
    print(f"  Setelah hapus duplikat     : {lap['setelah_duplikat']} "
          f"({lap['awal'] - lap['setelah_duplikat']} baris duplikat dibuang)")
    print(f"  Setelah hapus missing value: {lap['setelah_missing']} "
          f"({lap['setelah_duplikat'] - lap['setelah_missing']} baris tidak lengkap dibuang)")
    print()
    print("Total pendapatan per bulan:")
    for bulan, total in hasil["per_bulan"].items():
        print(f"  {nama_bulan(bulan):<16}: {format_rupiah(total)}")
    print()
    print("Total pendapatan per kategori produk:")
    for kategori, total in hasil["per_kategori"].items():
        print(f"  {kategori:<16}: {format_rupiah(total)}")
    print()
    print(f"Total pendapatan keseluruhan: {format_rupiah(hasil['total'])}")
    bulan_terbaik = hasil["per_bulan"].idxmax()
    print(f"Bulan pendapatan tertinggi  : {nama_bulan(bulan_terbaik)} "
          f"({format_rupiah(hasil['per_bulan'].max())})")
    print(f"Kategori terlaris           : {hasil['per_kategori'].index[0]} "
          f"({format_rupiah(hasil['per_kategori'].iloc[0])})")
    print()
    print("Dashboard disimpan ke grafik/dashboard_penjualan.png")


if __name__ == "__main__":
    main()
