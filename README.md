# Pertemuan 11 - Pengolahan dan Visualisasi Data dengan NumPy, Pandas, Matplotlib, dan Seaborn

**Mata kuliah:** Pemrograman Python (Program Studi Sistem Informasi)
**Nama:** Arya Adi Muhammad Iqbal
**NPM:** 20241320018

Repositori ini berisi jawaban soal teori (Bagian A) dan program soal praktik
(Bagian B) dari Modul Bahan Ajar Python Pertemuan 11, dengan topik pengolahan
dan visualisasi data menggunakan NumPy, Pandas, Matplotlib, dan Seaborn.
Semua data contoh dibuat deterministik dengan seed tetap, jadi hasil yang
diperoleh saat program dijalankan ulang akan sama persis.

## Cara Menjalankan

Pasang dulu library yang dibutuhkan:

```bash
pip install -r requirements.txt
```

Lalu jalankan program praktik satu per satu dari folder ini:

```bash
python3 praktik1_simulasi_nilai.py
python3 praktik2_analisis_karyawan.py
python3 praktik3_dashboard_penjualan.py
python3 praktik4_ipk_mahasiswa.py
python3 praktik5_time_series.py
python3 praktik6_generate_report.py
```

Grafik hasil program tersimpan di folder `grafik/`, laporan praktik 6 di
folder `laporan_praktik6/`, dan tangkapan layar hasil terminal di folder
`ss_hasil/`.

---

## Bagian A - Jawaban Soal Teori

### A.1. Perbedaan list Python dan NumPy array

List Python adalah wadah umum yang bisa menampung elemen dengan tipe data
campuran, misalnya angka, string, dan list lain dalam satu list. Fleksibilitas
ini membuat setiap elemen list sebenarnya adalah referensi ke objek Python,
sehingga operasi hitung harus dilakukan satu per satu lewat loop dan Python
perlu memeriksa tipe data setiap elemen. Akibatnya list lambat untuk hitungan
numerik dalam jumlah besar.

NumPy array sebaliknya menyimpan elemen dengan tipe data yang sama (homogen),
misalnya semua `float64`, dalam blok memori yang berurutan dan padat. Karena
tipe dan letaknya seragam, operasi seperti penjumlahan, perkalian, atau
perhitungan rata-rata bisa dilakukan secara vektor: satu perintah Python
diterjemahkan menjadi satu loop yang berjalan di kode C yang sudah
terkompilasi, tanpa overhead interpreter untuk setiap elemen. Inilah sebabnya
operasi vektor NumPy jauh lebih cepat daripada loop Python biasa, selain juga
lebih ringkas ditulis. Contohnya `nilai * 1.1` menaikkan semua nilai sebesar
10 persen sekaligus, sedangkan dengan list kita harus menulis loop atau list
comprehension.

Singkatnya, list cocok untuk data umum yang heterogen dan jumlahnya kecil,
sedangkan NumPy array cocok untuk data numerik besar yang perlu dihitung
secara massal.

### A.2. Broadcasting pada NumPy

Broadcasting adalah mekanisme NumPy yang memungkinkan operasi antara dua
array dengan ukuran berbeda, seolah-olah array yang lebih kecil diperluas
mengikuti ukuran array yang lebih besar, tanpa benar-benar menyalin datanya
di memori. Contohnya:

```python
import numpy as np

nilai = np.array([[80, 90, 70],
                  [60, 75, 85]])   # bentuk (2, 3)
bonus = np.array([5, 0, 10])       # bentuk (3,)
hasil = nilai + bonus              # bonus ditambahkan ke setiap baris
# hasil = [[85, 90, 80],
#          [65, 75, 95]]
```

Aturan broadcasting membandingkan dimensi kedua array dari kanan ke kiri.
Dua dimensi dianggap cocok bila ukurannya sama, atau salah satunya bernilai
1. Dimensi yang bernilai 1 akan diregangkan mengikuti dimensi lawannya.
Bila ada dimensi yang tidak sama dan tidak ada yang bernilai 1, NumPy
melempar `ValueError`. Contoh lain yang sering dipakai adalah operasi array
dengan skalar, misalnya `nilai + 5`, di mana skalar dianggap array berdimensi
nol yang disiarkan ke semua elemen.

### A.3. Perbedaan `.loc[]` dan `.iloc[]` pada Pandas

