import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# KONFIGURASI HALAMAN
# =====================================================
st.set_page_config(
    page_title="Zomato Delivery Dashboard",
    page_icon="🍽️",
    layout="wide",
)

RED = "#e23744"
SLOT_ORDER = ["Pagi", "Siang", "Sore", "Malam (Dinner Rush)", "Larut Malam"]
TRAFFIC_ORDER = ["Low", "Medium", "High", "Jam"]


# =====================================================
# LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    data = pd.read_csv("clean_data.csv", parse_dates=["Order_Date"])
    data["Rating_Bin"] = pd.cut(
        data["Delivery_person_Ratings"],
        [0, 4.0, 4.5, 4.8, 5.0],
        labels=["<=4.0", "4.1-4.5", "4.6-4.8", "4.9-5.0"],
    )
    return data


df = load_data()

# =====================================================
# HEADER
# =====================================================
st.title("🍽️ Zomato Delivery Operations Dashboard")
st.caption(
    "Analisis waktu pengiriman: faktor penyebab, jam sibuk, dan performa kurir "
    "(11 Februari - 6 April 2022)"
)

# =====================================================
# SIDEBAR FILTER
# =====================================================
st.sidebar.header("🔎 Filter Data")

min_d, max_d = df["Order_Date"].min().date(), df["Order_Date"].max().date()
date_range = st.sidebar.date_input(
    "Rentang tanggal", value=(min_d, max_d), min_value=min_d, max_value=max_d
)

city_opts = sorted(df["City"].unique())
cities = st.sidebar.multiselect("Tipe kota", city_opts, default=city_opts)

weather_opts = sorted(df["Weather_conditions"].unique())
weather = st.sidebar.multiselect("Cuaca", weather_opts, default=weather_opts)

traffic = st.sidebar.multiselect("Kepadatan lalu lintas", TRAFFIC_ORDER, default=TRAFFIC_ORDER)

slot_sel = st.sidebar.multiselect("Waktu", SLOT_ORDER, default=SLOT_ORDER)

st.sidebar.markdown("---")
st.sidebar.caption("Definisi telat: waktu kirim > 32 menit (persentil ke-75).")

f = df[
    df["City"].isin(cities)
    & df["Weather_conditions"].isin(weather)
    & df["Road_traffic_density"].isin(traffic)
    & df["Time_Slot"].isin(slot_sel)
]
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    f = f[
        (f["Order_Date"] >= pd.to_datetime(date_range[0]))
        & (f["Order_Date"] <= pd.to_datetime(date_range[1]))
    ]

if f.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Ubah filter di sidebar.")
    st.stop()

# =====================================================
# METRIC CARDS
# =====================================================
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Order", f"{len(f):,}")
c2.metric("Rata-rata Waktu Kirim", f"{f['Time_taken_min'].mean():.1f} menit")
c3.metric("% Pesanan Telat", f"{f['Is_Late'].mean() * 100:.1f}%")
c4.metric("Rata-rata Jarak", f"{f['Distance_km'].mean():.1f} km")

st.divider()

# =====================================================
# TAB VISUALISASI
# =====================================================
tab1, tab2, tab3, tab4 = st.tabs(
    ["⏰ Jam & Waktu", "⚙️ Faktor Operasional", "🛵 Performa Kurir", "🤖 Model ML"]
)

