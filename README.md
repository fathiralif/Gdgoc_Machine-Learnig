# 🍽️ Zomato Delivery Operations Analytics

Analisis end-to-end waktu pengiriman Zomato: data cleaning, EDA, visualisasi, regresi (Machine Learning), dan dashboard interaktif Streamlit. Proyek ini menjawab faktor apa yang memengaruhi waktu pengiriman, kapan keterlambatan paling sering terjadi, dan bagaimana performa kurir berpengaruh.

**Dashboard online:** [http://10.9.126.131:8501](https://gdgocmachine-learnig-hunuivdnuifuswkyz6a56q.streamlit.app/)
**Penulis:** Fathir Alif

## Dataset
Zomato Delivery Operations Analytics Dataset (Kaggle): 45.584 order, 20 kolom, periode 11 Februari - 6 April 2022. Target analisis: `Time_taken (min)` (waktu pengiriman dalam menit).

## Struktur Repository

```text
├── notebook.ipynb      # analisis end-to-end (cleaning, EDA, visualisasi, ML)
├── app.py              # dashboard Streamlit
├── clean_data.csv      # data hasil cleaning (dipakai dashboard)
├── Zomato_Dataset.csv  # data mentah
├── requirements.txt    # daftar library yang dibutuhkan
└── README.md           # dokumentasi proyek
```

## Cara Menjalankan
1. Install library:
   pip install -r requirements.txt
2. Notebook (butuh Jupyter atau VS Code, atau upload ke Google Colab):
   jupyter notebook notebook.ipynb
   Jalankan semua cell dari atas; cell terakhir cleaning akan menghasilkan `clean_data.csv`.
3. Dashboard:
   streamlit run app.py
   Buka http://localhost:8501

## Metodologi (CRISP-DM)
1. **Data Preparation:** penanganan missing value (8 kolom), pengecekan duplikasi (tidak ditemukan), perbaikan format jam yang tidak konsisten (3 format), rating > 5, umur < 18, koordinat bernilai 0 (8% data), dan typo kategori. Dibuat fitur baru: jarak (Haversine), jam order, time slot, kategori jarak, dan label `Is_Late` (> 32 menit).
2. **EDA & Visualisasi:** menjawab 3 pertanyaan analisis dengan 10+ visualisasi.
3. **Machine Learning:** regresi Linear Regression (baseline) dan Random Forest untuk memprediksi waktu kirim.

## Ringkasan Insight
1. **Pesanan bersamaan** adalah faktor terkuat: 0 pesanan ±22,9 menit → 3 pesanan ±47,8 menit.
2. **Festival** menaikkan waktu kirim 76% (45,5 vs 25,9 menit).
3. **Dinner Rush (17.00-21.59)** paling bermasalah: 29,6 menit rata-rata, 37,7% pesanan telat, dan menampung 51% order. Pagi hanya 1,7% telat.
4. **Traffic Jam** +45% dibanding Low; **cuaca Cloudy/Fog** +32% dibanding Sunny; **jarak >15 km** +35% dibanding <5 km.
5. **Kurir berating ≤4,0** ±47% lebih lambat; **kendaraan kondisi 0** ±23% lebih lambat.
6. Jenis pesanan dan hari dalam seminggu tidak berpengaruh berarti.

### Hasil Machine Learning
| Model | MAE | RMSE | R² |
|---|---|---|---|
| Linear Regression | 4,83 | 6,09 | 0,579 |
| Random Forest | 3,31 | 4,19 | 0,801 |

Faktor terpenting (Random Forest): rating kurir, pesanan bersamaan, traffic, usia kurir, jarak.

### Rekomendasi
- Batasi pesanan bersamaan per kurir saat jam sibuk dan festival.
- Tambah kapasitas kurir pada 17.00-21.59.
- Sesuaikan estimasi waktu ke pelanggan berdasarkan jam, traffic, cuaca, dan festival.

## Keterbatasan
- Data hanya ±8 minggu sehingga pola musiman tidak terlihat.
- Jarak dihitung garis lurus; 8% koordinat tidak valid sehingga jaraknya diimputasi median.
- Hubungan yang ditemukan bersifat asosiatif, bukan sebab-akibat.

## Screenshot Dashboard
![Dashboard](screenshot.png)
![Dashboard](screenshot2.png)
![Dashboard](screenshot3.png)