`.loc[]` memilih data berdasarkan label indeks atau nama kolom, sedangkan
`.iloc[]` memilih data berdasarkan posisi bilangan bulat (urutan baris dan
kolom, mulai dari 0). Contohnya `df.loc["20241320018", "Nama"]` mengambil
nama mahasiswa dengan NIM tersebut bila NIM dijadikan indeks, sedangkan
`df.iloc[0, 1]` mengambil isi baris pertama kolom kedua apa pun labelnya.

`.loc[]` tepat dipakai ketika kita tahu label yang dicari, misalnya
memfilter mahasiswa dari prodi tertentu atau mengambil kolom berdasarkan
nama. `.iloc[]` tepat dipakai ketika yang penting adalah posisi, misalnya
mengambil 10 baris teratas atau baris terakhir. Risiko salah pakai muncul
karena keduanya terlihat mirip: bila indeks DataFrame berupa angka tetapi
tidak berurutan (misalnya setelah filtering, indeksnya 0, 3, 7, dan
seterusnya), `df.loc[3]` mengambil baris berlabel 3 sedangkan `df.iloc[3]`
mengambil baris keempat, dan hasilnya bisa berbeda tanpa menimbulkan error.
Perbedaan lain, irisan pada `.loc[]` menyertakan batas akhir, sedangkan
irisan pada `.iloc[]` tidak menyertakan batas akhir, sama seperti slicing
Python biasa.

### A.4. Pola split-apply-combine pada GroupBy Pandas

GroupBy Pandas bekerja dengan pola split-apply-combine. Pertama data dipecah
(split) menjadi kelompok-kelompok berdasarkan nilai kolom tertentu, misalnya
departemen. Kedua, fungsi diterapkan (apply) ke setiap kelompok, misalnya
menghitung rata-rata gaji. Ketiga, hasil tiap kelompok digabungkan (combine)
menjadi satu DataFrame atau Series baru.

Pola ini setara dengan `GROUP BY` pada SQL. Contohnya pertanyaan "berapa
rata-rata gaji per departemen" ditulis di SQL sebagai:

```sql
SELECT Departemen, AVG(Gaji) AS rata_gaji
FROM karyawan
GROUP BY Departemen;
```

Ekuivalennya di Pandas:

```python
df.groupby("Departemen")["Gaji"].mean()
```

Perbedaannya, GroupBy Pandas lebih fleksibel karena fungsi yang diterapkan
tidak terbatas pada agregat bawaan seperti `AVG` atau `SUM`. Kita bisa
menerapkan fungsi buatan sendiri, transformasi yang mengembalikan data
seukuran kelompok asal, atau filter kelompok, hal yang di SQL memerlukan
query yang jauh lebih rumit.

### A.5. Empat tipe join pada `pd.merge()`

`pd.merge()` menggabungkan dua DataFrame berdasarkan kolom kunci, dengan
empat tipe join utama:

- **Inner join** hanya mempertahankan baris yang kuncinya ada di kedua
  tabel. Cocok misalnya menggabungkan data mahasiswa dengan data nilai untuk
  menghitung IPK, karena hanya mahasiswa yang punya nilai yang dihitung.
- **Left join** mempertahankan semua baris tabel kiri, dan kolom dari tabel
  kanan diisi NaN bila tidak ada pasangan. Cocok misalnya menampilkan semua
  mahasiswa beserta nilainya, termasuk mahasiswa yang belum punya nilai sama
  sekali agar bisa ditindaklanjuti.
- **Right join** kebalikan left join, mempertahankan semua baris tabel
  kanan. Jarang dipakai karena bisa ditukar menjadi left join, tetapi berguna
  bila tabel acuan ada di sebelah kanan.
- **Outer join** mempertahankan semua baris dari kedua tabel, dengan NaN di
  sisi yang tidak punya pasangan. Cocok untuk rekonsiliasi data antar sistem,
  misalnya membandingkan data karyawan di sistem HRD dan sistem penggajian
  untuk menemukan data yang hanya ada di salah satu sistem.

Pemilihan tipe join menentukan data mana yang hilang diam-diam, jadi pada
data Sistem Informasi pilihan ini harus disadari: inner join yang tidak
sengaja bisa menghilangkan mahasiswa tanpa nilai dari laporan tanpa peringatan
apa pun.

### A.6. Tiga strategi menangani missing values

- **Deletion**, yaitu membuang baris atau kolom yang mengandung nilai
  kosong, misalnya dengan `dropna()`. Tepat bila jumlah data yang hilang
  sedikit dan hilang secara acak, sehingga membuangnya tidak mengubah
  kesimpulan. Risiko utamanya adalah bias bila data yang hilang ternyata
  berpola, misalnya hanya transaksi besar yang tidak tercatat.