# ---------- TAB 1: JAM & WAKTU ----------
with tab1:
    st.subheader("Kapan keterlambatan paling tinggi?")
    col1, col2 = st.columns(2)

    with col1:
        hourly = f.groupby("Order_Hour", as_index=False)["Time_taken_min"].mean()
        fig = px.line(
            hourly, x="Order_Hour", y="Time_taken_min", markers=True,
            title="Rata-rata Waktu Kirim per Jam",
            labels={"Order_Hour": "Jam order", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    with col2:
        late = f.groupby("Time_Slot", as_index=False)["Is_Late"].mean()
        late["Is_Late"] *= 100
        fig = px.bar(
            late, x="Time_Slot", y="Is_Late",
            category_orders={"Time_Slot": SLOT_ORDER},
            title="% Pesanan Telat per Waktu",
            labels={"Time_Slot": "Waktu", "Is_Late": "% telat"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    col3, col4 = st.columns(2)
    with col3:
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        day = f.groupby("Day_of_week", as_index=False)["Time_taken_min"].mean()
        fig = px.bar(
            day, x="Day_of_week", y="Time_taken_min",
            category_orders={"Day_of_week": day_order},
            title="Rata-rata Waktu Kirim per Hari",
            labels={"Day_of_week": "Hari", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)
    with col4:
        share = f["Time_Slot"].value_counts().reindex(SLOT_ORDER).dropna().reset_index()
        share.columns = ["Time_Slot", "Jumlah"]
        fig = px.pie(
            share, names="Time_Slot", values="Jumlah",
            title="Proporsi Order per Waktu",
            color_discrete_sequence=px.colors.sequential.Reds_r,
        )
        st.plotly_chart(fig)

    st.info(
        "**Insight:** Dinner Rush (17.00-21.59) paling lambat (±29,6 menit) dengan 37,7% pesanan telat "
        "dan menampung 51% order. Pagi paling cepat (hanya 1,7% telat). "
        "Hari dalam seminggu tidak berpengaruh besar, jadi jam lebih menentukan daripada hari."
    )

# ---------- TAB 2: FAKTOR OPERASIONAL ----------
with tab2:
    st.subheader("Faktor apa yang paling memengaruhi waktu pengiriman?")
    col1, col2 = st.columns(2)

    with col1:
        md = f.groupby("multiple_deliveries", as_index=False)["Time_taken_min"].mean()
        fig = px.bar(
            md, x="multiple_deliveries", y="Time_taken_min",
            title="Waktu Kirim vs Pesanan Bersamaan",
            labels={"multiple_deliveries": "Jumlah pesanan bersamaan", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    with col2:
        tr = f.groupby("Road_traffic_density", as_index=False)["Time_taken_min"].mean()
        fig = px.bar(
            tr, x="Road_traffic_density", y="Time_taken_min",
            category_orders={"Road_traffic_density": TRAFFIC_ORDER},
            title="Waktu Kirim vs Kepadatan Lalu Lintas",
            labels={"Road_traffic_density": "Traffic", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.box(
            f, x="Weather_conditions", y="Time_taken_min",
            title="Distribusi Waktu Kirim per Cuaca",
            labels={"Weather_conditions": "Cuaca", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)
    with col4:
        fe = f.groupby("Festival", as_index=False)["Time_taken_min"].mean()
        fig = px.bar(
            fe, x="Festival", y="Time_taken_min",
            title="Festival vs Non-Festival",
            labels={"Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    st.info(
        "**Insight:** Pesanan bersamaan adalah faktor terkuat (0 pesanan ±22,9 menit, 3 pesanan ±47,8 menit). "
        "Festival menaikkan waktu kirim 76% (45,5 vs 25,9 menit). Traffic Jam +45% dibanding Low, "
        "cuaca Cloudy/Fog +32% dibanding Sunny. Jenis pesanan tidak berpengaruh."
    )

# ---------- TAB 3: PERFORMA KURIR ----------
with tab3:
    st.subheader("Apakah karakteristik kurir berpengaruh?")
    col1, col2 = st.columns(2)

    with col1:
        rb = f.groupby("Rating_Bin", as_index=False, observed=True)["Time_taken_min"].mean()
        fig = px.bar(
            rb, x="Rating_Bin", y="Time_taken_min",
            title="Waktu Kirim vs Rating Kurir",
            labels={"Rating_Bin": "Rating", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    with col2:
        vc = f.groupby("Vehicle_condition", as_index=False)["Time_taken_min"].mean()
        fig = px.bar(
            vc, x="Vehicle_condition", y="Time_taken_min",
            title="Waktu Kirim vs Kondisi Kendaraan",
            labels={"Vehicle_condition": "Kondisi kendaraan (0 = terburuk)", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    col3, col4 = st.columns(2)
    with col3:
        ab = f.copy()
        ab["Kelompok Usia"] = pd.cut(
            ab["Delivery_person_Age"], [17, 25, 30, 35, 50],
            labels=["18-25", "26-30", "31-35", "36-50"],
        )
        ab = ab.groupby("Kelompok Usia", as_index=False, observed=True)["Time_taken_min"].mean()
        fig = px.bar(
            ab, x="Kelompok Usia", y="Time_taken_min",
            title="Waktu Kirim vs Usia Kurir",
            labels={"Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)
    with col4:
        dc = f.groupby("Distance_Cat", as_index=False, observed=True)["Time_taken_min"].mean()
        fig = px.bar(
            dc, x="Distance_Cat", y="Time_taken_min",
            category_orders={"Distance_Cat": ["<5 km", "5-10 km", "10-15 km", ">15 km"]},
            title="Waktu Kirim vs Jarak",
            labels={"Distance_Cat": "Jarak", "Time_taken_min": "Menit"},
            color_discrete_sequence=[RED],
        )
        st.plotly_chart(fig)

    st.info(
        "**Insight:** Kurir berating ≤4,0 rata-rata 35,9 menit vs 24,4 menit untuk rating 4,6-4,8. "
        "Kendaraan kondisi 0 (terburuk) ±30,1 menit vs ±24,4 menit untuk kondisi 1-2. "
        "Ini hubungan asosiatif, bukan sebab-akibat."
    )

# ---------- TAB 4: MODEL ML ----------
with tab4:
    st.subheader("Prediksi Waktu Pengiriman (Regresi)")
    st.markdown(
        "Model dipakai untuk mendukung insight: mengukur seberapa baik waktu kirim dapat diprediksi "
        "dan mengonfirmasi faktor terpenting. Hasil di bawah berasal dari notebook (data uji 20%)."
    )
    res = pd.DataFrame(
        {
            "Model": ["Linear Regression", "Random Forest"],
            "MAE (menit)": [4.83, 3.31],
            "RMSE (menit)": [6.09, 4.19],
            "R²": [0.579, 0.801],
        }
    )
    st.dataframe(res, hide_index=True)

    imp = pd.DataFrame(
        {
            "Fitur": [
                "Rating kurir", "Pesanan bersamaan", "Traffic rendah", "Usia kurir",
                "Jarak", "Cuaca cerah", "Kondisi kendaraan", "Cuaca berkabut",
            ],
            "Importance": [0.229, 0.139, 0.125, 0.100, 0.099, 0.082, 0.082, 0.036],
        }
    ).sort_values("Importance")
    fig = px.bar(
        imp, x="Importance", y="Fitur", orientation="h",
        title="Feature Importance (Random Forest)",
        color_discrete_sequence=[RED],
    )
    st.plotly_chart(fig)

    st.info(
        "**Interpretasi:** Random Forest (R² 0,80; rata-rata error ±3,3 menit) jauh lebih baik dari "
        "Linear Regression, artinya hubungan antar faktor bersifat non-linear. "
        "Feature importance menunjukkan kontribusi prediktif, bukan sebab-akibat."
    )

# =====================================================
# RINGKASAN & KESIMPULAN
# =====================================================
st.divider()
st.subheader("💡 Ringkasan Insight Utama")
st.markdown(
    """
1. **Pesanan bersamaan** adalah pendorong keterlambatan terkuat: 0 pesanan ±22,9 menit → 3 pesanan ±47,8 menit.
2. **Festival** memperlambat pengiriman 76% (45,5 vs 25,9 menit).
3. **Dinner Rush (17-21)** paling bermasalah: 37,7% pesanan telat dan menampung 51% order.
4. **Traffic, cuaca, dan jarak** berpengaruh moderat (+32% sampai +45%).
5. **Kualitas kurir** (rating, kondisi kendaraan) berkaitan dengan waktu kirim.
6. **Random Forest** (R² 0,80, MAE ±3,3 menit) membuktikan waktu kirim dapat diprediksi dari faktor operasional.
"""
)

st.subheader("✅ Rekomendasi")
st.markdown(
    """
- Batasi pesanan bersamaan per kurir pada jam sibuk dan saat festival.
- Tambah kapasitas kurir pada 17.00-21.59 dan siang hari.
- Sesuaikan estimasi waktu ke pelanggan berdasarkan jam, traffic, cuaca, dan festival.
- Prioritaskan perawatan kendaraan kondisi 0 dan pendampingan kurir berating rendah.
"""
)

with st.expander("📄 Lihat data (200 baris pertama sesuai filter)"):
    st.dataframe(f.head(200))