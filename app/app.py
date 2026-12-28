"""Dashboard Analisis Efektivitas Promosi Ritel.

Jalankan dari root repo:
    streamlit run app/app.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

APP = Path(__file__).resolve().parent
AKAR = APP.parent
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

st.set_page_config(page_title="Analisis Promosi Ritel", page_icon="📊", layout="wide")
TEMA = {"base": "light", "primaryColor": "#1F6B66", "backgroundColor": "#F1ECE6", "secondaryBackgroundColor": "#FFFFFF",
        "textColor": "#2B1D16"}
if any(st.get_option(f"theme.{k}") != v for k, v in TEMA.items()):
    for k, v in TEMA.items():
        st.config.set_option(f"theme.{k}", v)
    st.rerun()

from ui import (ABU, COKELAT, HIJAU, MUDA, SEDANG, angka, bagian, batang, bulanan, catatan, dolar, dua_kotak, efek, fmt,  # noqa: E402
                interval, nilai_p, peringkat, peta_pendapatan, tabel, tampil)

NAMA = {"No Promotion": "Tanpa promosi", "Display Only": "Display saja", "Mailer Only": "Mailer saja",
        "Display and Mailer": "Display + mailer"}
URUT = list(NAMA.values())
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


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


def per_bulan(bln):
    return bln.groupby("bulan")["pendapatan"].sum().reindex(range(1, 13), fill_value=0)


def ringkasan(h, df):
    e, dept, jual = h["efek_model"], h["per_departemen"].set_index("Departemen"), h["pendapatan_departemen"]
    total, meat = jual["pendapatan"].sum(), efek(dept.loc["MEAT", "Efek_persen"])
    utama, diskon = ambil(e, "Model 3", "Mailer: Halaman Utama"), ambil(e, "Model 2", "Diskon +10 poin persen")
    angka([("Total pendapatan", dolar(total), "sepanjang 2017", False),
           ("Pendapatan tertinggi", jual["department"].iloc[0], fmt(100 * jual["pendapatan"].iloc[0] / total, 1) + "% dari total", False),
           ("Mailer halaman utama", efek(utama.Efek_persen), "unit terjual, signifikan", True), ("Respons departemen MEAT", meat, "unit terjual, signifikan", True)])
    a, b = st.columns([1.35, 1])
    tampil(a, peringkat(jual, "MEAT"), "Peringkat pendapatan departemen", 410)
    fig = go.Figure()
    for m, label, w in [("Model 1", "Sebelum diskon dikontrol", MUDA), ("Model 2", "Sesudah", HIJAU)]:
        v = [ambil(e, m, n).Efek_persen for n in URUT[1:]]
        fig.add_bar(x=URUT[1:], y=v, name=label, marker_color=w, text=[f"<b>{efek(i)}</b>" for i in v], textposition="outside", cliponaxis=False,
                    hovertemplate="%{x}: %{text}<extra>" + label + "</extra>")
    fig.update_yaxes(visible=False, range=[0, 18.5])
    fig.update_xaxes(showgrid=False)
    fig.update_layout(barmode="group", bargap=0.4, bargroupgap=0.1, barcornerradius=4)
    tampil(b, fig, "Efek tiap jenis promosi", 410)
    catatan("<b>Hijau di peringkat</b> = satu-satunya departemen dengan respons promosi signifikan. Efek promosi = perubahan unit terjual dibanding tanpa promosi.")
    tampil(st, bulanan(per_bulan(h["pendapatan_bulanan"])), "Pendapatan per bulan", 290)
    dua_kotak(("Kesimpulan", ["Setelah diskon dikontrol, tidak ada jenis promosi yang signifikan. Sebagian kenaikan penjualan berkaitan dengan diskon.",
                              f"Mailer di halaman utama tetap signifikan ({efek(utama.Efek_persen)}). Halaman dalam dan posisi display belum terbukti.",
                              f"Diskon 10 poin persen lebih besar berkaitan dengan {efek(diskon.Efek_persen)} unit terjual."], COKELAT),
              ("Rekomendasi", ["Prioritaskan halaman utama mailer dan departemen MEAT untuk uji promosi berikutnya.",
                               "Nilai biaya mailer dan biaya diskon secara terpisah.",
                               "Uji ulang posisi display dengan data lebih banyak toko sebelum menambah biaya."], HIJAU))


def pendapatan(h, df):
    jual, kat, bln = h["pendapatan_departemen"], h["pendapatan_kategori"], h["pendapatan_bulanan"]
    total, m, minuman = jual["pendapatan"].sum(), per_bulan(bln), kat[kat["product_category"] != "COUPON/MISC ITEMS"].nlargest(1, "pendapatan").iloc[0]
    angka([("Total pendapatan", dolar(total), "457 toko", False), ("Departemen tertinggi", jual["department"].iloc[0], dolar(jual["pendapatan"].iloc[0]), False),
           ("Kategori produk tertinggi", minuman["product_category"], dolar(minuman["pendapatan"]), False), ("Bulan tertinggi", BULAN[int(m.idxmax()) - 1], dolar(m.max()), False)])
    tampil(st, peta_pendapatan(kat), "Peta pendapatan per departemen", 450)
    catatan("Makin besar dan gelap kotaknya, makin tinggi pendapatannya. Klik satu departemen untuk melihat kategori produknya.")
    bagian("Rincian departemen")
    pilih = st.selectbox("Pilih departemen", list(jual["department"]))
    x = kat[kat["department"] == pilih].nlargest(8, "pendapatan")
    v = jual.set_index("department").loc[pilih, "pendapatan"]
    a, b = st.columns(2)
    tampil(a, batang(x["product_category"], x["pendapatan"], [dolar(i) for i in x["pendapatan"]], [COKELAT] + [SEDANG] * (len(x) - 1), 1.4), "Kategori tertinggi", 400)
    tampil(b, bulanan(per_bulan(bln[bln["department"] == pilih])), "Pendapatan per bulan", 400)
    catatan(f"{pilih}: {dolar(v)} atau {fmt(100 * v / total, 1)}% dari total pendapatan. Nama departemen dan kategori mengikuti data asli. COUPON/MISC ITEMS sebagian besar "
            "berasal dari FUEL (bahan bakar). Pendapatan berasal dari rumah tangga peserta panel, bukan seluruh pembeli toko.")


def simulasi(h):
    t = h["simulator"].set_index("faktor")
    kov = t.drop(columns="koefisien")
    a, b = st.columns(2, gap="large")
    d = a.selectbox("Posisi display", ["Tidak Ada", "End Cap", "Depan/Belakang Toko", "Lainnya"], key="display")
    m = a.selectbox("Posisi mailer", ["Tidak Ada", "Halaman Utama", "Halaman Dalam"], index=1, key="mailer")
    diskon = a.slider("Diskon", 0, 50, 20, 5, format="%d%%")
    v = pd.Series(0.0, index=t.index)
    if d != "Tidak Ada":
        v[f"display|{d}"] = 1
    if m != "Tidak Ada":
        v[f"mailer|{m}"] = 1
    if d != "Tidak Ada" and m != "Tidak Ada":
        v["display:mailer"] = 1
    v["diskon"] = diskon / 100
    est, se = float(v @ t["koefisien"]), float(np.sqrt(v @ kov.loc[t.index, t.index] @ v))
    persen = lambda z: (np.exp(z) - 1) * 100
    bawah, atas = persen(est - 1.96 * se), persen(est + 1.96 * se)
    b.markdown(f'<div class="hasil"><span>Perkiraan perubahan unit terjual</span><b>{efek(persen(est)) if v.any() else "0%"}</b></div>', unsafe_allow_html=True)
    with b:
        if v.any():
            catatan(f"Selang kepercayaan 95%: {efek(bawah)} sampai {efek(atas)}. " +
                    ("Seluruh selang di atas nol." if bawah > 0 else "Selang mencakup nol, jadi kenaikannya belum terbukti."))
        catatan("Dibandingkan produk tanpa promosi dan tanpa diskon, menurut Model 3. Hasil ini menunjukkan pola pada data 2 toko, bukan jaminan penjualan.")


def promosi(h, df):
    e, u = h["efek_model"], h["uji_hipotesis"].set_index("Pertanyaan")
    u2 = [ambil(e, "Model 2", n) for n in URUT[1:]]
    p3 = ambil(e, "Model 3", "Mailer: Halaman Utama")
    angka([(n, efek(x.Efek_persen), nilai_p(x.p) + (", signifikan" if x.p < 0.05 else ", tidak signifikan"), x.p < 0.05) for n, x in zip(URUT[1:], u2)]
          + [("Mailer halaman utama", efek(p3.Efek_persen), nilai_p(p3.p) + ", signifikan", True)])
    t1, t2, t3 = st.tabs(["Jenis promosi", "Posisi promosi", "Simulasi"])
    with t1:
        kontrol = st.toggle("Kontrol diskon", value=True, help="Nyalakan untuk membandingkan promosi pada tingkat diskon yang sama.")
        m = "Model 2" if kontrol else "Model 1"
        tampil(st, interval(e[(e["Model"] == m) & e["Faktor"].isin(URUT)], "Faktor", "p"),
               "Efek jenis promosi " + ("setelah" if kontrol else "sebelum") + " diskon dikontrol", 380, "Perubahan unit terjual dibanding tanpa promosi")
        catatan("Titik = estimasi, garis = selang kepercayaan 95%. Bila garis melewati nol, efeknya belum terbukti. "
                "Hasil display + mailer berada di sekitar batas signifikansi dan berubah pada sebagian model pembanding.")
    with t2:
        x = e[(e["Model"] == "Model 3") & ~e["Faktor"].str.contains("Diskon")]
        tampil(st, interval(x, "Faktor", "p"), "Efek posisi promosi setelah diskon dikontrol", 480, "Perubahan unit terjual")
        d, l = u.loc["Posisi display"], u.loc["Posisi mailer"]
        catatan(f"Uji Kruskal-Wallis: posisi display H = {fmt(d.Statistik, 2)} ({nilai_p(d.p)}), posisi mailer H = {fmt(l.Statistik, 2)} ({nilai_p(l.p)}). "
                "End cap = ujung lorong. Interaksi = tambahan efek bila display dan mailer dipakai bersamaan.")
    with t3:
        simulasi(h)


def departemen(h, df):
    t = h["per_departemen"]
    jual = h["pendapatan_departemen"].set_index("department")["pendapatan"]
    m, urut = t.set_index("Departemen").loc["MEAT"], jual.rank(ascending=False).astype(int)
    angka([("Respons MEAT", efek(m.Efek_persen), nilai_p(m.p_bonferroni) + " (Bonferroni)", True), ("Pendapatan MEAT", dolar(jual["MEAT"]), f"peringkat {urut['MEAT']} dari {len(jual)}", False),
           ("Respons GROCERY", efek(t.set_index("Departemen").loc["GROCERY", "Efek_persen"]), "tidak signifikan", False), ("Kelompok departemen diuji", len(t), "yang datanya mencukupi", False)])
    tampil(st, interval(t, "Departemen", "p_bonferroni"), "Efek promosi per departemen", 560, "Perubahan unit terjual")
    catatan("Signifikansi memakai koreksi Bonferroni. NUTRITION terlihat paling tinggi, tetapi hanya punya 30 observasi promosi sehingga hasilnya tidak pasti.")
    bagian("Pendapatan dan respons promosi")
    x = t[t["Departemen"].isin(jual.index)].assign(p=lambda z: z["Departemen"].map(jual)).sort_values("p", ascending=False)
    tabel({"Departemen": x["Departemen"], "Pendapatan": x["p"].map(dolar), "Porsi": (100 * x["p"] / jual.sum()).map(lambda v: fmt(v, 1) + "%"),
           "Observasi promosi": x["n_promo"], "Efek promosi": x["Efek_persen"].map(efek), "p-value (Bonferroni)": x["p_bonferroni"].map(nilai_p),
           "Keterangan": x["p_bonferroni"].map(lambda v: "Signifikan" if v < 0.05 else "Tidak signifikan")})
    catatan(f"GROCERY menghasilkan pendapatan terbesar, tetapi respons promosinya tidak signifikan. MEAT berada di urutan {urut["MEAT"]} pendapatan dan paling jelas merespons promosi.")


def data(h, df):
    angka([("Transaksi awal", fmt(h["alur_data"]["Baris"].iloc[0]), "Januari sampai Desember 2017", False), ("Observasi dianalisis", fmt(len(df)), "produk per toko per minggu", False),
           ("Produk dianalisis", fmt(df["product_id"].nunique()), "di data promosi", False), ("Toko dengan data promosi", df["store_id"].nunique(), "dari 457 toko", False)])
    t1, t2 = st.tabs(["Eksplorasi data", "Metode"])
    with t1:
        a, b = st.columns(2)
        dept = a.selectbox("Departemen", ["Semua"] + list(df["dept"].value_counts().index), key="f_dept")
        toko = b.selectbox("Toko", ["Semua"] + sorted(df["store_id"].unique()), key="f_toko")
        x = df[((df["dept"] == dept) | (dept == "Semua")) & ((df["store_id"] == toko) | (toko == "Semua"))]
        g = x.groupby("jenis").agg(n=("qty", "size"), unit=("qty", "mean"), diskon=("diskon", "mean")).reindex([j for j in URUT if j in set(x["jenis"])])
        catatan(f"Terpilih {fmt(len(x))} observasi. Rata-rata unit terjual {fmt(x['qty'].mean(), 2)} dan rata-rata diskon {fmt(100 * x['diskon'].mean(), 1)}%.")
        a, b = st.columns(2)
        warna = [ABU if n < 30 else MUDA if j == URUT[0] else COKELAT for j, n in g["n"].items()]
        tampil(a, batang(g.index, g["unit"], [f"{fmt(v, 2)} (n = {fmt(n)})" for v, n in zip(g["unit"], g["n"])], warna, 1.6), "Rata-rata unit terjual")
        tampil(b, batang(g.index, g["diskon"] * 100, [fmt(100 * v, 1) + "%" for v in g["diskon"]], warna), "Rata-rata diskon")
        catatan("Rata-rata ini belum dikontrol diskon. Batang abu-abu berarti observasinya kurang dari 30.")
        st.download_button("Unduh data (CSV)", x.to_csv(index=False).encode(), "data_promosi.csv", "text/csv")
    with t2:
        s, u, i = h["alur_data"], h["uji_hipotesis"], h["info_model"]
        bagian("Penyaringan data")
        tabel({"Tahap": s["Tahap"], "Baris": s["Baris"].map(fmt)})
        catatan("Jumlah baris turun tajam karena sampel data promosi hanya mencakup 2 dari 457 toko.")
        bagian("Uji hipotesis")
        tabel({"Yang dibandingkan": u["Pertanyaan"].str.replace(r"^Produk yang sama.*", "Produk yang sama, promosi atau tidak", regex=True), "Uji": u["Uji"],
               "Statistik": u["Statistik"].map(lambda v: fmt(v, 2)), "p-value": u["p"].map(nilai_p),
               "Keputusan": u["p"].map(lambda p: "Signifikan" if p < 0.05 else "Tidak signifikan")})
        catatan("Dipakai uji nonparametrik karena data tidak normal: 74% observasi hanya terjual 1 unit.")
        bagian("Regresi Poisson")
        tabel({"Model": i["Model"], "Faktor": ["Jenis promosi", "Jenis promosi + diskon", "Posisi display dan mailer + interaksi + diskon"],
               "AIC": i["AIC"].map(lambda v: fmt(v, 1))})
        catatan("AIC lebih kecil berarti lebih baik. Semua model mengontrol toko, departemen, dan bulan. Standard error memakai klaster per produk.")
        bagian("Keterbatasan")
        st.markdown("- Data promosi hanya mencakup 2 toko dan rumah tangga peserta panel.\n- Data hanya berisi minggu yang ada penjualannya.\n"
                    "- Hasil menunjukkan hubungan, bukan sebab-akibat.\n- Biaya promosi, margin, dan stok tidak tersedia.")


HALAMAN = {
    "Ringkasan": (ringkasan, "Pendapatan tertinggi dari GROCERY, tetapi hanya MEAT yang terbukti merespons promosi", "Setelah diskon dikontrol, tidak ada jenis promosi yang signifikan secara umum."),
    "Pendapatan Produk": (pendapatan, "Lebih dari separuh pendapatan berasal dari GROCERY", "Departemen dan kategori dengan pendapatan tertinggi sepanjang 2017."),
    "Efek Promosi": (promosi, "Efek promosi mengecil setelah diskon dikontrol", "Display: produk dipajang di tempat khusus. Mailer: produk tampil di katalog atau brosur."),
    "Respons Departemen": (departemen, "Hanya MEAT yang terbukti merespons promosi", "Perubahan unit terjual saat ada promosi, setelah diskon, toko, dan bulan dikontrol."),
    "Data dan Metode": (data, "Data dan metode", "Data yang dianalisis dan cara hasilnya dihitung."),
}
st.markdown(f"<style>{(APP / 'assets' / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
with st.container(key="kepala"):
    a, b = st.columns([1, 3.4])
    a.markdown('<div class="merek">Analisis Promosi Ritel</div>', unsafe_allow_html=True)
    with b:
        pilih = st.radio("Halaman", list(HALAMAN), horizontal=True, label_visibility="collapsed", key="nav")
    isi, judul, sub = HALAMAN[pilih]
    st.markdown(f'<div class="kepala"><h1>{judul}</h1><p>{sub}</p></div>', unsafe_allow_html=True)
isi(*muat())
st.markdown('<br>', unsafe_allow_html=True)
catatan("Kelompok 2, Analisis Data Statistik. Data: Complete Journey (84.51°), 2017.")
