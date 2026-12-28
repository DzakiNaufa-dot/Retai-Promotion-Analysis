"""Dashboard Analisis Efektivitas Promosi Ritel.

Jalankan dari root repo:
    streamlit run app/app.py
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP = Path(__file__).resolve().parent
AKAR = APP.parent
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

st.set_page_config(page_title="Analisis Promosi Ritel", page_icon="🛒", layout="wide")
TEMA = {"base": "light", "primaryColor": "#155D41", "backgroundColor": "#FFFDF1", "secondaryBackgroundColor": "#F3EEDD",
        "textColor": "#33241C"}
if any(st.get_option(f"theme.{k}") != v for k, v in TEMA.items()):
    for k, v in TEMA.items():
        st.config.set_option(f"theme.{k}", v)
    st.rerun()

from ui import (ABU, COKELAT, HIJAU, KARAMEL, angka, baris, batang, catatan, corong, efek, fmt, gaya, hero, html,  # noqa: E402
                interval, judul_bagian, kartu, kotak, nilai_p, simpulan, tabel, tampil)

NAMA = {"No Promotion": "Tanpa promosi", "Display Only": "Display saja", "Mailer Only": "Mailer saja",
        "Display and Mailer": "Display + mailer"}
URUT = list(NAMA.values())


@st.cache_data
def muat():
    h = {f.stem: pd.read_csv(f) for f in (AKAR / "hasil").glob("*.csv")}
    df = pd.read_csv(AKAR / "data" / "data_analisis.csv")
    df["jenis"] = df["jenis"].map(NAMA)
    h["ringkasan_jenis"]["jenis"] = h["ringkasan_jenis"]["jenis"].map(NAMA)
    h["efek_model"]["Faktor"] = h["efek_model"]["Faktor"].replace(NAMA)
    return h, df


def ambil(e, model, faktor):
    return e[(e["Model"] == model) & (e["Faktor"] == faktor)].iloc[0]


def ringkasan(h, df):
    e, r, dept = h["efek_model"], h["ringkasan_jenis"].set_index("jenis"), h["per_departemen"].set_index("Departemen")
    utama, diskon = ambil(e, "Model 3", "Mailer: Halaman Utama"), ambil(e, "Model 2", "Diskon +10 poin persen")
    hero("Promosi atau Diskon?", "Apakah kenaikan penjualan berkaitan dengan promosi, atau dengan potongan harga yang menyertainya?")
    simpulan("Setelah diskon dikontrol, <b>tidak ada jenis promosi yang signifikan</b>. Yang menonjol adalah mailer di "
             "<b>halaman utama</b> dan departemen <b>MEAT</b> (daging).")

    kartu_jenis = []
    for n in URUT[1:]:
        a, b = ambil(e, "Model 1", n), ambil(e, "Model 2", n)
        kartu_jenis.append(kartu(n, efek(a.Efek_persen), efek(b.Efek_persen),
                                 f"{nilai_p(b.p)}, {'signifikan' if b.p < 0.05 else 'tidak signifikan'}"))
    baris(kartu_jenis, 3)
    catatan('<b style="color:#155D41">Hijau</b> = sebelum diskon dikontrol. <b style="color:#D9481F">Oranye</b> = setelah diskon '
            "dikontrol. Angka adalah perubahan unit terjual dibandingkan tanpa promosi.<br><br>")

    baris([kotak("MAILER", f"Halaman utama berkaitan dengan <b>{efek(utama.Efek_persen)}</b> unit terjual. Halaman dalam tidak menunjukkan perbedaan nyata."),
           kotak("DEPARTEMEN", f"Hanya MEAT yang tetap signifikan: <b>{efek(dept.loc['MEAT', 'Efek_persen'])}</b> setelah diskon dikontrol."),
           kotak("DISKON", f"Diskon 10 poin persen lebih besar berkaitan dengan <b>{efek(diskon.Efek_persen)}</b> unit terjual.")], 3)

    a, b = st.columns(2, gap="medium")
    x = r.loc[URUT, "Rata_diskon"] * 100
    tampil(a, batang(URUT, x, [fmt(v, 1) + "%" for v in x], [KARAMEL] + [HIJAU] * 3), "Mailer cenderung disertai diskon besar", 330)
    with b:
        corong(["data transaksi", "pada produk dan toko di data promosi", "observasi produk-toko-minggu", "data siap dianalisis"], h["alur_data"]["Baris"])

    judul_bagian("Apa yang sebaiknya dilakukan?")
    baris([kotak("PRIORITASKAN HALAMAN UTAMA", "Gunakan halaman utama mailer untuk uji promosi berikutnya.", COKELAT),
           kotak("PISAHKAN BIAYA DISKON", "Nilai biaya mailer dan biaya diskon secara terpisah.", COKELAT),
           kotak("FOKUS PADA MEAT", "Uji promosi MEAT lebih dulu. Evaluasi ulang departemen lain.", COKELAT),
           kotak("UJI ULANG DISPLAY", "Posisi display belum terbukti berpengaruh. Uji dengan data lebih banyak toko.", COKELAT)], 2)


def promosi(h, df):
    e, u = h["efek_model"], h["uji_hipotesis"].set_index("Pertanyaan")
    hero("Jenis dan Posisi Promosi", "Display adalah penempatan khusus di toko. Mailer adalah penayangan di katalog atau brosur.")
    t1, t2 = st.tabs(["Jenis promosi", "Posisi promosi"])
    with t1:
        simpulan("Tanpa melihat diskon, promosi dengan mailer tampak menaikkan penjualan. <b>Setelah diskon dikontrol, buktinya "
                "tidak lagi cukup.</b>")
        kontrol = st.toggle("Kontrol diskon", value=True, help="Nyalakan untuk membandingkan promosi pada tingkat diskon yang sama.")
        m = "Model 2" if kontrol else "Model 1"
        tampil(st, interval(e[(e["Model"] == m) & e["Faktor"].isin(URUT)], "Faktor", "p"),
               "Efek jenis promosi " + ("setelah" if kontrol else "sebelum") + " diskon dikontrol", 400, "Perubahan unit terjual dibanding tanpa promosi")
        catatan("Titik = estimasi, garis = selang kepercayaan 95%. Bila garis melewati nol, efeknya belum terbukti. "
                "Hasil display + mailer berada di sekitar batas signifikansi dan berubah pada sebagian model pembanding.")
    with t2:
        simpulan("Hanya <b>mailer di halaman utama</b> yang tetap signifikan setelah diskon dikontrol.")
        x = e[(e["Model"] == "Model 3") & ~e["Faktor"].str.contains("Diskon")]
        tampil(st, interval(x, "Faktor", "p"), "Efek tiap posisi promosi", 470, "Perubahan unit terjual")
        d, l = u.loc["Posisi display"], u.loc["Posisi mailer"]
        catatan(f"Uji Kruskal-Wallis: posisi display H = {fmt(d.Statistik, 2)} ({nilai_p(d.p)}), posisi mailer H = {fmt(l.Statistik, 2)} ({nilai_p(l.p)}). "
                "End cap = ujung lorong. Interaksi = tambahan efek bila display dan mailer dipakai bersamaan.")


def departemen(h, df):
    t = h["per_departemen"]
    hero("Respons per Departemen", "Departemen mana yang penjualannya berbeda ketika ada promosi?")
    m = t.set_index("Departemen").loc["MEAT"]
    simpulan(f"<b>MEAT</b> naik <b>{efek(m.Efek_persen)}</b> setelah diskon, toko, dan bulan dikontrol. Departemen lain belum terbukti.")
    tampil(st, interval(t, "Departemen", "p_bonferroni"), "Efek promosi per departemen", 580, "Perubahan unit terjual, diskon dikontrol")
    catatan("Signifikansi memakai koreksi Bonferroni karena sembilan departemen diuji sekaligus. NUTRITION terlihat tinggi, "
            "tetapi hanya punya 30 observasi promosi sehingga ketidakpastiannya besar.")
    with st.expander("Lihat tabel lengkap"):
        tabel({"Departemen": t["Departemen"], "Observasi promosi": t["n_promo"], "Observasi tanpa promosi": t["n_tanpa"],
               "Selisih mentah": t["Selisih_persen"].map(efek), "p selisih (Bonferroni)": t["p_selisih_bonferroni"].map(nilai_p),
               "Efek, diskon dikontrol": t["Efek_persen"].map(efek), "p efek (Bonferroni)": t["p_bonferroni"].map(nilai_p)})


def data(h, df):
    hero("Eksplorasi Data", "Pilih departemen dan toko untuk melihat datanya sendiri.")
    a, b = st.columns(2)
    dept = a.selectbox("Departemen", ["Semua"] + list(df["dept"].value_counts().index))
    toko = b.selectbox("Toko", ["Semua"] + sorted(df["store_id"].unique()))
    x = df[((df["dept"] == dept) | (dept == "Semua")) & ((df["store_id"] == toko) | (toko == "Semua"))]
    g = x.groupby("jenis").agg(n=("qty", "size"), unit=("qty", "mean"), diskon=("diskon", "mean")).reindex([j for j in URUT if j in set(x["jenis"])])
    baris([angka(fmt(len(x)), "Observasi"), angka(fmt(x["qty"].mean(), 2), "Rata-rata unit terjual", "per produk, toko, dan minggu"),
           angka(fmt(100 * x["diskon"].mean(), 1) + "%", "Rata-rata diskon")], 3)
    a, b = st.columns(2)
    warna = [ABU if n < 30 else KARAMEL if j == URUT[0] else HIJAU for j, n in g["n"].items()]
    tampil(a, batang(g.index, g["unit"], [f"{fmt(v, 2)} unit (n = {fmt(n)})" for v, n in zip(g["unit"], g["n"])], warna).update_xaxes(range=[0, g["unit"].max() * 1.6]), "Rata-rata unit terjual")
    tampil(b, batang(g.index, g["diskon"] * 100 + 1e-9, [fmt(100 * v, 1) + "%" for v in g["diskon"]], warna), "Rata-rata diskon")
    catatan("Angka di halaman ini adalah rata-rata biasa, belum dikontrol diskon. Batang abu-abu berarti observasinya kurang dari 30, "
            "jadi jangan dijadikan kesimpulan.")
    st.download_button("Unduh data yang dipilih (CSV)", x.to_csv(index=False).encode(), "data_promosi.csv", "text/csv")


def metode(h, df):
    hero("Metode", "Bagaimana hasil di dashboard ini dihitung.")
    judul_bagian("1. Penyaringan data")
    corong(["data transaksi", "transaksi pada produk dan toko yang ada di data promosi", "observasi produk-toko-minggu", "data siap dianalisis"], h["alur_data"]["Baris"])
    catatan("Jumlah baris turun tajam karena sampel data promosi hanya mencakup 2 dari 457 toko.")
    u = h["uji_hipotesis"]
    judul_bagian("2. Uji hipotesis")
    tabel({"Yang dibandingkan": u["Pertanyaan"].str.replace(r"^Produk yang sama.*", "Produk yang sama, promosi atau tidak", regex=True), "Uji": u["Uji"], "Statistik": u["Statistik"].map(lambda v: fmt(v, 2)), "p-value": u["p"].map(nilai_p),
           "Keputusan": u["p"].map(lambda p: "Berbeda signifikan" if p < 0.05 else "Tidak signifikan")})
    catatan("Dipakai uji nonparametrik karena data tidak normal: 74% observasi hanya terjual 1 unit.")
    i = h["info_model"]
    judul_bagian("3. Regresi Poisson")
    tabel({"Model": i["Model"], "Faktor": ["Jenis promosi", "Jenis promosi + diskon", "Posisi display dan mailer + interaksi + diskon"],
           "AIC": i["AIC"].map(lambda v: fmt(v, 1))})
    catatan("AIC lebih kecil berarti lebih baik. Semua model mengontrol toko, departemen, dan bulan. Standard error dihitung dengan "
            "klaster per produk karena produk yang sama muncul di banyak minggu.")
    judul_bagian("Keterbatasan")
    baris([kotak("CAKUPAN TOKO", "Hanya 2 toko dan pembelian rumah tangga panel, jadi belum tentu berlaku untuk semua toko.", COKELAT),
           kotak("MINGGU TANPA PENJUALAN", "Data hanya berisi minggu yang ada penjualannya.", COKELAT),
           kotak("BUKAN SEBAB-AKIBAT", "Hasil menunjukkan hubungan, karena promosi tidak diberikan secara acak.", COKELAT),
           kotak("DATA BIAYA", "Biaya promosi, margin, dan stok tidak tersedia.", COKELAT)], 2)


HALAMAN = {"Ringkasan": ringkasan, "Jenis & Posisi Promosi": promosi, "Departemen": departemen, "Eksplorasi Data": data, "Metode": metode}
gaya()
with st.sidebar:
    html('<div class="brand"><div class="nama">Efektivitas Promosi Ritel</div><div class="sub">Final Project ADS</div></div>')
    pilih = st.radio("Navigasi", list(HALAMAN), label_visibility="collapsed", key="nav")
    html('<div class="info">Data Januari – Desember 2017<br>Kelompok 2, Analisis Data Statistik</div>')
HALAMAN[pilih](*muat())
html('<div class="footer">Data: Complete Journey (84.51°), CC0 · Dibuat untuk keperluan akademik</div>')
