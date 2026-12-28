"""Komponen tampilan yang dipakai ulang di semua halaman."""
from base64 import b64encode
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ASET = Path(__file__).resolve().parent / "assets"
HIJAU, COKELAT, KARAMEL, ABU, TINTA, GARIS = "#155D41", "#4B271C", "#A86412", "#8F8A84", "#33241C", "#E6DFCB"


def fmt(x, d=0):
    """Angka gaya Indonesia: 1.234,5"""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def efek(x):
    return ("+" if x >= 0 else "−") + fmt(abs(x), 1) + "%"


def nilai_p(p):
    return "p < 0,001" if p < 0.001 else "p = " + fmt(p, 3)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def hero(judul, sub):
    html(f'<div class="hero"><h1>{judul}</h1><p>{sub}</p></div>')


def gaya():
    """Pasang CSS dan huruf Poppins dari berkas lokal."""
    huruf = "".join(f"@font-face{{font-family:Poppins;font-weight:{w};src:url(data:font/woff2;base64,"
                    f"{b64encode((ASET / 'font' / f'poppins-latin-{w}-normal.woff2').read_bytes()).decode()}) format('woff2');}}"
                    for w in (400, 600, 700))
    html(f"<style>{huruf}{(ASET / 'style.css').read_text(encoding='utf-8')}</style>")


def simpulan(teks):
    html(f'<div class="simpulan">{teks}</div>')


def baris(isi, kolom):
    html(f'<div class="baris b{kolom}">' + "".join(isi) + "</div>")


def kotak(judul, isi, warna=HIJAU):
    return f'<div class="kotak" style="--w:{warna}"><div class="jdl">{judul}</div>{isi}</div>'


def angka(nilai, label, sub=""):
    return f'<div class="angka"><div class="val">{nilai}</div><div class="lbl">{label}</div><div class="sub">{sub}</div></div>'


def kartu(judul, sebelum, sesudah, ket):
    return (f'<div class="kartu"><div class="kepala">{judul}</div><div class="nilai"><span class="a">{sebelum}</span> → '
            f'<span class="z">{sesudah}</span></div><div class="ket">{ket}</div></div>')


def corong(tahap, jumlah):
    """Corong penyaringan data; lebar hanya menandai urutan, bukan skala jumlah."""
    lebar = [92, 76, 60, 50]
    html('<div class="corong">' + "".join(f'<div style="width:{w}%"><b>{fmt(n)}</b>{t}</div>' for w, t, n in zip(lebar, tahap, jumlah)) + "</div>")


def catatan(teks):
    html(f'<div class="catatan">{teks}</div>')


def judul_bagian(teks):
    html(f'<div class="judul-bagian">{teks}</div>')


def tampil(tempat, fig, judul, h=360, xjudul=""):
    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
                      title=dict(text=judul, x=0.03, xanchor="left", font=dict(size=17, color=HIJAU, weight=700)),
                      margin=dict(t=62, r=28, b=56, l=20), separators=",.", hoverlabel=dict(bgcolor=COKELAT, font_color="#fff"),
                      font=dict(family="Poppins, Segoe UI, sans-serif", color=TINTA, size=13),
                      legend=dict(orientation="h", y=-0.24, yanchor="top", x=0, itemsizing="constant"))
    fig.update_xaxes(title=xjudul, title_font_size=14, gridcolor=GARIS, zerolinecolor="#8B7F72", automargin=True)
    fig.update_yaxes(showgrid=False, automargin=True, ticklabelstandoff=6)
    tempat.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def batang(label, nilai, teks, warna=HIJAU):
    """Batang mendatar; urutan label dari atas ke bawah."""
    fig = go.Figure(go.Bar(y=list(label)[::-1], x=list(nilai)[::-1], text=list(teks)[::-1], orientation="h",
                           textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>",
                           marker_color=warna if isinstance(warna, str) else list(warna)[::-1]))
    fig.update_xaxes(visible=False, range=[0, max(nilai) * 1.25])
    fig.update_layout(bargap=0.4)
    return fig


def interval(t, label, p):
    """Titik = estimasi, garis = selang kepercayaan 95%. Hijau bila signifikan."""
    t, fig = t.sort_values("Efek_persen"), go.Figure()
    for nama, warna, g in [("Signifikan", HIJAU, t[t[p] < 0.05]), ("Tidak signifikan", ABU, t[t[p] >= 0.05])]:
        fig.add_scatter(x=g["Efek_persen"], y=g[label], mode="markers+text", name=nama, marker=dict(size=12, color=warna),
                        text=[efek(v) for v in g["Efek_persen"]], textposition="top center",
                        error_x=dict(type="data", symmetric=False, array=g["CI_atas"] - g["Efek_persen"],
                                     arrayminus=g["Efek_persen"] - g["CI_bawah"], color=warna, thickness=2.5, width=0),
                        customdata=[f"{efek(a)} sampai {efek(b)}, {nilai_p(q)}" for a, b, q in zip(g["CI_bawah"], g["CI_atas"], g[p])],
                        hovertemplate="%{y}: %{text}<br>%{customdata}<extra></extra>")
    fig.update_yaxes(categoryorder="array", categoryarray=list(t[label]), range=[-0.6, len(t) - 0.3])
    fig.update_xaxes(ticksuffix="%", zeroline=True, zerolinewidth=1.5)
    return fig


def tabel(t):
    st.dataframe(pd.DataFrame(t), hide_index=True, width="stretch")
