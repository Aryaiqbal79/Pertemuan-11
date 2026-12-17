"""Praktik 6: pipeline laporan lengkap dengan fungsi generate_report().

Pipeline: baca data, bersihkan (duplikat, missing values, tipe data),
analisis (statistik deskriptif, korelasi, grouping per kategori), lalu
hasilkan laporan visual berupa heatmap korelasi, pairplot, dan bar plot
agregasi, ditambah summary.txt. Error seperti file tidak ditemukan
ditangani tanpa membuat program crash.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent

KOLOM_NUMERIK = ["Jumlah", "Harga_Satuan", "Total_Pendapatan"]


def format_rupiah(nilai: float) -> str:
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def format_angka(nilai: float) -> str:
    """Format angka gaya Indonesia: ribuan titik, desimal koma."""
    teks = f"{nilai:,.2f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def generate_report(data_path, output_dir):
    """Jalankan pipeline laporan dari CSV penjualan ke folder output.

    Mengembalikan dict ringkasan bila berhasil, atau None bila terjadi
    error yang sudah ditangani (misalnya file tidak ditemukan).
    """
    data_path = Path(data_path)
    output_dir = Path(output_dir)
    try:
        df = pd.read_csv(data_path)
    except FileNotFoundError:
        print(f"Error: file {data_path.name} tidak ditemukan, laporan dibatalkan.")
        return None
    except pd.errors.ParserError as error:
        print(f"Error: file {data_path.name} tidak bisa dibaca sebagai CSV ({error}).")
        return None

    sns.set_theme(style="whitegrid")
    baris_awal = len(df)
    df = df.drop_duplicates()
    baris_duplikat = baris_awal - len(df)
    df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="coerce")
    for kolom in KOLOM_NUMERIK:
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
    sebelum_missing = len(df)
    df = df.dropna(subset=["Tanggal", "Kategori", "Produk"] + KOLOM_NUMERIK)
    baris_missing = sebelum_missing - len(df)
    df = df.sort_values("Tanggal").reset_index(drop=True)

    output_dir.mkdir(parents=True, exist_ok=True)
    deskriptif = df[KOLOM_NUMERIK].describe()
    korelasi = df[KOLOM_NUMERIK].corr()
    agregasi = (
        df.groupby("Kategori")
        .agg(Jumlah_Transaksi=("Total_Pendapatan", "count"),
             Total_Pendapatan=("Total_Pendapatan", "sum"),
             Rata_Pendapatan=("Total_Pendapatan", "mean"))
        .sort_values("Total_Pendapatan", ascending=False)
    )

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(korelasi, annot=True, fmt=".2f", cmap="coolwarm",
                vmin=-1, vmax=1, ax=ax)
    ax.set_title("Heatmap Korelasi Variabel Penjualan")
    fig.tight_layout()
    fig.savefig(output_dir / "heatmap_korelasi.png", dpi=150)
    plt.close(fig)

    plot_df = df[["Jumlah", "Kategori"]].copy()
    plot_df["Harga_Satuan (juta Rp)"] = df["Harga_Satuan"] / 1_000_000
    plot_df["Total_Pendapatan (juta Rp)"] = df["Total_Pendapatan"] / 1_000_000
    pair = sns.pairplot(plot_df, hue="Kategori",
                        height=2.4, diag_kind="hist",
                        plot_kws={"alpha": 0.6, "s": 25})
    pair.figure.suptitle("Pairplot Variabel Penjualan per Kategori", y=1.02)
    pair.savefig(output_dir / "pairplot.png", dpi=150)
    plt.close(pair.figure)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(x=agregasi.index, y=agregasi["Total_Pendapatan"] / 1_000_000,
                hue=agregasi.index, legend=False, palette="Greens_d", ax=ax)
    ax.set_title("Total Pendapatan per Kategori Produk")
    ax.set_xlabel("Kategori")
    ax.set_ylabel("Total pendapatan (juta Rupiah)")
    ax.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(output_dir / "bar_agregasi_kategori.png", dpi=150)
    plt.close(fig)

    total = float(df["Total_Pendapatan"].sum())
    kategori_teratas = agregasi.index[0]
    korelasi_jumlah_total = korelasi.loc["Jumlah", "Total_Pendapatan"]
    korelasi_harga_total = korelasi.loc["Harga_Satuan", "Total_Pendapatan"]

    baris_summary = [
        "Laporan Analisis Data Penjualan",
        "=" * 40,
        f"Sumber data            : {data_path.name}",
        f"Baris awal             : {baris_awal}",
        f"Baris duplikat dibuang : {baris_duplikat}",
        f"Baris tidak lengkap dibuang: {baris_missing}",
        f"Baris bersih dianalisis: {len(df)}",
        f"Rentang tanggal        : {df['Tanggal'].min().strftime('%d-%m-%Y')} "
        f"sampai {df['Tanggal'].max().strftime('%d-%m-%Y')}",
        "",
        "Statistik deskriptif:",
    ]
    for kolom in KOLOM_NUMERIK:
        baris_summary.append(
            f"  {kolom:<18}: rata-rata {format_angka(deskriptif.loc['mean', kolom])}, "
            f"median {format_angka(deskriptif.loc['50%', kolom])}, "
            f"min {format_angka(deskriptif.loc['min', kolom])}, "
            f"max {format_angka(deskriptif.loc['max', kolom])}"
        )
    baris_summary += [
        "",
        "Korelasi dengan Total_Pendapatan:",
        f"  Jumlah         : {korelasi_jumlah_total:.2f}",
        f"  Harga_Satuan   : {korelasi_harga_total:.2f}",
        "",
        "Agregasi per kategori:",
    ]
    for kategori, baris in agregasi.iterrows():
        baris_summary.append(
            f"  {kategori:<16}: {int(baris['Jumlah_Transaksi'])} transaksi, "
            f"total {format_rupiah(baris['Total_Pendapatan'])}, "
            f"rata-rata {format_rupiah(baris['Rata_Pendapatan'])} per transaksi"
        )
    baris_summary += [
        "",
        f"Total pendapatan keseluruhan: {format_rupiah(total)}",
        f"Kategori pendapatan tertinggi: {kategori_teratas} "
        f"({format_rupiah(agregasi['Total_Pendapatan'].iloc[0])})",
        "",
        "File visual yang dihasilkan:",
        "  heatmap_korelasi.png, pairplot.png, bar_agregasi_kategori.png",
    ]
    (output_dir / "summary.txt").write_text(
        "\n".join(baris_summary) + "\n", encoding="utf-8"
    )

    return {
        "baris_awal": baris_awal,
        "baris_bersih": len(df),
        "total_pendapatan": total,
        "kategori_teratas": kategori_teratas,
        "output_dir": output_dir,
    }


def main() -> None:
    print("Demo 1: generate_report() dengan data penjualan yang valid")
    hasil = generate_report(BASE / "data_penjualan.csv", BASE / "laporan_praktik6")
    if hasil:
        print(f"  Data bersih dianalisis : {hasil['baris_bersih']} dari "
              f"{hasil['baris_awal']} baris")
        print(f"  Total pendapatan       : {format_rupiah(hasil['total_pendapatan'])}")
        print(f"  Kategori teratas       : {hasil['kategori_teratas']}")
        print("  Laporan disimpan ke laporan_praktik6/ "
              "(heatmap_korelasi.png, pairplot.png, "
              "bar_agregasi_kategori.png, summary.txt)")
    print()
    print("Demo 2: generate_report() dengan path yang tidak ada")
    hasil_error = generate_report(BASE / "data_tidak_ada.csv", BASE / "laporan_praktik6")
    print(f"  Hasil demo error: {hasil_error} (program tetap berjalan, tidak crash)")


if __name__ == "__main__":
    main()
