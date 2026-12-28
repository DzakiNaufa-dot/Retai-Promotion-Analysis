"""Analisis efektivitas promosi ritel: dari data mentah sampai hasil uji dan model.

Jalankan: python src/analisis.py
Data mentah diunduh otomatis ke data/mentah/ bila belum ada (Complete Journey, 84.51°, lisensi CC0).
"""
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
import pyreadr
import scikit_posthocs as sp
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

AKAR = Path(__file__).resolve().parent.parent
MENTAH, HASIL = AKAR / "data" / "mentah", AKAR / "hasil"
SUMBER = "https://raw.githubusercontent.com/bradleyboehmke/completejourney/master/data/"
KUNCI = ["product_id", "store_id", "week"]
JENIS = ["No Promotion", "Display Only", "Mailer Only", "Display and Mailer"]
DISPLAY = {"0": "Tidak Ada", "1": "Depan/Belakang Toko", "2": "Depan/Belakang Toko", "3": "End Cap", "4": "End Cap",
           "5": "End Cap", "6": "End Cap", "7": "Lainnya", "9": "Lainnya", "A": "Lainnya"}
MAILER = {"0": "Tidak Ada", **dict.fromkeys("DFHLZ", "Halaman Utama"), **dict.fromkeys("ACJPX", "Halaman Dalam")}


def muat(nama):
    MENTAH.mkdir(parents=True, exist_ok=True)
    f = MENTAH / nama
    if not f.exists():
        print("Mengunduh", nama)
        urlretrieve(SUMBER + nama, f)
    return next(iter(pyreadr.read_r(str(f)).values()))


def data_mentah():
    """Kembalikan (products, promotions, transactions) dengan tipe data yang sama seperti berkas Excel proyek."""
    produk, promo, tx = muat("products.rda"), muat("promotions_sample.rda"), muat("transactions.rds")
    for t in (produk, promo, tx):
        for k in t.columns:
            if k.endswith("_id"):
                t[k] = pd.to_numeric(t[k]).astype("int64")  # sebagian ID tersimpan sebagai "9e+05"
            elif isinstance(t[k].dtype, pd.CategoricalDtype):
                t[k] = t[k].astype(object)
    tx["quantity"], tx["week"], promo["week"] = tx["quantity"].astype("int64"), tx["week"].astype("int64"), promo["week"].astype("int64")
    # waktu pada sumber disimpan dalam UTC, sedangkan proyek memakai waktu setempat (Amerika bagian timur)
    tx["transaction_timestamp"] = (pd.to_datetime(tx["transaction_timestamp"]).dt.tz_localize("UTC")
                                   .dt.tz_convert("America/New_York").dt.tz_localize(None).astype("datetime64[ns]"))
    return produk, promo, tx


def siapkan():
    """Gabungkan transaksi, promosi, dan produk menjadi satu baris per produk-toko-minggu."""
    produk, promo, tx = data_mentah()
    alur = [("Transaksi mentah", len(tx))]
    pasangan = promo[["product_id", "store_id"]].drop_duplicates()
    tx = tx.merge(pasangan, on=["product_id", "store_id"])
    alur.append(("Produk-toko yang ada di data promosi", len(tx)))
    tx["bulan"] = tx["transaction_timestamp"].dt.month
    df = tx.groupby(KUNCI, as_index=False).agg(qty=("quantity", "sum"), sales=("sales_value", "sum"),
                                              retail_disc=("retail_disc", "sum"), bulan=("bulan", "min"))
    df = df.merge(promo, on=KUNCI, how="left").merge(produk[["product_id", "department", "product_category"]], on="product_id", how="left")
    alur.append(("Observasi produk-toko-minggu", len(df)))
    for k, peta, baru in [("display_location", DISPLAY, "posisi_display"), ("mailer_location", MAILER, "posisi_mailer")]:
        df[baru] = df[k].astype(object).fillna("0").map(peta)
    df["display"], df["mailer"] = (df["posisi_display"] != "Tidak Ada").astype(int), (df["posisi_mailer"] != "Tidak Ada").astype(int)
    df["promo"] = ((df["display"] + df["mailer"]) > 0).astype(int)
    df["jenis"] = np.select([(df.display == 1) & (df.mailer == 1), df.display == 1, df.mailer == 1], [JENIS[3], JENIS[1], JENIS[2]], JENIS[0])
    df["diskon"] = df["retail_disc"] / (df["sales"] + df["retail_disc"]).replace(0, np.nan)
    df = df[(df["qty"] > 0) & (df["sales"] > 0)].dropna(subset=["diskon"]).copy()
    alur.append(("Siap dianalisis (penjualan di atas nol)", len(df)))
    n = df["department"].value_counts()
    df["dept"] = df["department"].where(df["department"].map(n) >= 50, "LAINNYA")
    return df, pd.DataFrame(alur, columns=["Tahap", "Baris"])