- **Imputation**, yaitu mengisi nilai kosong dengan tebakan yang masuk akal
  seperti rata-rata, median, modus, atau nilai dari baris sebelumnya. Tepat
  bila data tidak boleh berkurang, misalnya untuk keperluan model prediksi,
  dan nilai pengganti bisa dipertanggungjawabkan. Median lebih aman daripada
  rata-rata bila data mengandung outlier.
- **Flagging**, yaitu menandai baris yang datanya hilang dengan kolom
  indikator baru, misalnya `Harga_Hilang = True`, sambil tetap mengisi atau
  membiarkan nilainya. Tepat bila pola kehilangan data itu sendiri mengandung
  informasi, misalnya kolom diskon yang kosong justru berarti tidak ada
  diskon, atau formulir yang sering kosong pada pertanyaan tertentu
  menunjukkan masalah pada proses pengisian data.

Dalam praktiknya ketiga strategi sering digabung: baris yang rusak parah
dibuang, nilai yang masih bisa ditebak diisi, dan sisanya ditandai agar tetap
terlihat saat audit.

### A.7. Perbedaan Matplotlib dan Seaborn

Matplotlib adalah library visualisasi tingkat rendah: kita mengatur sendiri
figure, axes, garis, label, dan legendanya. Fleksibilitasnya tinggi dan
hampir semua jenis grafik bisa dibuat, tetapi kode untuk grafik statistik
yang umum menjadi panjang. Seaborn dibangun di atas Matplotlib dengan level
abstraksi lebih tinggi dan berorientasi pada DataFrame Pandas, sehingga
grafik statistik seperti box plot, violin plot, heatmap, dan pairplot cukup
dibuat dengan satu baris perintah dan tampilannya sudah rapi secara bawaan,
termasuk pewarnaan berdasarkan kategori lewat parameter `hue`.

Seaborn tepat dipakai untuk eksplorasi data dan grafik statistik standar
karena cepat dan hasilnya konsisten. Matplotlib tepat dipakai bila butuh
kontrol penuh, misalnya dashboard dengan banyak panel yang diatur sendiri,
anotasi khusus, atau jenis grafik yang tidak disediakan Seaborn. Keduanya
sering dipakai bersamaan: Seaborn menggambar grafiknya, lalu Matplotlib
dipakai untuk mengatur judul, label, dan menyimpan file.

### A.8. Perbedaan box plot dan violin plot

Box plot merangkum distribusi data menjadi lima angka: nilai minimum,
kuartil pertama, median, kuartil ketiga, dan nilai maksimum, ditambah titik
outlier yang terpisah. Dari box plot kita bisa membaca sebaran, kemiringan
distribusi, dan keberadaan outlier secara ringkas, dan bentuknya mudah
dibandingkan antar kelompok.

Violin plot menampilkan informasi yang mirip, tetapi ditambah perkiraan
bentuk distribusi datanya (kernel density estimation) yang digambar simetris
di kedua sisi. Lebar violin pada suatu nilai menunjukkan seberapa banyak data
berkumpul di nilai tersebut. Violin plot lebih informatif ketika distribusi
data punya lebih dari satu puncak (multimodal) atau bentuk yang tidak
simetris, karena box plot akan menyembunyikan pola tersebut di balik ringkasan
lima angkanya. Sebaliknya, untuk data yang sedikit, violin plot bisa
menyesatkan karena bentuk densitasnya hanya perkiraan dari data yang minim,
sehingga box plot atau titik data aslinya lebih jujur ditampilkan.

### A.9. Kegunaan heatmap korelasi dalam EDA

Heatmap korelasi menampilkan koefisien korelasi antar pasangan variabel
numerik dalam bentuk matriks berwarna, biasanya dari -1 sampai 1. Dalam
tahap exploratory data analysis (EDA), heatmap ini berguna untuk melihat
dengan cepat variabel mana saja yang berhubungan kuat satu sama lain sebelum
melakukan analisis atau pemodelan lebih lanjut.

