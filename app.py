import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =====================================================
# KONFIGURASI HALAMAN
# =====================================================
st.set_page_config(page_title="Zomato Delivery Analytics", layout="wide")

# Palet warna
RED, AMBER, TEAL, NAVY, PLUM = "#E23744", "#F4A259", "#2A9D8F", "#264653", "#6D597A"
INK, MUTED, LINE = "#1B1F2A", "#6B7280", "#EFE8DD"
RISK = [[0, TEAL], [0.5, AMBER], [1, RED]]          # cepat -> lambat
PALETTE = [RED, NAVY, AMBER, TEAL, PLUM, "#E76F51"]
FONT = "Plus Jakarta Sans, Segoe UI, Arial, sans-serif"

SLOT_ORDER = ["Pagi", "Siang", "Sore", "Malam (Dinner Rush)", "Larut Malam"]
TRAFFIC_ORDER = ["Low", "Medium", "High", "Jam"]
DAY_ORDER = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
DAY_MAP = dict(zip(
    ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], DAY_ORDER))

# =====================================================
# CSS
# =====================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
.stApp { font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif; }
.block-container { padding-top: 3.4rem; padding-bottom: 3rem; max-width: 1280px; }
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

/* Sidebar */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #1B1F2A 0%, #22303C 55%, #264653 100%); }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p,
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #F1ECE4 !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.15); }
.brand { padding: 6px 0 18px; }
.brand .b1 { font-size: 1.5rem; font-weight: 800; color: #fff; letter-spacing: -.5px; line-height: 1; }
.brand .b1 span { color: #E23744; }
.brand .b2 { font-size: .74rem; letter-spacing: .16em; text-transform: uppercase; color: #9FB3BE; margin-top: 6px; }
.side-label { font-size: .72rem; letter-spacing: .14em; text-transform: uppercase; color: #F4A259; font-weight: 700; margin: 4px 0 8px; }

/* Hero */
.hero { position: relative; overflow: hidden; border-radius: 22px; padding: 36px 42px; color: #fff;
  background: linear-gradient(120deg, #E23744 0%, #B5295B 45%, #264653 100%);
  box-shadow: 0 12px 32px rgba(226,55,68,.25); }
.hero::after { content: ""; position: absolute; right: -60px; top: -80px; width: 320px; height: 320px; border-radius: 50%;
  background: radial-gradient(circle, rgba(255,255,255,.22), rgba(255,255,255,0) 70%); }
.hero, .hero div, .hero p { color: #fff; }
.hero .kicker { font-size: .74rem; letter-spacing: .2em; text-transform: uppercase; opacity: .85; font-weight: 700; }
.hero .title { font-size: 2.2rem; font-weight: 800; letter-spacing: -.8px; line-height: 1.15; margin: 8px 0 8px; }
.hero .desc { max-width: 760px; opacity: .92; font-size: .98rem; line-height: 1.55; margin: 0; }
.pill { display: inline-block; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.3);
  padding: 5px 14px; border-radius: 999px; font-size: .78rem; font-weight: 600; margin: 16px 8px 0 0; }

/* KPI */
.kpi { background: #fff; border-radius: 16px; padding: 18px 20px 16px; border: 1px solid #EFE8DD;
  border-top: 5px solid var(--accent); box-shadow: 0 2px 14px rgba(27,31,42,.06); margin-top: 18px; }
.kpi-label { font-size: .72rem; letter-spacing: .09em; text-transform: uppercase; color: #6B7280; font-weight: 700; }
.kpi-value { font-size: 1.95rem; font-weight: 800; color: #1B1F2A; letter-spacing: -.5px; margin: 4px 0 2px; }
.kpi-sub { font-size: .8rem; color: #6B7280; }
.good { color: #2A9D8F; font-weight: 700; } .bad { color: #E23744; font-weight: 700; }

/* Section & callout */
.sec { display: flex; align-items: center; gap: 12px; margin: 26px 0 2px; }
.sec .bar { width: 6px; height: 26px; border-radius: 4px; background: var(--c); }
.sec .t { font-size: 1.3rem; font-weight: 800; color: #1B1F2A; letter-spacing: -.3px; }
.sec-sub { color: #6B7280; margin: 0 0 14px 18px; font-size: .9rem; }
.callout { background: var(--tint); border-left: 5px solid var(--c); border-radius: 12px; padding: 14px 18px;
  margin: 16px 0 4px; color: #1B1F2A; font-size: .93rem; line-height: 1.6; }
.callout .tag { display: block; color: var(--c); font-size: .72rem; letter-spacing: .12em; text-transform: uppercase;
  font-weight: 800; margin-bottom: 4px; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid #E5DED3; }
.stTabs [data-baseweb="tab"] { height: 46px; padding: 0 18px; font-weight: 700; color: #6B7280; }
.stTabs [aria-selected="true"] { color: #E23744; }

/* Chart card */
[data-testid="stPlotlyChart"] { background: #fff; border-radius: 16px; border: 1px solid #EFE8DD;
  box-shadow: 0 2px 14px rgba(27,31,42,.06); overflow: hidden; padding: 4px; }
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
[data-testid="stExpander"] { background: #fff; border-radius: 14px; border: 1px solid #EFE8DD; }

/* Insight cards */
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(290px, 100%), 1fr)); gap: 16px; }
.icard { background: #fff; border-radius: 16px; padding: 18px 20px; border: 1px solid #EFE8DD;
  box-shadow: 0 2px 14px rgba(27,31,42,.06); }
.icard .num { display: inline-flex; align-items: center; justify-content: center; width: 32px; height: 32px;
  border-radius: 50%; background: var(--c); color: #fff; font-weight: 800; font-size: .9rem; margin-bottom: 10px; }
.icard .h { font-size: 1rem; font-weight: 800; color: #1B1F2A; margin-bottom: 6px; }
.icard .p { font-size: .88rem; color: #4B5563; line-height: 1.55; }
.reco { display: flex; gap: 12px; align-items: flex-start; background: #fff; border-radius: 14px;
  padding: 14px 16px; border: 1px solid #EFE8DD; box-shadow: 0 2px 14px rgba(27,31,42,.04); }
.reco .dot { width: 11px; height: 11px; border-radius: 50%; margin-top: 6px; background: var(--c); flex: none; }
.reco .p { font-size: .9rem; color: #1B1F2A; line-height: 1.5; }
.foot { text-align: center; color: #9CA3AF; font-size: .8rem; margin-top: 34px; }
/* Responsif mobile */
@media (max-width: 768px) {
  .block-container { padding: 3rem 1rem 2.5rem; }
  .hero { padding: 24px 22px; border-radius: 18px; }
  .hero .title { font-size: 1.55rem; }
  .hero .desc { font-size: .9rem; }
  .pill { margin: 12px 6px 0 0; font-size: .72rem; padding: 4px 11px; }
  .kpi { margin-top: 12px; padding: 14px 16px; }
  .kpi-value { font-size: 1.6rem; }
  .sec .t { font-size: 1.1rem; }
  .sec-sub { font-size: .84rem; }
  .callout { font-size: .88rem; padding: 12px 14px; }
  .grid { grid-template-columns: 1fr; }
  .stTabs [data-baseweb="tab"] { padding: 0 12px; height: 42px; font-size: .88rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# =====================================================
# HELPER TAMPILAN
# =====================================================
def idn(x, d=1):
    """Format angka gaya Indonesia: 45.584 dan 26,3."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def section(title, sub, color=RED):
    st.markdown(
        f'<div class="sec" style="--c:{color}"><div class="bar"></div><div class="t">{title}</div></div>'
        f'<div class="sec-sub">{sub}</div>',
        unsafe_allow_html=True,
    )


def callout(text, label="Temuan", color=RED, tint="#FDECEE"):
    st.markdown(
        f'<div class="callout" style="--c:{color};--tint:{tint}"><span class="tag">{label}</span>{text}</div>',
        unsafe_allow_html=True,
    )


def kpi(col, label, value, sub, accent):
    col.markdown(
        f'<div class="kpi" style="--accent:{accent}"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def delta_html(diff, unit, higher_is_bad=True):
    if abs(diff) < 0.05:
        return "setara dengan seluruh data"
    bad = (diff > 0) == higher_is_bad
    cls = "bad" if bad else "good"
    return f'<span class="{cls}">{"+" if diff > 0 else "-"}{idn(abs(diff))} {unit}</span> vs seluruh data'


def style(fig, title, h=360, legend=False):
    fig.update_layout(
        title=dict(text=title, x=0.02, xanchor="left", font=dict(size=16, color=INK)),
        height=h, margin=dict(l=18, r=18, t=58, b=18),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family=FONT, color=INK, size=12),
        showlegend=legend, coloraxis_showscale=False,
        hoverlabel=dict(bgcolor=INK, font_color="white", font_family=FONT),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E5DED3", ticks="", title_font=dict(size=12, color=MUTED))
    fig.update_yaxes(gridcolor="#F0EBE3", zeroline=False, ticks="", title_font=dict(size=12, color=MUTED))
    return fig


def bar(data, x, y, title, xl, yl, rng=(18, 48), order=None, suffix="", h=350):
    """Bar chart; warna mengikuti nilai: teal (rendah/cepat) -> merah (tinggi/lambat)."""
    d = data.copy()
    fig = px.bar(d, x=x, y=y, color=y, color_continuous_scale=RISK, range_color=rng,
                 category_orders=order or {}, labels={x: xl, y: yl}, text=y)
    fig.update_traces(texttemplate="%{y:.1f}" + suffix, textposition="outside",
                      cliponaxis=False, marker_line_width=0)
    try:
        fig.update_traces(marker_cornerradius=7)
    except Exception:
        pass
    fig.update_xaxes(type="category")
    fig.update_yaxes(range=[0, float(d[y].max()) * 1.2])
    return style(fig, title, h)


def show(fig):
    st.plotly_chart(fig, config={"displayModeBar": False})


# =====================================================
# LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    data = pd.read_csv("clean_data.csv", parse_dates=["Order_Date"])
    data["Rating_Bin"] = pd.cut(
        data["Delivery_person_Ratings"], [0, 4.0, 4.5, 4.8, 5.0],
        labels=["≤4,0", "4,1-4,5", "4,6-4,8", "4,9-5,0"])
    data["Hari"] = data["Day_of_week"].map(DAY_MAP)
    return data


df = load_data()
BASE_TIME = df["Time_taken_min"].mean()
BASE_LATE = df["Is_Late"].mean() * 100
BASE_DIST = df["Distance_km"].mean()

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.markdown(
    '<div class="brand"><div class="b1">zomato<span>.</span>ops</div>'
    '<div class="b2">Delivery Analytics</div></div>'
    '<div class="side-label">Filter data</div>',
    unsafe_allow_html=True,
)

min_d, max_d = df["Order_Date"].min().date(), df["Order_Date"].max().date()
date_range = st.sidebar.date_input("Rentang tanggal", value=(min_d, max_d), min_value=min_d, max_value=max_d)

city_opts = sorted(df["City"].unique())
cities = st.sidebar.multiselect("Tipe kota", city_opts, default=city_opts)
weather_opts = sorted(df["Weather_conditions"].unique())
weather = st.sidebar.multiselect("Cuaca", weather_opts, default=weather_opts)
traffic = st.sidebar.multiselect("Kepadatan lalu lintas", TRAFFIC_ORDER, default=TRAFFIC_ORDER)
slot_sel = st.sidebar.multiselect("Waktu", SLOT_ORDER, default=SLOT_ORDER)

st.sidebar.markdown("---")
st.sidebar.caption("Definisi telat: waktu kirim lebih dari 32 menit (persentil ke-75).")

f = df[
    df["City"].isin(cities)
    & df["Weather_conditions"].isin(weather)
    & df["Road_traffic_density"].isin(traffic)
    & df["Time_Slot"].isin(slot_sel)
]
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    f = f[(f["Order_Date"] >= pd.to_datetime(date_range[0])) & (f["Order_Date"] <= pd.to_datetime(date_range[1]))]

# =====================================================
# HERO
# =====================================================
st.markdown(
    '<div class="hero"><div class="kicker">Operations Analytics</div>'
    '<div class="title">Dashboard Waktu Pengiriman Zomato</div>'
    '<p class="desc">Faktor yang memengaruhi lama pengiriman, jam dengan keterlambatan tertinggi, '
    'dan dampak karakteristik kurir terhadap kecepatan antar.</p>'
    '<span class="pill">11 Feb - 6 Apr 2022</span><span class="pill">45.584 order</span>'
    '<span class="pill">1.320 kurir</span><span class="pill">Random Forest R² 0,80</span></div>',
    unsafe_allow_html=True,
)

if f.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Ubah filter di sidebar.")
    st.stop()

# =====================================================
# KPI
# =====================================================
k1, k2, k3, k4 = st.columns(4)
kpi(k1, "Total order", idn(len(f), 0), f"{idn(len(f) / len(df) * 100)}% dari seluruh data", RED)
kpi(k2, "Rata-rata waktu kirim", f"{idn(f['Time_taken_min'].mean())} menit",
    delta_html(f["Time_taken_min"].mean() - BASE_TIME, "menit"), AMBER)
kpi(k3, "Pesanan telat", f"{idn(f['Is_Late'].mean() * 100)}%",
    delta_html(f["Is_Late"].mean() * 100 - BASE_LATE, "poin"), TEAL)
kpi(k4, "Rata-rata jarak", f"{idn(f['Distance_km'].mean())} km", "garis lurus (Haversine)", NAVY)

# =====================================================
# TAB
# =====================================================
st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs(["Jam dan Waktu", "Faktor Operasional", "Performa Kurir", "Model ML"])

# ---------- TAB 1 ----------
with tab1:
    section("Kapan keterlambatan paling tinggi?", "Pola waktu pengiriman sepanjang hari dan minggu", RED)
    c1, c2 = st.columns(2)
    with c1:
        hr = (f.groupby("Order_Hour")["Time_taken_min"].mean()
              .reindex(range(24)).reset_index())
        fig = go.Figure(go.Scatter(
            x=hr["Order_Hour"], y=hr["Time_taken_min"], mode="lines+markers",
            line=dict(color=RED, width=3), marker=dict(size=8, color="white", line=dict(color=RED, width=2.5)),
            fill="tozeroy", fillcolor="rgba(226,55,68,.10)", connectgaps=False,
            hovertemplate="Jam %{x}:00<br>%{y:.1f} menit<extra></extra>"))
        fig.update_xaxes(dtick=2, title="Jam order")
        fig.update_yaxes(title="Menit", range=[0, 40])
        show(style(fig, "Rata-rata waktu kirim per jam"))
    with c2:
        lt = f.groupby("Time_Slot", as_index=False)["Is_Late"].mean()
        lt["Is_Late"] *= 100
        show(bar(lt, "Time_Slot", "Is_Late", "Persentase pesanan telat per waktu",
                 "Waktu", "% telat", rng=(0, 40), order={"Time_Slot": SLOT_ORDER}, suffix="%"))
    c3, c4 = st.columns(2)
    with c3:
        dy = f.groupby("Hari", as_index=False)["Time_taken_min"].mean()
        show(bar(dy, "Hari", "Time_taken_min", "Rata-rata waktu kirim per hari",
                 "Hari", "Menit", order={"Hari": DAY_ORDER}))
    with c4:
        sh = f["Time_Slot"].value_counts().reindex(SLOT_ORDER).dropna().reset_index()
        sh.columns = ["Waktu", "Jumlah"]
        fig = px.pie(sh, names="Waktu", values="Jumlah", hole=0.62, color="Waktu",
                     color_discrete_map=dict(zip(SLOT_ORDER, [TEAL, AMBER, PLUM, RED, NAVY])),
                     category_orders={"Waktu": SLOT_ORDER})
        fig.update_traces(textinfo="percent", textfont_size=12, marker=dict(line=dict(color="white", width=3)))
        fig = style(fig, "Proporsi order per waktu", legend=True)
        fig.update_layout(
            legend=dict(orientation="h", yanchor="top", y=-0.02, x=0.5, xanchor="center"),
            margin=dict(l=18, r=18, t=58, b=70),
        )
        show(fig)
    callout("Periode <b>Dinner Rush (17.00-21.59)</b> paling lambat dengan rata-rata 29,6 menit dan "
            "<b>37,7% pesanan telat</b>, sementara menampung 51% seluruh order. Pagi hanya 1,7% telat. "
            "Variasi antar hari kecil (25,2-27,8 menit), jadi <b>jam lebih menentukan daripada hari</b>.",
            "Insight", RED, "#FDECEE")

# ---------- TAB 2 ----------
with tab2:
    section("Faktor apa yang paling memengaruhi waktu pengiriman?", "Warna bergeser dari teal (cepat) ke merah (lambat)", AMBER)
    c1, c2 = st.columns(2)
    with c1:
        md = f.groupby("multiple_deliveries", as_index=False)["Time_taken_min"].mean()
        md["multiple_deliveries"] = md["multiple_deliveries"].astype(int).astype(str)
        show(bar(md, "multiple_deliveries", "Time_taken_min", "Waktu kirim vs pesanan bersamaan",
                 "Jumlah pesanan bersamaan", "Menit"))
    with c2:
        tr = f.groupby("Road_traffic_density", as_index=False)["Time_taken_min"].mean()
        show(bar(tr, "Road_traffic_density", "Time_taken_min", "Waktu kirim vs kepadatan lalu lintas",
                 "Traffic", "Menit", order={"Road_traffic_density": TRAFFIC_ORDER}))
    c3, c4 = st.columns(2)
    with c3:
        fig = px.box(f, x="Weather_conditions", y="Time_taken_min", color="Weather_conditions",
                     color_discrete_sequence=PALETTE, points=False,
                     labels={"Weather_conditions": "Cuaca", "Time_taken_min": "Menit"})
        show(style(fig, "Distribusi waktu kirim per cuaca"))
    with c4:
        fe = f.groupby("Festival", as_index=False)["Time_taken_min"].mean()
        show(bar(fe, "Festival", "Time_taken_min", "Festival vs non-festival", "Festival", "Menit"))
    callout("<b>Pesanan bersamaan</b> adalah faktor terkuat: 0 pesanan rata-rata 22,9 menit, 3 pesanan 47,8 menit. "
            "<b>Festival</b> menaikkan waktu kirim 76% (45,5 vs 25,9 menit). Traffic Jam +45% dibanding Low, "
            "cuaca Cloudy/Fog +32% dibanding Sunny. Jenis pesanan tidak berpengaruh.",
            "Insight", AMBER, "#FEF3E6")

# ---------- TAB 3 ----------
with tab3:
    section("Apakah karakteristik kurir berpengaruh?", "Rating, kondisi kendaraan, usia, dan jarak tempuh", TEAL)
    c1, c2 = st.columns(2)
    with c1:
        rb = f.groupby("Rating_Bin", as_index=False, observed=True)["Time_taken_min"].mean()
        show(bar(rb, "Rating_Bin", "Time_taken_min", "Waktu kirim vs rating kurir", "Rating", "Menit"))
    with c2:
        vc = f.groupby("Vehicle_condition", as_index=False)["Time_taken_min"].mean()
        show(bar(vc, "Vehicle_condition", "Time_taken_min", "Waktu kirim vs kondisi kendaraan",
                 "Kondisi kendaraan (0 = terburuk)", "Menit"))
    c3, c4 = st.columns(2)
    with c3:
        ab = f.copy()
        ab["Usia"] = pd.cut(ab["Delivery_person_Age"], [17, 25, 30, 35, 50],
                            labels=["18-25", "26-30", "31-35", "36-50"])
        ab = ab.groupby("Usia", as_index=False, observed=True)["Time_taken_min"].mean()
        show(bar(ab, "Usia", "Time_taken_min", "Waktu kirim vs usia kurir", "Kelompok usia", "Menit"))
    with c4:
        dc = f.groupby("Distance_Cat", as_index=False, observed=True)["Time_taken_min"].mean()
        show(bar(dc, "Distance_Cat", "Time_taken_min", "Waktu kirim vs jarak", "Jarak", "Menit",
                 order={"Distance_Cat": ["<5 km", "5-10 km", "10-15 km", ">15 km"]}))
    callout("Kurir berating ≤4,0 rata-rata <b>35,9 menit</b> vs 24,4 menit untuk rating 4,6-4,8. "
            "Kendaraan kondisi 0 (terburuk) sekitar 30,1 menit vs 24,4 menit untuk kondisi 1-2. "
            "Ini hubungan asosiatif, bukan sebab-akibat.",
            "Insight", TEAL, "#E6F4F2")

# ---------- TAB 4 ----------
with tab4:
    section("Prediksi waktu pengiriman (regresi)", "Model mendukung insight, bukan fokus optimasi", PLUM)
    c1, c2 = st.columns([1, 1.3])
    with c1:
        res = pd.DataFrame({
            "Model": ["Linear Regression", "Random Forest"],
            "MAE (menit)": [4.83, 3.31], "RMSE (menit)": [6.09, 4.19], "R²": [0.579, 0.801]})
        st.dataframe(res, hide_index=True)
        callout("Random Forest menjelaskan sekitar <b>80%</b> variasi waktu kirim dengan rata-rata error "
                "<b>3,3 menit</b>. Selisihnya yang besar dari Linear Regression menandakan hubungan antar "
                "faktor bersifat non-linear. Feature importance menunjukkan kontribusi prediktif, bukan "
                "sebab-akibat.", "Interpretasi", PLUM, "#F1ECF4")
    with c2:
        imp = pd.DataFrame({
            "Fitur": ["Rating kurir", "Pesanan bersamaan", "Traffic rendah", "Usia kurir",
                      "Jarak", "Cuaca cerah", "Kondisi kendaraan", "Cuaca berkabut"],
            "Importance": [0.229, 0.139, 0.125, 0.100, 0.099, 0.082, 0.082, 0.036]}).sort_values("Importance")
        fig = px.bar(imp, x="Importance", y="Fitur", orientation="h", color="Importance",
                     color_continuous_scale=[[0, "#F4C6CB"], [1, RED]], text="Importance")
        fig.update_traces(texttemplate="%{x:.3f}", textposition="outside", cliponaxis=False)
        try:
            fig.update_traces(marker_cornerradius=7)
        except Exception:
            pass
        fig.update_xaxes(range=[0, 0.27])
        show(style(fig, "Feature importance (Random Forest)", h=380))

# =====================================================
# RINGKASAN
# =====================================================
section("Ringkasan insight utama", "Enam temuan inti dari analisis", NAVY)
cards = [
    (RED, "Pesanan bersamaan", "Pendorong keterlambatan terkuat: 0 pesanan sekitar 22,9 menit, 3 pesanan sekitar 47,8 menit."),
    (AMBER, "Festival", "Memperlambat pengiriman 76% (45,5 vs 25,9 menit); seluruh order saat festival telat."),
    (PLUM, "Dinner Rush 17-21", "37,7% pesanan telat dan menampung 51% order, diperparah kemacetan."),
    (TEAL, "Traffic, cuaca, jarak", "Berpengaruh moderat, antara +32% sampai +45% dibanding kondisi terbaik."),
    (NAVY, "Kualitas kurir", "Rating rendah dan kendaraan kondisi buruk berkaitan dengan waktu kirim lebih lama."),
    ("#E76F51", "Model prediksi", "Random Forest (R² 0,80, MAE 3,3 menit) membuktikan waktu kirim dapat diprediksi."),
]
html = '<div class="grid">' + "".join(
    f'<div class="icard" style="--c:{c}"><div class="num">{i}</div><div class="h">{h}</div><div class="p">{p}</div></div>'
    for i, (c, h, p) in enumerate(cards, 1)) + "</div>"
st.markdown(html, unsafe_allow_html=True)

section("Rekomendasi bisnis", "Tindakan yang dapat langsung dipertimbangkan", RED)
recos = [
    (RED, "Batasi pesanan bersamaan per kurir pada jam sibuk dan saat festival."),
    (AMBER, "Tambah kapasitas kurir pada 17.00-21.59 dan siang hari."),
    (TEAL, "Sesuaikan estimasi waktu ke pelanggan berdasarkan jam, traffic, cuaca, dan festival."),
    (NAVY, "Prioritaskan perawatan kendaraan kondisi 0 dan pendampingan kurir berating rendah."),
]
html = '<div class="grid">' + "".join(
    f'<div class="reco" style="--c:{c}"><div class="dot"></div><div class="p">{t}</div></div>'
    for c, t in recos) + "</div>"
st.markdown(html, unsafe_allow_html=True)

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
with st.expander("Lihat data (200 baris pertama sesuai filter)"):
    st.dataframe(f.head(200))

st.markdown('<div class="foot">Sumber data: Zomato Delivery Operations Analytics Dataset (Kaggle)</div>',
            unsafe_allow_html=True)