def uji(df):
    """Uji nonparametrik (qty tidak berdistribusi normal)."""
    baris = []

    def kw(kolom, nilai, nama):
        h, p = stats.kruskal(*[g[nilai] for _, g in df.groupby(kolom)])
        baris.append([nama, "Kruskal-Wallis", h, p, h / (len(df) - 1)])

    def mw(kolom, nama):
        a, b = df[df[kolom] == 1]["qty"], df[df[kolom] == 0]["qty"]
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        baris.append([nama, "Mann-Whitney", u, p, 2 * u / (len(a) * len(b)) - 1])

    kw("jenis", "diskon", "Diskon antarjenis promosi")
    kw("jenis", "qty", "Unit terjual antarjenis promosi")
    mw("promo", "Ada promosi atau tidak")
    mw("display", "Ada display atau tidak")
    mw("mailer", "Ada mailer atau tidak")
    kw("posisi_display", "qty", "Posisi display")
    kw("posisi_mailer", "qty", "Posisi mailer")
    ps = df.pivot_table(index=["product_id", "store_id"], columns="promo", values="qty", aggfunc="mean").dropna()
    w, p = stats.wilcoxon(ps[1], ps[0])
    baris.append([f"Produk yang sama, minggu promosi atau tidak ({len(ps)} pasang)", "Wilcoxon", w, p, (ps[1] - ps[0]).mean()])
    dunn = {k: sp.posthoc_dunn(df, val_col="qty", group_col=k, p_adjust="bonferroni") for k in ["jenis", "posisi_mailer"]}
    return pd.DataFrame(baris, columns=["Pertanyaan", "Uji", "Statistik", "p", "Ukuran_efek"]), dunn


KONTROL = " + C(store_id) + C(dept) + C(bulan)"
RUMUS = {
    "Model 1": 'qty ~ C(jenis, Treatment("No Promotion"))' + KONTROL,
    "Model 2": 'qty ~ C(jenis, Treatment("No Promotion")) + diskon' + KONTROL,
    "Model 3": 'qty ~ C(posisi_display, Treatment("Tidak Ada")) + C(posisi_mailer, Treatment("Tidak Ada")) + display:mailer + diskon' + KONTROL,
}


def poisson_klaster(rumus, data):
    """Regresi Poisson dengan standard error klaster per produk (produk yang sama muncul di banyak minggu)."""
    klaster = pd.factorize(data["product_id"])[0]
    return smf.glm(rumus, data=data, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds={"groups": klaster})


def model(df):
    """Tiga model Poisson; p-value quasi-Poisson disertakan sebagai pembanding."""
    hasil, info = [], []
    for nama, r in RUMUS.items():
        utama = poisson_klaster(r, df)
        quasi = smf.glm(r, data=df, family=sm.families.Poisson()).fit(scale="X2")
        ci = utama.conf_int()
        for k in utama.params.index:
            if any(t in k for t in ("jenis", "posisi", "display:mailer", "diskon")):
                f = 0.1 if k == "diskon" else 1          # diskon dibaca per 10 poin persen
                e = lambda v: (np.exp(f * v) - 1) * 100
                label = k.split("[T.")[-1].rstrip("]") if "[T." in k else {"diskon": "Diskon +10 poin persen", "display:mailer": "Interaksi display x mailer"}[k]
                label = {"posisi_display": "Display: ", "posisi_mailer": "Mailer: "}.get(next((t for t in ("posisi_display", "posisi_mailer") if t in k), ""), "") + label
                hasil.append([nama, label, e(utama.params[k]), e(ci.loc[k, 0]), e(ci.loc[k, 1]), utama.pvalues[k], quasi.pvalues[k]])
        info.append([nama, utama.aic, quasi.scale])
    return (pd.DataFrame(hasil, columns=["Model", "Faktor", "Efek_persen", "CI_bawah", "CI_atas", "p", "p_quasi_poisson"]),
            pd.DataFrame(info, columns=["Model", "AIC", "Dispersi"]))