Korelasi positif mendekati 1 berarti kedua variabel cenderung naik bersama,
misalnya harga satuan dan total pendapatan. Korelasi negatif mendekati -1
berarti satu variabel naik ketika yang lain turun, misalnya harga dan jumlah
penjualan pada produk yang sensitif harga. Korelasi mendekati 0 berarti tidak
ada hubungan linear yang berarti. Contoh insight dari data penjualan pada
praktik 6: korelasi Harga_Satuan dengan Total_Pendapatan sebesar 0,92,
jauh lebih kuat daripada korelasi Jumlah dengan Total_Pendapatan yang hanya
0,28. Artinya pendapatan pada data ini lebih ditentukan oleh mahalnya produk
yang terjual daripada banyaknya unit, sehingga kategori Elektronik yang
harganya tinggi mendominasi pendapatan. Perlu diingat korelasi tidak berarti
sebab akibat, dan hubungan yang tidak linear bisa tidak terlihat dari angka
korelasi.

### A.10. Tahapan pipeline pengolahan data end-to-end

Pipeline pengolahan data yang lengkap umumnya melewati tahapan berikut:

1. **Pengumpulan dan pembacaan data**, misalnya membaca CSV, Excel, JSON,
   atau hasil query database. Library: Pandas (`read_csv`, `read_excel`),
   modul `json` dan `csv` bawaan Python.
2. **Pembersihan data**, menangani missing values, duplikat, tipe data yang
   salah, dan format tanggal yang tidak konsisten. Library: Pandas
   (`dropna`, `drop_duplicates`, `astype`, `to_datetime`).
3. **Transformasi dan penggabungan**, membuat kolom baru, menggabungkan
   tabel, dan agregasi dengan GroupBy. Library: Pandas (`merge`, `groupby`)
   dan NumPy untuk hitungan vektor.
4. **Analisis**, statistik deskriptif, korelasi, dan analisis time series
   seperti resampling dan moving average. Library: Pandas dan NumPy.
5. **Visualisasi**, membuat grafik untuk memahami pola dan menyampaikan
   hasil. Library: Matplotlib dan Seaborn.
6. **Pelaporan dan penyimpanan hasil**, menyimpan tabel hasil, grafik, dan
   ringkasan teks atau dokumen. Library: Pandas (`to_csv`, `to_excel`),
   Matplotlib (`savefig`).

Contoh konkretnya adalah analisis data operasional penjualan pada praktik 3
dan 6: file `data_penjualan.csv` dibaca dengan Pandas, baris duplikat dan
nilai kosong dibersihkan, total pendapatan diagregasi per bulan dan per
kategori dengan GroupBy, korelasi antar variabel diperiksa, hasilnya
divisualisasikan menjadi dashboard dan heatmap, lalu disimpan sebagai gambar
dan `summary.txt` yang siap dibaca manajemen.

---

## Bagian B - Dokumentasi Soal Praktik

### B.1. Simulasi nilai ujian dengan NumPy

Program `praktik1_simulasi_nilai.py` menyimulasikan 10.000 nilai ujian dari
distribusi normal mean 75 dan standar deviasi 10 dengan seed 42. Nilai
dibatasi ke rentang 0 sampai 100 memakai `np.clip`, karena nilai ujian nyata
tidak mungkin negatif atau melebihi 100. Sebanyak 67 nilai terpotong oleh
clip ini, semuanya di sisi atas, sehingga mean hasil simulasi menjadi 74,87
dan standar deviasinya 10,00.

Distribusi grade yang diperoleh: A (di atas 85) sebanyak 1.566 mahasiswa
atau 15,66 persen, B (70 sampai 85) sebanyak 5.359 mahasiswa atau 53,59
persen, C (55 sampai di bawah 70) sebanyak 2.842 mahasiswa atau 28,42
persen, dan D (di bawah 55) sebanyak 233 mahasiswa atau 2,33 persen.
Totalnya tepat 100,00 persen.

![Screenshot praktik 1](ss_hasil/ss_praktik1_simulasi_nilai.png)

![Histogram distribusi nilai](grafik/histogram_distribusi_nilai.png)

### B.2. Analisis data karyawan dengan Pandas dan Seaborn

Program `praktik2_analisis_karyawan.py` membuat DataFrame 50 karyawan (NIP,
Nama, Departemen, Gaji, Tahun_Masuk) secara deterministik, 10 karyawan di
masing-masing dari 5 departemen, lalu menyimpannya ke `data_karyawan.csv`.
Rata-rata gaji tertinggi ada di departemen Teknologi Informasi sebesar
Rp11.615.000, diikuti Keuangan Rp10.060.000, Sumber Daya Manusia
Rp8.425.000, Operasional Rp8.075.000, dan Pemasaran Rp7.710.000. Karyawan
dengan gaji tertinggi adalah Dimas Rahman (K1047) dari Teknologi Informasi
dengan gaji Rp14.950.000, masuk tahun 2013.

