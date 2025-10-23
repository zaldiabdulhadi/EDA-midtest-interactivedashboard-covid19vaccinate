# 📊 Dashboard Pemantauan Vaksinasi COVID-19 di Indonesia

Repositori ini berisi aplikasi web interaktif yang dibangun menggunakan Dash dan Plotly untuk memvisualisasikan data vaksinasi dan kasus COVID-19 di seluruh provinsi di Indonesia.

---

## ✨ Fitur Dashboard (`app.py`)

* **Banner Informasi Dataset**: Menampilkan periode waktu, durasi, dan cakupan provinsi dari data yang digunakan.
* **Kartu Metrik Utama**: Ringkasan total vaksinasi, total kasus, total sembuh, dan total meninggal secara nasional.
* **📊 Top 5 Provinsi**: Visualisasi perbandingan 5 provinsi dengan kasus terbanyak dan 5 provinsi dengan kasus terendah.
* **📈 Grafik Batang Total Vaksinasi**: Menampilkan total vaksinasi (gabungan dosis 1, 2, 3) per provinsi, diurutkan dari yang tertinggi.
* **📉 Grafik Garis Tren Vaksinasi**: Visualisasi tren kumulatif vaksinasi per dosis (pilihan Dosis 1, 2, atau 3) dari waktu ke waktu untuk 10 provinsi teratas.
* **🗺️ Heatmap Spatio-Temporal**: Analisis persebaran kasus COVID-19 bulanan di N provinsi teratas (jumlah N dapat dipilih).
* **🔍 Analisis Komprehensif per Provinsi**:
    * Filter dropdown untuk memilih **Provinsi Spesifik** atau **Nasional (Semua Provinsi)**.
    * **🔄 Grafik Polar Pola Musiman**: Menampilkan rata-rata kasus bulanan dalam format polar.
    * **📈 Grafik Dual-Axis**: Membandingkan tren kumulatif total vaksinasi dan total kasus dari waktu ke waktu.
    * **📊 Grafik Area Bertumpuk**: Menunjukkan komposisi kumulatif vaksinasi Dosis 1, 2, dan 3.
    * **📋 Tabel KPI**: Ringkasan indikator kinerja utama untuk provinsi yang dipilih atau nasional.
    * **💡 Insight Dinamis**: Teks ringkasan dan rekomendasi singkat berdasarkan data provinsi yang dipilih atau nasional.

---

## 🛠️ Teknologi yang Digunakan

* Python
* Dash
* Plotly Express & Graph Objects
* Pandas
* Dash Bootstrap Components
* Numpy

---

## 💾 Data

* `df_final.csv`: Dataset (sudah diproses) berisi data harian kasus COVID-19 dan vaksinasi per provinsi di Indonesia.

---

## ⚙️ Instalasi dan Menjalankan

1.  **Clone Repository:**
    ```bash
    git clone [https://github.com/USERNAME/REPO_NAME.git](https://github.com/USERNAME/REPO_NAME.git)
    cd REPO_NAME
    ```
    *(Ganti `USERNAME` dan `REPO_NAME` dengan username dan nama repositori GitHub kamu)*

2.  **Buat dan Aktifkan Virtual Environment (disarankan):**
    ```bash
    # Untuk MacOS/Linux
    python3 -m venv venv
    source venv/bin/activate

    # Untuk Windows
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    * Pastikan kamu memiliki file `requirements.txt`. Jika belum, kamu bisa membuatnya dengan:
        ```bash
        pip freeze > requirements.txt
        ```
        *(Jalankan ini setelah menginstal semua library yang dibutuhkan di virtual environment)*
    * Install library dari `requirements.txt`:
        ```bash
        pip install -r requirements.txt
        ```

4.  **Menjalankan Dashboard Dash:**
    ```bash
    python app.py
    ```
    Buka browser dan akses alamat yang ditampilkan (biasanya `http://127.0.0.1:8050/`).

---

## 🕹️ Cara Menggunakan Dashboard

* Buka alamat dashboard di browser kamu.
* Gunakan dropdown "Pilih Jenis Vaksin" untuk mengubah tampilan grafik garis tren vaksinasi.
* Gunakan slider "Pilih Top N Provinsi" untuk mengatur jumlah provinsi yang ditampilkan di heatmap.
* Gunakan dropdown "Pilih Provinsi untuk Analisis Lengkap" untuk melihat analisis mendalam per provinsi atau secara nasional. Grafik Polar, Dual-Axis, Stacked Area, Tabel KPI, dan Insight akan diperbarui secara otomatis.

---

## 📂 Struktur File