def departemen(df):
    """Respons per departemen: selisih mentah dan efek setelah diskon, toko, dan bulan dikontrol."""
    baris = []
    for d, g in df.groupby("dept"):
        a, b = g[g.promo == 1]["qty"], g[g.promo == 0]["qty"]
        if min(len(a), len(b)) < 20:
            continue
        m = poisson_klaster("qty ~ promo + diskon + C(store_id) + C(bulan)", g)
        lo, hi = m.conf_int().loc["promo"]
        baris.append([d, len(a), len(b), (a.mean() / b.mean() - 1) * 100, stats.mannwhitneyu(a, b, alternative="two-sided")[1],
                      (np.exp(m.params["promo"]) - 1) * 100, (np.exp(lo) - 1) * 100, (np.exp(hi) - 1) * 100, m.pvalues["promo"]])
    t = pd.DataFrame(baris, columns=["Departemen", "n_promo", "n_tanpa", "Selisih_persen", "p_selisih", "Efek_persen", "CI_bawah", "CI_atas", "p"])
    t["p_selisih_bonferroni"], t["p_bonferroni"] = (t["p_selisih"] * len(t)).clip(upper=1), (t["p"] * len(t)).clip(upper=1)
    return t.sort_values("Efek_persen", ascending=False)


def penjualan():
    """Pendapatan seluruh transaksi (457 toko) per departemen dan kategori, serta per bulan."""
    produk, _, tx = data_mentah()
    tx = tx.merge(produk[["product_id", "department", "product_category"]], on="product_id", how="left")
    tx["product_category"] = tx["product_category"].fillna("TANPA KATEGORI")
    tx["department"] = tx["department"].fillna("TANPA DEPARTEMEN")
    tx["bulan"] = tx["transaction_timestamp"].dt.month
    ringkas = dict(pendapatan=("sales_value", "sum"), transaksi=("basket_id", "nunique"))
    return (tx.groupby(["department", "product_category"], as_index=False).agg(**ringkas).round(2),
            tx.groupby(["department"], as_index=False).agg(**ringkas).round(2).sort_values("pendapatan", ascending=False),
            tx.groupby(["department", "bulan"], as_index=False).agg(pendapatan=("sales_value", "sum")).round(2))


def koefisien_simulator(df):
    """Koefisien Model 3 beserta matriks kovariansinya, dipakai simulator promosi di dashboard."""
    m = poisson_klaster(RUMUS["Model 3"], df)
    pilih = [k for k in m.params.index if any(t in k for t in ("posisi", "display:mailer", "diskon"))]
    nama = [("display|" if "posisi_display" in k else "mailer|") + k.split("[T.")[1].rstrip("]") if "[T." in k else k for k in pilih]
    t = m.cov_params().loc[pilih, pilih].set_axis(nama, axis=1)
    t.insert(0, "koefisien", m.params[pilih])
    return t.set_axis(nama).rename_axis("faktor").reset_index()


if __name__ == "__main__":
    HASIL.mkdir(exist_ok=True)
    df, alur = siapkan()
    df[KUNCI + ["bulan", "qty", "sales", "diskon", "jenis", "posisi_display", "posisi_mailer", "promo", "dept", "product_category"]].to_csv(AKAR / "data" / "data_analisis.csv", index=False)
    ringkas = df.groupby("jenis").agg(Observasi=("qty", "size"), Rata_unit=("qty", "mean"), Rata_diskon=("diskon", "mean")).loc[JENIS].reset_index()
    tabel_uji, dunn = uji(df)
    efek, info = model(df)
    kategori, jual_dept, bulanan = penjualan()
    for nama, t in {"alur_data": alur, "ringkasan_jenis": ringkas, "uji_hipotesis": tabel_uji, "efek_model": efek, "info_model": info,
                    "per_departemen": departemen(df), "simulator": koefisien_simulator(df),
                    "pendapatan_kategori": kategori, "pendapatan_departemen": jual_dept, "pendapatan_bulanan": bulanan}.items():
        t.to_csv(HASIL / f"{nama}.csv", index=False)
        print(f"\n== {nama}\n", t.round(4).to_string(index=False))
    for k, t in dunn.items():
        t.to_csv(HASIL / f"dunn_{k}.csv")
        print(f"\n== dunn {k}\n", t.round(4))
