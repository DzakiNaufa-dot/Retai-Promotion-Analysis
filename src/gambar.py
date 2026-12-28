"""Membuat grafik README dari tabel di hasil/. Jalankan setelah src/analisis.py."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
H, G = AKAR / "hasil", AKAR / "figures"
G.mkdir(exist_ok=True)
HIJAU, ORANYE, ABU, TINTA, REDUP = "#155D41", "#E4572E", "#a8a7a2", "#0b0b0b", "#52514e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.edgecolor": "#d5d4cf", "xtick.color": REDUP, "ytick.color": TINTA,
                     "axes.labelcolor": REDUP, "ytick.left": False, "axes.titlelocation": "left", "axes.titlesize": 12})
ID = {"Display Only": "Display saja", "Mailer Only": "Mailer saja", "Display and Mailer": "Display + mailer", "No Promotion": "Tanpa promosi"}
fmt = lambda v: f"{v:+.1f}%".replace(".", ",").replace("-", "−")


def simpan(fig, nama):
    fig.savefig(G / nama, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def interval(ax, t, label, p):
    """Titik = efek, garis = selang kepercayaan 95%; hijau bila signifikan."""
    for i, (_, r) in enumerate(t.iterrows()):
        w = HIJAU if r[p] < 0.05 else ABU
        ax.plot([r.CI_bawah, r.CI_atas], [i, i], color=w, lw=2, solid_capstyle="round")
        ax.plot(r.Efek_persen, i, "o", color=w, ms=9, mec="white", mew=1.5)
        ax.annotate(fmt(r.Efek_persen), (r.Efek_persen, i), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9.5, color=TINTA)
    ax.axvline(0, color="#8b8a85", lw=1)
    ax.set_yticks(range(len(t)), t[label]); ax.set_ylim(-0.6, len(t) - 0.3)
    ax.plot([], [], "o-", color=HIJAU, label="Signifikan"); ax.plot([], [], "o-", color=ABU, label="Tidak signifikan")
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)


efek = pd.read_csv(H / "efek_model.csv")
jenis = pd.read_csv(H / "ringkasan_jenis.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 3.9), gridspec_kw={"wspace": 0.38})
j = jenis.set_index("jenis").loc[["No Promotion", "Display Only", "Mailer Only", "Display and Mailer"]].iloc[::-1]
a.barh([ID[k] for k in j.index], j.Rata_diskon * 100, height=0.5, color=["#A86412" if k == "No Promotion" else HIJAU for k in j.index])
for i, v in enumerate(j.Rata_diskon * 100):
    a.text(v + 0.6, i, f"{v:.1f}%".replace(".", ","), va="center")
a.set_title("Mailer cenderung disertai diskon besar"); a.set_xlabel("Rata-rata potongan harga (%)"); a.set_xlim(0, 38)
for i, k in enumerate(["Display and Mailer", "Mailer Only", "Display Only"]):
    x1, x2 = [efek[(efek.Model == m) & (efek.Faktor == k)].Efek_persen.iloc[0] for m in ("Model 1", "Model 2")]
    b.plot([x1, x2], [i, i], color="#d5d4cf", lw=2, zorder=1)
    b.plot(x1, i, "o", color=HIJAU, ms=10, mec="white"); b.plot(x2, i, "o", color=ORANYE, ms=10, mec="white")
    b.text(x1 + 0.5, i, fmt(x1), va="center"); b.text(x2 - 0.5, i, fmt(x2), va="center", ha="right")
b.set_xticks(range(0, 20, 5)); b.set_yticks(range(3), ["Display + mailer", "Mailer saja", "Display saja"]); b.set_ylim(-0.5, 2.5); b.set_xlim(-1, 19)
b.set_title("Efek promosi mengecil setelah diskon dikontrol"); b.set_xlabel("Perubahan unit terjual dibanding tanpa promosi (%)")
b.plot([], [], "o", color=HIJAU, label="Tanpa kontrol diskon"); b.plot([], [], "o", color=ORANYE, label="Dengan kontrol diskon")
b.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
simpan(fig, "01_diskon_dan_efek_promosi.png")

t = efek[(efek.Model == "Model 3") & ~efek.Faktor.str.contains("Diskon")].sort_values("Efek_persen")
fig, ax = plt.subplots(figsize=(9, 4.4)); interval(ax, t, "Faktor", "p")
ax.set_title("Hanya mailer halaman utama yang signifikan"); ax.set_xlabel("Perubahan unit terjual (%), titik = estimasi, garis = selang kepercayaan 95%")
simpan(fig, "02_posisi_promosi.png")

d = pd.read_csv(H / "per_departemen.csv").sort_values("Efek_persen")
fig, ax = plt.subplots(figsize=(9, 5.6)); interval(ax, d, "Departemen", "p_bonferroni")
ax.set_title("Setelah diskon dikontrol, hanya MEAT yang tetap signifikan")
ax.set_xlabel("Efek promosi pada unit terjual (%), selang kepercayaan 95%; signifikansi memakai koreksi Bonferroni")
simpan(fig, "03_departemen.png")
