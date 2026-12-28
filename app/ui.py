"""Fungsi tampilan yang dipakai di semua halaman."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

COKELAT, SEDANG, MUDA, HIJAU, ABU, TEKS, GARIS = "#8A4520", "#A9683C", "#D8BFA8", "#1F6B66", "#B8AEA5", "#2B1D16", "#EFE8E0"


def fmt(x, d=0):
    """Angka gaya Indonesia: 1.234,5"""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def efek(x):
    return ("+" if x >= 0 else "−") + fmt(abs(x), 1) + "%"


def dolar(x):
    return "$" + (fmt(x / 1e6, 2) + " juta" if x >= 1e6 else fmt(x / 1e3, 1) + " ribu" if x >= 1e3 else fmt(x))


def nilai_p(p):
    return "p < 0,001" if p < 0.001 else "p < 0,01" if p < 0.01 else "p = " + fmt(p, 3)


def bagian(teks):
    st.header(teks, anchor=False)


def catatan(teks):
    st.markdown(f'<div class="catatan">{teks}</div>', unsafe_allow_html=True)


def angka(isi):
    """Panel angka utama: (label, nilai, keterangan, penting?). Nilai penting berwarna hijau."""
    st.markdown('<div class="angka">' + "".join(f'<div><span>{a}</span><b class="{"h" if p else ""}">{b}</b><small>{c}</small></div>'
                                                for a, b, c, p in isi) + "</div>", unsafe_allow_html=True)


def dua_kotak(kiri, kanan):
    """Dua kotak berisi daftar: (judul, [poin], warna)."""
    st.markdown('<div class="dua">' + "".join(f'<div class="kotak" style="--w:{w}"><h3>{j}</h3><ul>' + "".join(f"<li>{i}</li>" for i in isi) + "</ul></div>"
                                              for j, isi, w in (kiri, kanan)) + "</div>", unsafe_allow_html=True)


def tampil(tempat, fig, judul, h=360, xjudul=""):
    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
                      title=dict(text=judul, x=0.025, xanchor="left", font=dict(size=17, color=TEKS, weight=700)),
                      margin=dict(t=62, r=26, b=58 if xjudul else 34, l=18), separators=",.",
                      font=dict(family="Source Sans, Source Sans Pro, Segoe UI, sans-serif", color=TEKS, size=14),
                      legend=dict(orientation="h", y=1.0, yanchor="bottom", x=1, xanchor="right", itemsizing="constant"))
    fig.update_xaxes(title=xjudul, title_font_size=14, gridcolor=GARIS, zerolinecolor="#8A7C71", automargin=True)
    fig.update_yaxes(automargin=True, ticklabelstandoff=6, gridcolor=GARIS)
    tempat.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def batang(label, nilai, teks, warna=COKELAT, ruang=1.25):
    """Batang mendatar; urutan label dari atas ke bawah."""
    fig = go.Figure(go.Bar(y=list(label)[::-1], x=list(nilai)[::-1], text=list(teks)[::-1], orientation="h",
                           textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>",
                           marker_color=warna if isinstance(warna, str) else list(warna)[::-1]))
    fig.update_xaxes(visible=False, range=[0, max(max(nilai), 1e-9) * ruang])
    fig.update_yaxes(showgrid=False)
    fig.update_layout(bargap=0.35, barcornerradius=4)
    return fig


def peta_pendapatan(t):
    """Peta kotak: luas dan warna menunjukkan pendapatan. t punya kolom department, product_category, pendapatan."""
    dept = t.groupby("department")["pendapatan"].sum()
    akar, total = "Semua departemen", dept.sum()
    ids = [akar] + list(dept.index) + list(t["department"] + "/" + t["product_category"])
    nilai = [total] + list(dept) + list(t["pendapatan"])
    maks = t.groupby("department")["pendapatan"].max()
    warna = lambda v, m: next(w for batas, w in [(0.6, "#5A2D16"), (0.2, "#8A4520"), (0.1, "#A9683C"), (0.04, "#D8BFA8"), (-9e9, "#EADDD0")] if v / m >= batas)
    fig = go.Figure(go.Treemap(
        ids=ids, labels=[akar] + list(dept.index) + list(t["product_category"]), parents=[""] + [akar] * len(dept) + list(t["department"]), values=nilai,
        branchvalues="total", maxdepth=2, customdata=[[dolar(v), fmt(100 * v / total, 1)] for v in nilai],
        texttemplate="<b>%{label}</b><br>%{customdata[0]}<br>%{customdata[1]}%", hovertemplate="%{label}<br>%{customdata[0]} (%{customdata[1]}%)<extra></extra>",
        marker=dict(colors=["#FFFFFF"] + [warna(v, dept.max()) for v in dept] + [warna(v, maks[d]) for d, v in zip(t["department"], t["pendapatan"])],
                    line=dict(color="#FFFFFF", width=2)),
        pathbar=dict(visible=True, thickness=26, side="bottom"), tiling=dict(pad=0), textfont=dict(size=14)))
    fig.update_layout(uniformtext=dict(minsize=10, mode="hide"))
    return fig


def peringkat(t, sorot, n=8):
    """Peringkat pendapatan departemen dengan jalur latar; departemen yang disorot berwarna hijau."""
    x, total = t.head(n).iloc[::-1], t["pendapatan"].sum()
    maks = x["pendapatan"].max()
    fig = go.Figure(go.Bar(y=x["department"], x=[maks] * len(x), orientation="h", marker_color="#F1ECE6", hoverinfo="skip", showlegend=False))
    fig.add_bar(y=x["department"], x=x["pendapatan"], orientation="h", showlegend=False,
                marker_color=[HIJAU if d == sorot else COKELAT if v == maks else SEDANG for d, v in zip(x["department"], x["pendapatan"])],
                customdata=[f"{dolar(v)} ({fmt(100 * v / total, 1)}%)" for v in x["pendapatan"]], hovertemplate="%{y}: %{customdata}<extra></extra>")
    for d, v in zip(x["department"], x["pendapatan"]):
        fig.add_annotation(x=maks * 1.03, y=d, text=f"<b>{fmt(100 * v / total, 1)}%</b>", showarrow=False, xanchor="left")
    fig.update_layout(barmode="overlay", bargap=0.38, barcornerradius=6)
    fig.update_xaxes(visible=False, range=[0, maks * 1.14])
    fig.update_yaxes(showgrid=False)
    return fig


def bulanan(m):
    """Garis pendapatan per bulan dengan bulan tertinggi diberi label. m = Series berindeks 1..12."""
    nama, puncak = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"], int(m.idxmax()) - 1
    fig = go.Figure(go.Scatter(x=nama, y=m, mode="lines+markers", fill="tozeroy", fillcolor="rgba(138,69,32,.13)", line=dict(color=COKELAT, width=3),
                               marker=dict(size=7), customdata=[dolar(v) for v in m], hovertemplate="%{x}: %{customdata}<extra></extra>"))
    fig.add_annotation(x=nama[puncak], y=m.max(), text=f"<b>{dolar(m.max())}</b>", showarrow=False, yshift=17)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(tickprefix="$", tickformat="~s", range=[0, m.max() * 1.2], nticks=5)
    return fig


def interval(t, label, p):
    """Titik = estimasi, garis = selang kepercayaan 95%. Hijau bila signifikan."""
    t, fig = t.sort_values("Efek_persen"), go.Figure()
    for nama, warna, g in [("Signifikan", HIJAU, t[t[p] < 0.05]), ("Tidak signifikan", ABU, t[t[p] >= 0.05])]:
        if g.empty:
            continue
        fig.add_scatter(x=g["Efek_persen"], y=g[label], mode="markers+text", name=nama, marker=dict(size=11, color=warna), showlegend=True,
                        text=[efek(v) for v in g["Efek_persen"]], textposition="top center",
                        error_x=dict(type="data", symmetric=False, array=g["CI_atas"] - g["Efek_persen"],
                                     arrayminus=g["Efek_persen"] - g["CI_bawah"], color=warna, thickness=2.5, width=0),
                        customdata=[f"{efek(a)} sampai {efek(b)}, {nilai_p(q)}" for a, b, q in zip(g["CI_bawah"], g["CI_atas"], g[p])],
                        hovertemplate="%{y}: %{text}<br>%{customdata}<extra></extra>")
    fig.update_yaxes(categoryorder="array", categoryarray=list(t[label]), range=[-0.6, len(t) - 0.3], showgrid=False)
    fig.update_xaxes(ticksuffix="%", zeroline=True, zerolinewidth=1.5)
    return fig


def tabel(t):
    st.dataframe(pd.DataFrame(t), hide_index=True, width="stretch")