Masa kerja dihitung terhadap tahun 2026. Rata-rata masa kerja 7,98 tahun,
median 8 tahun, paling singkat 1 tahun, dan paling lama 14 tahun. Distribusi
kelompok masa kerjanya: 0 sampai 2 tahun sebanyak 5 karyawan, 3 sampai 5
tahun sebanyak 7 karyawan, 6 sampai 10 tahun sebanyak 25 karyawan, dan 11
tahun ke atas sebanyak 13 karyawan.

![Screenshot praktik 2](ss_hasil/ss_praktik2_analisis_karyawan.png)

![Bar rata-rata gaji per departemen](grafik/bar_rata_gaji_departemen.png)

![Box plot gaji per departemen](grafik/box_gaji_departemen.png)

### B.3. Dashboard penjualan 2x2

Program `praktik3_dashboard_penjualan.py` menyediakan fungsi
`analisis_data(csv_path)` yang membaca `data_penjualan.csv`, membersihkan
data, lalu menghitung total pendapatan per bulan dan per kategori. File data
penjualan sengaja mengandung data kotor: dari 185 baris awal, 5 baris
duplikat dibuang dan 6 baris tidak lengkap (missing values) dibuang,
sehingga tersisa 174 baris bersih yang dianalisis.

Total pendapatan keseluruhan sebesar Rp3.237.380.000. Bulan dengan
pendapatan tertinggi adalah Januari 2026 sebesar Rp726.712.000, dan kategori
terlaris adalah Elektronik sebesar Rp2.877.559.000, jauh di atas Pakaian
Rp178.256.000, Rumah Tangga Rp141.095.000, dan Makanan Rp40.470.000.
Dashboard 2x2 berisi tren pendapatan per bulan, pendapatan per kategori,
jumlah transaksi per kategori, dan distribusi pendapatan per transaksi.

![Screenshot praktik 3](ss_hasil/ss_praktik3_dashboard_penjualan.png)

![Dashboard penjualan](grafik/dashboard_penjualan.png)

### B.4. Menghitung IPK mahasiswa dari hasil merge

Program `praktik4_ipk_mahasiswa.py` membuat `data_mahasiswa.csv` berisi 40
mahasiswa dari 3 prodi (Sistem Informasi 16 orang, Teknik Informatika 14
orang, Manajemen 10 orang) dan `data_nilai.csv` berisi 240 baris nilai, 6
mata kuliah untuk setiap mahasiswa. Kedua data digabungkan dengan
`pd.merge()` berdasarkan NIM.

Konversi nilai akhir 0 sampai 100 ke bobot 0 sampai 4 yang dipakai: A (85
sampai 100) bobot 4,0; B+ (80 sampai di bawah 85) bobot 3,5; B (75 sampai
di bawah 80) bobot 3,0; C+ (70 sampai di bawah 75) bobot 2,5; C (60 sampai
di bawah 70) bobot 2,0; D (50 sampai di bawah 60) bobot 1,0; E (di bawah 50)
bobot 0,0. Semua mata kuliah berbobot sama, jadi IPK adalah rata-rata bobot
keenam mata kuliah.

IPK tertinggi 3,92 diraih Dimas Anggara dan Dimas Handoko, keduanya dari
Teknik Informatika. Rata-rata IPK per prodi: Teknik Informatika 2,93, Sistem
Informasi 2,90, dan Manajemen 2,89, dengan rata-rata keseluruhan 2,91.
Hasil lengkap 40 mahasiswa disimpan ke `hasil_ipk.csv`, dan distribusi IPK
per prodi divisualisasikan dengan violin plot Seaborn lengkap dengan titik
data aslinya.

![Screenshot praktik 4](ss_hasil/ss_praktik4_ipk_mahasiswa.png)

![Distribusi IPK per prodi](grafik/distribusi_ipk_prodi.png)

### B.5. Analisis time series transaksi harian

Program `praktik5_time_series.py` membuat data transaksi harian selama 181
hari, 1 Januari sampai 30 Juni 2026, dengan tren naik dan pola mingguan
(akhir pekan lebih sepi), lalu menyimpannya ke `data_transaksi_harian.csv`.
Total transaksi selama 6 bulan sebanyak 166.259 transaksi dengan total nilai
Rp26.163.621.000, dan rata-rata transaksi harian 918,6 transaksi.

