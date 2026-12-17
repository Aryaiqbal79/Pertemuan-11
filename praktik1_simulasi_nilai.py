"""Praktik 1: simulasi nilai ujian dengan NumPy dan histogram Matplotlib.

Sebanyak 10.000 nilai disimulasikan dari distribusi normal mean 75 dan
standar deviasi 10 dengan seed tetap 42. Nilai dibatasi (clip) ke rentang
0 sampai 100 karena nilai ujian nyata tidak mungkin negatif atau melebihi
100. Konsekuensinya mean dan standar deviasi hasil simulasi bisa sedikit
berbeda dari parameter distribusi normal murninya.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent
GRAFIK = BASE / "grafik"
GRAFIK.mkdir(exist_ok=True)


def main() -> None:
    rng = np.random.default_rng(42)
    nilai_mentah = rng.normal(loc=75, scale=10, size=10_000)
    nilai = np.clip(nilai_mentah, 0, 100)
    terpotong = int(np.sum(nilai != nilai_mentah))

    # Batas grade: A di atas 85, B 70 sampai 85, C 55 sampai di bawah 70,
    # D di bawah 55. Setiap nilai masuk tepat ke satu grade.
    grade = {
        "A (>85)": int(np.sum(nilai > 85)),
        "B (70 sampai 85)": int(np.sum((nilai >= 70) & (nilai <= 85))),
        "C (55 sampai <70)": int(np.sum((nilai >= 55) & (nilai < 70))),
        "D (<55)": int(np.sum(nilai < 55)),
    }

    print("Simulasi 10.000 nilai ujian (distribusi normal, mean 75, std 10, seed 42)")
    print("Nilai dibatasi ke rentang 0 sampai 100 (clip).")
    print(f"Jumlah nilai yang terpotong oleh clip: {terpotong}")
    print()
    print(f"Mean hasil simulasi : {nilai.mean():.2f}")
    print(f"Std hasil simulasi  : {nilai.std():.2f}")
    print(f"Nilai minimum       : {nilai.min():.2f}")
    print(f"Nilai maksimum      : {nilai.max():.2f}")
    print()
    print("Distribusi grade:")
    total_persen = 0.0
    for nama, jumlah in grade.items():
        persen = jumlah / len(nilai) * 100
        total_persen += persen
        print(f"  {nama:<18}: {jumlah:>6} mahasiswa ({persen:.2f}%)")
    print(f"  {'Total':<18}: {sum(grade.values()):>6} mahasiswa ({total_persen:.2f}%)")

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.hist(nilai, bins=30, color="#4C72B0", edgecolor="white", linewidth=0.5)
    for batas, label in [(55, "Batas D/C (55)"), (70, "Batas C/B (70)"), (85, "Batas B/A (85)")]:
        ax.axvline(batas, color="#C44E52", linestyle="--", linewidth=1.5, label=label)
    ax.axvline(nilai.mean(), color="#55A868", linestyle="-", linewidth=1.5,
               label=f"Mean ({nilai.mean():.2f})")
    ax.set_title("Histogram Distribusi Nilai Ujian (Simulasi 10.000 Nilai)")
    ax.set_xlabel("Nilai ujian")
    ax.set_ylabel("Jumlah mahasiswa")
    ax.set_xlim(40, 100)
    ax.legend()
    fig.tight_layout()
    tujuan = GRAFIK / "histogram_distribusi_nilai.png"
    fig.savefig(tujuan, dpi=150)
    plt.close(fig)
    print()
    print(f"Grafik disimpan ke grafik/{tujuan.name}")


if __name__ == "__main__":
    main()
