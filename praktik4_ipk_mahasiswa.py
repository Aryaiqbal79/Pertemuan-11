"""Praktik 4: menghitung IPK mahasiswa dari hasil merge dua file CSV.

Konversi nilai akhir 0 sampai 100 ke bobot 0 sampai 4 yang dipakai:
A  (85 sampai 100) bobot 4,0; B+ (80 sampai di bawah 85) bobot 3,5;
B  (75 sampai di bawah 80) bobot 3,0; C+ (70 sampai di bawah 75) bobot 2,5;
C  (60 sampai di bawah 70) bobot 2,0; D  (50 sampai di bawah 60) bobot 1,0;
E  (di bawah 50) bobot 0,0. Semua mata kuliah berbobot sama, jadi IPK
adalah rata-rata bobot seluruh mata kuliah yang diambil mahasiswa.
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

MATA_KULIAH = [
    ("SI101", "Pemrograman Python"),
    ("SI102", "Basis Data"),
    ("SI103", "Sistem Informasi"),
    ("SI104", "Statistika"),
    ("SI105", "Jaringan Komputer"),
    ("SI106", "Manajemen Proyek"),
]


def bobot(nilai: float) -> float:
    if nilai >= 85:
        return 4.0
    if nilai >= 80:
        return 3.5
    if nilai >= 75:
        return 3.0
    if nilai >= 70:
        return 2.5
    if nilai >= 60:
        return 2.0
    if nilai >= 50:
        return 1.0
    return 0.0


def buat_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(7)
    prodi_list = (
        ["Sistem Informasi"] * 16
        + ["Teknik Informatika"] * 14
        + ["Manajemen"] * 10
    )
    nim_lain = [f"20241320{nomor:03d}" for nomor in range(1, 41) if nomor != 18]
    mahasiswa = [{"NIM": "20241320018", "Nama": "Arya Adi Muhammad Iqbal",
                  "Prodi": "Sistem Informasi"}]
    nama_terpakai = {"Arya Adi Muhammad Iqbal"}
    for nim, prodi in zip(nim_lain, prodi_list[1:]):
        while True:
            nama = f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}"
            if nama not in nama_terpakai:
                nama_terpakai.add(nama)
                break
        mahasiswa.append({"NIM": nim, "Nama": nama, "Prodi": prodi})
    df_mahasiswa = pd.DataFrame(mahasiswa)

    baris_nilai = []
    for mhs in mahasiswa:
        kemampuan = rng.normal(78, 8)  # kemampuan dasar tiap mahasiswa
        if mhs["NIM"] == "20241320018":
            kemampuan = 88  # data contoh untuk penulis tugas
        for kode_mk, _nama_mk in MATA_KULIAH:
            nilai = int(round(np.clip(rng.normal(kemampuan, 7), 35, 100)))
            baris_nilai.append(
                {"NIM": mhs["NIM"], "Kode_MK": kode_mk, "Nilai": nilai}
            )
    return df_mahasiswa, pd.DataFrame(baris_nilai)


def main() -> None:
    sns.set_theme(style="whitegrid")
    df_mahasiswa, df_nilai = buat_data()
    df_mahasiswa.to_csv(BASE / "data_mahasiswa.csv", index=False)
    df_nilai.to_csv(BASE / "data_nilai.csv", index=False)
    print(f"Data {len(df_mahasiswa)} mahasiswa disimpan ke data_mahasiswa.csv")
    print(f"Data {len(df_nilai)} baris nilai disimpan ke data_nilai.csv")
    print()

    gabungan = df_nilai.merge(df_mahasiswa, on="NIM", how="inner",
                              validate="many_to_one")
    gabungan["Bobot"] = gabungan["Nilai"].apply(bobot)
    hasil = (
        gabungan.groupby(["NIM", "Nama", "Prodi"], as_index=False)
        .agg(Jumlah_MK=("Kode_MK", "count"), IPK=("Bobot", "mean"))
    )
    hasil["IPK"] = hasil["IPK"].round(2)
    hasil = hasil.sort_values(["IPK", "Nama"], ascending=[False, True])
    hasil = hasil.reset_index(drop=True)
    hasil.to_csv(BASE / "hasil_ipk.csv", index=False)

    print("Top 10 mahasiswa berdasarkan IPK:")
    print(f"  {'Peringkat':<10}{'NIM':<14}{'Nama':<28}{'Prodi':<22}IPK")
    for peringkat, baris in enumerate(hasil.head(10).itertuples(), start=1):
        print(f"  {peringkat:<10}{baris.NIM:<14}{baris.Nama:<28}"
              f"{baris.Prodi:<22}{baris.IPK:.2f}")
    print()
    print("Rata-rata IPK per prodi:")
    for prodi, rata in hasil.groupby("Prodi")["IPK"].mean().sort_values(ascending=False).items():
        jumlah = int((hasil["Prodi"] == prodi).sum())
        print(f"  {prodi:<22}: {rata:.2f} ({jumlah} mahasiswa)")
    print(f"IPK tertinggi: {hasil['IPK'].max():.2f}, "
          f"IPK terendah: {hasil['IPK'].min():.2f}, "
          f"rata-rata keseluruhan: {hasil['IPK'].mean():.2f}")

    label_singkat = {
        "Sistem Informasi": "Sistem\nInformasi",
        "Teknik Informatika": "Teknik\nInformatika",
    }
    plot_df = hasil.copy()
    plot_df["Prodi_Label"] = plot_df["Prodi"].replace(label_singkat)
    urutan = ["Sistem\nInformasi", "Teknik\nInformatika", "Manajemen"]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.violinplot(data=plot_df, x="Prodi_Label", y="IPK", order=urutan,
                   hue="Prodi_Label", legend=False, palette="Purples",
                   inner="quartile", cut=0, ax=ax)
    sns.stripplot(data=plot_df, x="Prodi_Label", y="IPK", order=urutan,
                  color="black", size=4, alpha=0.45, jitter=0.18, ax=ax)
    ax.set_title("Distribusi IPK Mahasiswa per Program Studi")
    ax.set_xlabel("Program studi")
    ax.set_ylabel("IPK (skala 0 sampai 4)")
    ax.set_ylim(1.25, 4.2)
    fig.tight_layout()
    fig.savefig(GRAFIK / "distribusi_ipk_prodi.png", dpi=150)
    plt.close(fig)

    print()
    print("Hasil IPK seluruh mahasiswa disimpan ke hasil_ipk.csv")
    print("Grafik disimpan ke grafik/distribusi_ipk_prodi.png")


if __name__ == "__main__":
    main()