Hasil resampling bulanan menunjukkan tren naik dari 25.802 transaksi pada
Januari 2026 menjadi 30.299 transaksi pada Mei 2026 dan 30.265 transaksi
pada Juni 2026. Februari lebih rendah (23.992 transaksi) karena jumlah
harinya memang lebih sedikit. Resampling mingguan menghasilkan 27 minggu
dengan rata-rata 6.158 transaksi per minggu, minggu tertinggi adalah minggu
yang berakhir 14 Juni 2026 dengan 7.162 transaksi. Minggu pertama dan
terakhir bersifat parsial karena rentang data tidak tepat mulai dan berakhir
pada batas minggu.

Grafik tren menampilkan transaksi harian, moving average 7 hari, dan pita di
sekitarnya. Pita tersebut adalah rolling mean 7 hari plus minus rolling
standar deviasi 7 hari, yang menunjukkan sebaran nilai harian di sekitar
rata-rata bergeraknya. Pita ini bukan interval kepercayaan statistik formal.
Moving average 7 hari terakhir pada 30 Juni 2026 sebesar 1.019,7 transaksi,
jelas di atas rata-rata keseluruhan, yang menegaskan tren naiknya.

![Screenshot praktik 5](ss_hasil/ss_praktik5_time_series.png)

![Tren transaksi harian](grafik/tren_transaksi_harian.png)

![Total transaksi per bulan](grafik/bar_transaksi_bulanan.png)

### B.6. Pipeline laporan otomatis dengan generate_report()

Program `praktik6_generate_report.py` menyediakan fungsi
`generate_report(data_path, output_dir)` yang menjalankan pipeline lengkap:
membaca data, membersihkan duplikat, missing values, dan tipe data,
menganalisis statistik deskriptif, korelasi, dan agregasi per kategori, lalu
menghasilkan laporan visual dan ringkasan teks. Demo memakai
`data_penjualan.csv` yang sama dengan praktik 3 dan menghasilkan folder
`laporan_praktik6/` berisi `heatmap_korelasi.png`, `pairplot.png`,
`bar_agregasi_kategori.png`, dan `summary.txt`.

Dari 185 baris awal, 174 baris bersih dianalisis dengan total pendapatan
Rp3.237.380.000 dan kategori teratas Elektronik. Korelasi Harga_Satuan dengan
Total_Pendapatan sebesar 0,92, sedangkan korelasi Jumlah dengan
Total_Pendapatan hanya 0,28, sehingga pendapatan lebih ditentukan harga
produk daripada banyaknya unit terjual. Demo kedua memanggil fungsi dengan
path file yang tidak ada, dan errornya ditangani dengan pesan yang jelas
tanpa membuat program crash.

![Screenshot praktik 6](ss_hasil/ss_praktik6_generate_report.png)

![Heatmap korelasi](laporan_praktik6/heatmap_korelasi.png)

![Pairplot variabel penjualan](laporan_praktik6/pairplot.png)

![Bar agregasi kategori](laporan_praktik6/bar_agregasi_kategori.png)

---

## Struktur File

```text
.
|-- README.md
|-- requirements.txt
|-- praktik1_simulasi_nilai.py
|-- praktik2_analisis_karyawan.py
|-- praktik3_dashboard_penjualan.py
|-- praktik4_ipk_mahasiswa.py
|-- praktik5_time_series.py
|-- praktik6_generate_report.py
|-- data_karyawan.csv
|-- data_penjualan.csv
|-- data_mahasiswa.csv
|-- data_nilai.csv
|-- hasil_ipk.csv
|-- data_transaksi_harian.csv
|-- grafik/
|   |-- histogram_distribusi_nilai.png
|   |-- bar_rata_gaji_departemen.png
|   |-- box_gaji_departemen.png
|   |-- dashboard_penjualan.png
|   |-- distribusi_ipk_prodi.png
|   |-- tren_transaksi_harian.png
|   `-- bar_transaksi_bulanan.png
|-- laporan_praktik6/
|   |-- heatmap_korelasi.png
|   |-- pairplot.png
|   |-- bar_agregasi_kategori.png
|   `-- summary.txt
`-- ss_hasil/
    |-- ss_praktik1_simulasi_nilai.png
    |-- ss_praktik2_analisis_karyawan.png
    |-- ss_praktik3_dashboard_penjualan.png
    |-- ss_praktik4_ipk_mahasiswa.png
    |-- ss_praktik5_time_series.png
    `-- ss_praktik6_generate_report.png
```
