# Analisis Efektivitas Promosi terhadap Penjualan Produk Ritel

> **In short:** Do in-store displays and mailers sell more units, or is it the price discount that comes with them?
> Using 1.47M grocery transactions (8,253 product-store-week observations after filtering), no promotion type stays
> significant once discount is controlled for. Front-page mailers (+10.5%) and the MEAT department (+22.1%) do.

![Diskon dan efek promosi](figures/01_diskon_dan_efek_promosi.png)

Final project mata kuliah **Analisis Data Statistik**, Departemen Statistika, Institut Teknologi Sepuluh Nopember –
**Kelompok 2**.

**Sumber data:** [Complete Journey](https://github.com/bradleyboehmke/completejourney) (84.51°), transaksi belanja rumah
tangga selama Januari–Desember 2017. Lisensi: CC0.

**Alat:** Python (pandas, SciPy, statsmodels, scikit-posthocs, matplotlib, seaborn), Streamlit, Plotly.

---

## Daftar isi
1. [Tim](#tim)
2. [Latar belakang](#latar-belakang)
3. [Tujuan](#tujuan)
4. [Ringkasan hasil](#ringkasan-hasil)
5. [Rekomendasi](#rekomendasi)
6. [Data](#data)
7. [Metode](#metode)
8. [Dashboard Streamlit](#dashboard-streamlit)
9. [Mulai cepat](#mulai-cepat)
10. [Struktur folder](#struktur-folder)
11. [Keterbatasan](#keterbatasan)

---

## Tim

G. A. Widia Paramita, Ni Putu Vidya P. D., Muhammad Dzaki Naufal (Kelompok 2).
Dosen pengampu: Santi Wulan Purnami, S.Si., M.Si., Ph.D.

---

## Latar belakang

Perusahaan ritel memakai berbagai promosi untuk menaikkan penjualan. Dua bentuk yang dianalisis di sini adalah:

- **Display:** penempatan produk di posisi khusus di dalam toko, misalnya di ujung lorong (*end cap*).
- **Mailer:** penayangan produk di katalog atau brosur, misalnya di halaman utama atau halaman dalam.

Promosi sering berjalan bersamaan dengan **potongan harga**. Karena itu, kenaikan penjualan pada minggu promosi belum
tentu berasal dari promosinya. Pertanyaan utama proyek ini:

> Apakah peningkatan penjualan berkaitan dengan promosi, atau dengan potongan harga yang menyertainya?

## Tujuan

1. Menganalisis perbedaan jumlah produk terjual berdasarkan jenis dan penempatan promosi.
2. Menganalisis hubungan tingkat diskon dan jenis promosi dengan jumlah produk terjual.
3. Mengidentifikasi departemen produk yang responsnya berbeda ketika ada promosi.

---

## Ringkasan hasil

### 1. Jenis promosi: efeknya mengecil setelah diskon dikontrol

| Jenis promosi | Observasi | Rata-rata diskon | Tanpa kontrol diskon | Dengan kontrol diskon |
|---|---|---|---|---|
| Tanpa promosi | 5.788 | 9,4% | pembanding | pembanding |
| Display saja | 911 | 13,5% | +6,0% (p = 0,106) | +5,0% (p = 0,185) |
| Mailer saja | 1.190 | 30,1% | **+8,5% (p = 0,002)** | +2,8% (p = 0,289) |
| Display + mailer | 364 | 32,3% | **+15,3% (p = 0,001)** | +8,8% (p = 0,066) |

- Minggu dengan mailer memiliki rata-rata diskon sekitar tiga kali minggu tanpa promosi.
- Setelah diskon dikontrol, tidak ada jenis promosi yang signifikan pada α = 5%.
- Diskon 10 poin persen lebih besar berkaitan dengan unit terjual sekitar **2,6%** lebih tinggi (p < 0,001).

### 2. Posisi promosi: halaman utama mailer yang menonjol

![Efek posisi promosi](figures/02_posisi_promosi.png)

- **Mailer halaman utama: +10,5%** (p < 0,01) setelah diskon dikontrol. Halaman dalam tidak signifikan.
- Belum ada bukti bahwa posisi display berpengaruh, atau bahwa display dan mailer saling menguatkan.

### 3. Departemen: hanya MEAT yang bertahan

![Efek promosi per departemen](figures/03_departemen.png)

- Sebelum diskon dikontrol, MEAT (+34,7%), DRUG GM (+21,0%), dan GROCERY (+4,3%) berbeda signifikan.
- Setelah diskon, toko, dan bulan dikontrol, hanya **MEAT** yang tetap signifikan: **+22,1%** (p Bonferroni = 0,026).

---

## Rekomendasi

| Temuan | Saran |
|---|---|
| Mailer halaman utama menonjol | Prioritaskan halaman utama untuk uji promosi berikutnya |
| Efek mailer mengecil setelah diskon dikontrol | Nilai biaya mailer dan biaya diskon secara terpisah |
| MEAT tetap responsif | Jadikan MEAT prioritas pengujian; evaluasi ulang departemen lain |
| Posisi display belum terbukti berbeda | Uji ulang dengan data lebih banyak toko sebelum menambah biaya |

---

## Data

| Tabel | Baris | Kolom | Isi |
|---|---|---|---|
| Transactions | 1.469.307 | 11 | Unit terjual, nilai penjualan, potongan harga, waktu |
| Promotions (sampel) | 360.535 | 5 | Posisi display dan mailer per produk, toko, dan minggu |
| Products | 92.331 | 7 | Departemen, merek, dan kategori produk |

Alur penyaringan data:

| Tahap | Baris |
|---|---|
| Transaksi mentah | 1.469.307 |
| Produk dan toko yang ada di data promosi | 8.923 |
| Digabung per produk-toko-minggu | 8.293 |
| Siap dianalisis (penjualan di atas nol) | **8.253** |

Penyusutan besar terjadi karena sampel data promosi hanya mencakup 2 dari 457 toko (317 dan 337).

---

## Metode

1. **Pembersihan dan integrasi:** menangani nilai kosong, menyamakan tipe data, lalu menggabungkan ketiga tabel.
2. **Uji normalitas (Lilliefors):** data tidak normal, dan 74% observasi hanya 1 unit, sehingga dipakai uji nonparametrik.
3. **Uji perbedaan:** Kruskal-Wallis dengan uji lanjut Dunn, Mann-Whitney, dan Wilcoxon untuk produk yang sama.
   Jenis promosi berbeda signifikan (H = 37,03; p < 0,001), tetapi ukuran efeknya kecil (ε² = 0,004).
4. **Regresi Poisson:** semua model mengontrol toko, departemen, dan bulan. *Standard error* dihitung dengan **klaster
   per produk**, karena produk yang sama muncul di banyak minggu.

| Model | Faktor | AIC |
|---|---|---|
| Model 1 | Jenis promosi | 21.614,1 |
| Model 2 | Jenis promosi + diskon | 21.599,1 |
| **Model 3** | Posisi display dan mailer + interaksi + diskon | **21.593,5** |

---

## Dashboard Streamlit

![Dashboard](figures/04_dashboard.png)

| Halaman | Isi |
|---|---|
| **Ringkasan** | Peringkat pendapatan departemen, efek promosi sebelum dan sesudah diskon dikontrol, kesimpulan, rekomendasi |
| **Pendapatan Produk** | Peta pendapatan per departemen, kategori tertinggi, dan pendapatan per bulan |
| **Efek Promosi** | Efek jenis dan posisi promosi, serta simulasi dari Model 3 |
| **Respons Departemen** | Respons promosi dibandingkan dengan pendapatan tiap departemen |
| **Data dan Metode** | Eksplorasi data, uji hipotesis, model, dan keterbatasan |

```bash
pip install -r app/requirements.txt
streamlit run app/app.py
```

---

## Mulai cepat

Menjalankan ulang analisis:

```bash
pip install -r requirements.txt
python src/analisis.py     # unduh data, jalankan uji dan model, simpan tabel ke hasil/
python src/gambar.py       # buat ulang grafik di figures/
```

Analisis lengkap beserta penjelasannya ada di [`notebooks/analisis_promosi_ritel.ipynb`](notebooks/analisis_promosi_ritel.ipynb).
Slide presentasi ada di [`slides/`](slides/presentasi_analisis_promosi_ritel.pdf).

## Struktur folder

```
├── README.md
├── requirements.txt
├── app/                       # dashboard Streamlit
├── data/data_analisis.csv     # 8.253 observasi siap analisis
├── notebooks/                 # analisis lengkap dengan output
├── src/
│   ├── analisis.py            # data mentah → tabel hasil
│   └── gambar.py              # tabel hasil → grafik
├── hasil/                     # tabel uji, model, dan departemen
├── figures/                   # grafik untuk README
└── slides/                    # presentasi
```

---

## Keterbatasan

- **Cakupan:** data promosi hanya mencakup 2 toko dan pembelian rumah tangga panel, sehingga hasil belum tentu berlaku
  untuk seluruh jaringan toko.
- **Hanya minggu yang ada penjualannya:** pengaruh promosi pada peluang produk terbeli (dari 0 menjadi 1 unit) tidak terukur.
- **Asosiasi, bukan sebab-akibat:** promosi tidak diberikan secara acak.
- **Display + mailer berada di sekitar batas signifikansi:** p = 0,066 pada model utama, tetapi di bawah 0,05 pada model
  zero-truncated Poisson dan quasi-Poisson. Hasil ini belum pasti.
- **Minggu tanpa catatan promosi** diasumsikan tanpa promosi, karena data promosi berupa sampel.
- Biaya promosi, margin, stok, dan harga pesaing tidak tersedia, sehingga keuntungan promosi belum bisa dihitung.
