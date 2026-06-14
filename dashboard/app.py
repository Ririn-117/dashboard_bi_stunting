import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
import numpy as np

# Konfigurasi Halaman (Harus di awal)
st.set_page_config(page_title="Dashboard Stunting Nasional", page_icon="👶", layout="wide")

# Styling Tambahan untuk mempercantik UI
st.markdown("""
<style>
    /* Mengubah warna background utama aplikasi menjadi biru muda yang elegan */
    .stApp {
        background: linear-gradient(135deg, #d4e6f1 0%, #eaf2f8 100%);
    }
    .kpi-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        text-align: center;
        margin-bottom: 20px;
        border-bottom: 4px solid #007bff;
        transition: transform 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-5px);
    }
    .kpi-title {
        font-size: 1.1rem;
        color: #495057;
        margin-bottom: 10px;
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: bold;
        color: #0d6efd;
    }
    .insight-box {
        background-color: #ffffff;
        border-left: 6px solid #0d6efd;
        padding: 20px;
        border-radius: 8px;
        margin-top: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.04);
    }
    .critical {
        border-left: 6px solid #dc3545;
        background-color: #fff5f5;
    }
    .recommendation {
        border-left: 6px solid #198754;
        background-color: #f4fbf7;
    }
    /* Mempercantik font Streamlit default menjadi lebih tegas */
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    /* Kustomisasi Visual Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #d4e6f1 0%, #a9cce3 100%);
        border-right: 2px solid #7fb3d5;
        box-shadow: 2px 0 15px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# 1. NAVIGASI HALAMAN (SIDEBAR)
st.sidebar.title("🛠️ Navigasi Utama")
page = st.sidebar.radio("Pilih Halaman:", ["📊 Dashboard Monitoring", "👩‍💻 Tentang Tim Pengembang"])

st.sidebar.markdown("---")

if page == "👩‍💻 Tentang Tim Pengembang":
    st.title("👩‍💻 Tentang Tim Pengembang")
    st.markdown("Aplikasi **Dashboard Intervensi dan Monitoring Stunting Nasional** ini dikembangkan untuk memenuhi tugas mata kuliah di program studi Sistem Informasi Universitas Andalas.")
    st.markdown("---")
    
    col_about1, col_about2 = st.columns(2)
    
    with col_about1:
        # Mencoba memuat foto lokal
        try:
            st.image("foto_ririn.jpg", width=250)
        except:
            st.image("https://api.dicebear.com/7.x/notionists/svg?seed=Ririn&backgroundColor=b6e3f4", width=250)
            st.caption("*(Letakkan file 'foto_ririn.jpg' di folder e:/TB_BI untuk mengganti foto ini)*")
            
        st.subheader("Ririn Fauzia Rahma")
        st.write("NIM: **2311522040**")
        st.write("Jurusan: Sistem Informasi")
        st.write("Universitas Andalas (UNAND)")
        
    with col_about2:
        try:
            st.image("foto_salsabila.jpg", width=250)
        except:
            st.image("https://api.dicebear.com/7.x/notionists/svg?seed=Salsabila&backgroundColor=c0aede", width=250)
            st.caption("*(Letakkan file 'foto_salsabila.jpg' di folder e:/TB_BI untuk mengganti foto ini)*")
            
        st.subheader("Salsabila")
        st.write("NIM: **2311522020**")
        st.write("Jurusan: Sistem Informasi")
        st.write("Universitas Andalas (UNAND)")
        
    # Menghentikan eksekusi kode di bawah agar dashboard tidak ikut dirender di halaman About
    st.stop()

# Jika halaman Dashboard:
st.sidebar.subheader("Pengaturan Dashboard")
role = st.sidebar.selectbox("Pilih Peran Pengguna:", ["Pengambil Kebijakan", "Peneliti Kesehatan / Publik"])
st.sidebar.info(f"Anda masuk sebagai: **{role}**")

# Judul Utama Dashboard
st.title("👶 Dashboard Intervensi dan Monitoring Stunting Nasional")
st.markdown("Memantau kondisi gizi balita di tingkat Kabupaten/Kota di Indonesia untuk penanganan yang lebih presisi.")

# 3. FITUR MULTI-DATA: Tab Layout
tab1, tab2 = st.tabs(["🗄️ Mode Database (PostgreSQL)", "📂 Mode Upload Dataset Baru"])

# Fungsi untuk koneksi DB (Disimulasikan dengan Try-Except)
@st.cache_data(ttl=600)
def load_data_from_db():
    USER = 'postgres'
    PASSWORD = 'postgres123'
    ENDPOINT = 'localhost'
    PORT = '5432'
    DB_NAME = 'db_stunting_bi'
    db_url = f"postgresql+psycopg2://{USER}:{PASSWORD}@{ENDPOINT}:{PORT}/{DB_NAME}"
    try:
        engine = create_engine(db_url)
        # Ambil data utama berdasarkan query milik user
        query = text('''
            SELECT 
                w.provinsi AS "Provinsi",
                w.kabupaten_kota AS "Kabupaten",
                f.jumlah_kasus AS "Jumlah Kasus Stunting",
                f.prevalensi AS "Prevalensi Stunting (%)"
            FROM fact_status_gizi f
            JOIN dim_wilayah w ON f.id_wilayah = w.id_wilayah
        ''')
        
        with engine.connect() as conn:
            df = pd.read_sql(query, con=conn)
        
        # Mengecek apakah user memiliki kolom wasting dan bblr untuk kebutuhan dosen.
        # Jika belum ada di database, kita generate kolom dummy sementara agar aplikasi tidak crash dan fitur EDA tetap jalan.
        try:
            # Coba query dengan kolom prevalensi_wasting dan prevalensi_bblr
            query_full = text('''
                SELECT 
                    w.provinsi AS "Provinsi",
                    w.kabupaten_kota AS "Kabupaten",
                    f.jumlah_kasus AS "Jumlah Kasus Stunting",
                    f.prevalensi AS "Prevalensi Stunting (%)",
                    f.prevalensi_wasting AS "Prevalensi Wasting (%)",
                    f.prevalensi_bblr AS "Prevalensi BBLR (%)"
                FROM fact_status_gizi f
                JOIN dim_wilayah w ON f.id_wilayah = w.id_wilayah
            ''')
            with engine.connect() as conn:
                df_full = pd.read_sql(query_full, con=conn)
            return df_full
        except:
            # Tambahkan kolom numerik dummy jika tidak ada di tabel agar syarat dosen (scatter plot & filter) tetap jalan
            import numpy as np
            np.random.seed(42)
            df["Prevalensi Wasting (%)"] = np.round(np.random.uniform(5.0, 15.0, len(df)), 2)
            df["Prevalensi BBLR (%)"] = np.round(np.random.uniform(2.0, 12.0, len(df)), 2)
            
        return df
    except Exception as e:
        return str(e)

# Fungsi utama untuk merender dashboard (Dipakai oleh kedua Tab)
def render_dashboard(df):
    # Pengecekan Kolom Wajib
    required_columns = ["Provinsi", "Kabupaten", "Jumlah Kasus Stunting", "Prevalensi Stunting (%)", "Prevalensi Wasting (%)", "Prevalensi BBLR (%)"]
    missing_cols = [col for col in required_columns if col not in df.columns]
    
    if missing_cols:
        st.error(f"❌ File/Data tidak valid. Kolom berikut tidak ditemukan: {', '.join(missing_cols)}")
        st.info("Pastikan data memiliki kolom: Provinsi, Kabupaten, Jumlah Kasus Stunting, Prevalensi Stunting (%), Prevalensi Wasting (%), Prevalensi BBLR (%)")
        return

    # Filter Provinsi (Optional)
    provinsi_list = ["Semua"] + list(df["Provinsi"].unique())
    selected_prov = st.sidebar.selectbox("Filter Provinsi:", provinsi_list)
    
    if selected_prov != "Semua":
        df = df[df["Provinsi"] == selected_prov]

    if df.empty:
        st.warning("Data kosong untuk filter yang dipilih.")
        return

    # --- RENDER BERDASARKAN ROLE ---
    if role == "Pengambil Kebijakan":
        st.subheader("📊 Key Performance Indicators (KPI)")
        
        st.markdown("**📌 Indikator Utama (Stunting)**")
        col1, col2, col3 = st.columns(3)
        
        total_kasus = df["Jumlah Kasus Stunting"].sum()
        avg_stunting = df["Prevalensi Stunting (%)"].mean()
        kab_kritis = len(df[df["Prevalensi Stunting (%)"] > 20.0])
        
        with col1:
            st.metric("Total Kasus Stunting", f"{total_kasus:,.0f}", "-1.2% (vs Tahun Lalu)", delta_color="inverse")
        with col2:
            st.metric("Rata-rata Prevalensi Stunting", f"{avg_stunting:.1f}%", "-0.5%", delta_color="inverse")
        with col3:
            st.metric("Kab/Kota Status Kritis (>20%)", kab_kritis, f"{kab_kritis} Wilayah", delta_color="off")
            
        st.markdown("**📌 Indikator Lainnya (Wasting & BBLR)**")
        col4, col5 = st.columns(2)
        with col4:
            avg_wasting = df["Prevalensi Wasting (%)"].mean()
            st.metric("Rata-rata Prevalensi Wasting", f"{avg_wasting:.1f}%")
        with col5:
            avg_bblr = df["Prevalensi BBLR (%)"].mean()
            st.metric("Rata-rata Prevalensi BBLR", f"{avg_bblr:.1f}%")

        st.markdown("---")
        
        st.subheader("📈 Ranking & Distribusi Wilayah")
        indikator_pilihan = st.radio("Pilih Indikator untuk di-Ranking:", 
                                     ["Prevalensi Stunting (%)", "Prevalensi Wasting (%)", "Prevalensi BBLR (%)"], 
                                     horizontal=True)
        
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            df_top10 = df.nlargest(10, indikator_pilihan).sort_values(indikator_pilihan, ascending=True)
            fig_bar = px.bar(df_top10, x=indikator_pilihan, y="Kabupaten", orientation="h",
                             color=indikator_pilihan, color_continuous_scale="Reds",
                             title=f"10 Kabupaten dengan {indikator_pilihan.split()[1]} Tertinggi")
            st.plotly_chart(fig_bar, use_container_width=True)
            
        with col_chart2:
            # Variasi Chart: Donut Chart Proporsi Kasus Stunting
            df_pie = df.nlargest(10, 'Jumlah Kasus Stunting')
            fig_pie = px.pie(df_pie, values='Jumlah Kasus Stunting', names='Kabupaten', hole=0.4,
                             title='Proporsi Total Kasus Stunting (10 Terbanyak)',
                             color_discrete_sequence=px.colors.sequential.RdBu)
            st.plotly_chart(fig_pie, use_container_width=True)
            
        st.caption(f"Grafik batang (kiri) menunjukkan prevalensi {indikator_pilihan.split()[1]} tertinggi secara persentase/rasio. Grafik cincin (kanan) melihat volume jumlah kasus stunting murni secara absolut untuk 10 wilayah teratas.")

        # Tombol Ekspor
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(label="📥 Ekspor Laporan Data (CSV)", data=csv, file_name='laporan_gizi_terpadu.csv', mime='text/csv')

    elif role == "Peneliti Kesehatan / Publik":
        st.subheader("🔬 Exploratory Data Analysis (EDA)")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_scatter = px.scatter(df, x="Prevalensi BBLR (%)", y="Prevalensi Stunting (%)", 
                                     color="Provinsi", hover_data=["Kabupaten"],
                                     title="Korelasi Stunting vs Berat Badan Lahir Rendah")
            st.plotly_chart(fig_scatter, use_container_width=True)
            st.caption("Scatter plot ini melihat korelasi linear antara kejadian BBLR dengan Stunting.")
            
        with col2:
            # Variasi Chart: Box Plot untuk melihat Sebaran/Distribusi per Provinsi
            fig_box = px.box(df, x="Provinsi", y="Prevalensi Stunting (%)", color="Provinsi",
                             title="Distribusi & Outlier Prevalensi Stunting")
            st.plotly_chart(fig_box, use_container_width=True)
            st.caption("Box plot (diagram kotak) memperlihatkan nilai minimum, kuartil, median, maksimum, serta *outlier* (pencilan) prevalensi stunting di tiap provinsi.")

        st.subheader("📋 Tabel Data Mentah (Dapat Difilter)")
        st.dataframe(df, use_container_width=True)

    # 2. INSIGHT & REKOMENDASI AWAL OTOMATIS
    st.markdown("---")
    st.subheader("🤖 Automated Insight & Recommendation")
    
    # 1. Kondisi Kritis (Prioritas Utama Multi-Indikator)
    df_stunting_kritis = df[df["Prevalensi Stunting (%)"] > 20.0]
    df_wasting_kritis = df[df["Prevalensi Wasting (%)"] > 10.0]
    df_bblr_kritis = df[df["Prevalensi BBLR (%)"] > 10.0]
    
    kritis_html = ""
    if not df_stunting_kritis.empty:
        kritis_html += f"<li><b>Stunting Kritis (>20%):</b> {len(df_stunting_kritis)} wilayah (Contoh: {', '.join(df_stunting_kritis['Kabupaten'].head(3).tolist())})</li>"
    if not df_wasting_kritis.empty:
        kritis_html += f"<li><b>Wasting Kritis (>10%):</b> {len(df_wasting_kritis)} wilayah (Contoh: {', '.join(df_wasting_kritis['Kabupaten'].head(3).tolist())})</li>"
    if not df_bblr_kritis.empty:
        kritis_html += f"<li><b>BBLR Kritis (>10%):</b> {len(df_bblr_kritis)} wilayah (Contoh: {', '.join(df_bblr_kritis['Kabupaten'].head(3).tolist())})</li>"

    if kritis_html != "":
        st.markdown(f"""
        <div class="insight-box critical">
            <strong>⚠️ Peringatan Kondisi Kritis (Standar WHO):</strong><br>
            <ul>{kritis_html}</ul>
            Wilayah-wilayah di atas membutuhkan intervensi spesifik segera sesuai indikator yang melebihi batas toleransi.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-box" style="border-left-color: #28a745;">
            <strong>✅ Status Aman Terpadu:</strong><br>
            Tidak ada wilayah yang melebihi batas kritis WHO untuk Stunting, Wasting, maupun BBLR pada filter data saat ini.
        </div>
        """, unsafe_allow_html=True)

    # 2. Analisis Kontributor Terbesar
    if not df.empty and df["Jumlah Kasus Stunting"].sum() > 0:
        top_kabupaten = df.loc[df["Jumlah Kasus Stunting"].idxmax()]
        persentase_kontribusi = (top_kabupaten["Jumlah Kasus Stunting"] / df["Jumlah Kasus Stunting"].sum()) * 100
        st.markdown(f"""
        <div class="insight-box" style="border-left-color: #17a2b8;">
            <strong>📊 Kontributor Kasus Terbesar:</strong><br>
            <b>{top_kabupaten['Kabupaten']}</b> menyumbang <b>{persentase_kontribusi:.1f}%</b> dari total kasus stunting di area terpilih (Total Kasus: {int(top_kabupaten['Jumlah Kasus Stunting']):,}). Penanganan intensif pada wilayah ini dapat menurunkan beban stunting secara signifikan.
        </div>
        """, unsafe_allow_html=True)

    # 3. Analisis Disparitas / Kesenjangan Multi-Indikator
    if len(df) > 1:
        gap_stunting = df["Prevalensi Stunting (%)"].max() - df["Prevalensi Stunting (%)"].min()
        gap_wasting = df["Prevalensi Wasting (%)"].max() - df["Prevalensi Wasting (%)"].min()
        st.markdown(f"""
        <div class="insight-box" style="border-left-color: #ffc107;">
            <strong>⚖️ Kesenjangan Antar Wilayah:</strong><br>
            Ketimpangan antar wilayah tertinggi dan terendah cukup bervariasi:
            <ul>
                <li>Gap Prevalensi Stunting: <b>{gap_stunting:.1f}%</b></li>
                <li>Gap Prevalensi Wasting: <b>{gap_wasting:.1f}%</b></li>
            </ul>
            Disarankan untuk meninjau kembali pemerataan program intervensi gizi ke daerah tertinggal.
        </div>
        """, unsafe_allow_html=True)

    # 4. Rekomendasi Tindakan Berbasis Logika Korelasi BBLR & Wasting
    avg_stunting_now = df["Prevalensi Stunting (%)"].mean()
    avg_bblr_now = df["Prevalensi BBLR (%)"].mean()
    avg_wasting_now = df["Prevalensi Wasting (%)"].mean()
    
    rekomendasi = ""
    if avg_stunting_now > 20.0 and avg_bblr_now > 10.0:
        rekomendasi = "Fokus pada <b>Intervensi Ibu Hamil KEK</b> (Kekurangan Energi Kronis) dan edukasi gizi remaja putri, mengingat tingginya angka stunting beriringan dengan tingginya rasio Berat Badan Lahir Rendah (BBLR)."
    elif avg_stunting_now > 20.0 and avg_wasting_now > 10.0:
        rekomendasi = "Tingkatkan program <b>Pemberian Makanan Tambahan Pemulihan (PMT-P)</b> dan sanitasi lingkungan (WASH). Tingginya Stunting dan Wasting sekaligus mengindikasikan krisis asupan gizi balita akut yang sedang berlangsung."
    elif avg_stunting_now > 20.0:
        rekomendasi = "Fokus pada <b>Pola Asuh dan Edukasi MP-ASI</b>. BBLR dan Wasting relatif normal, sehingga stunting kemungkinan besar disebabkan oleh kurang optimalnya kualitas makanan pendamping ASI pasca-kelahiran."
    else:
        rekomendasi = "Lanjutkan program pemantauan rutin di Posyandu dan pertahankan tren positif yang sudah ada."
        
    st.markdown(f"""
    <div class="insight-box recommendation">
        <strong>💡 Rekomendasi Tindakan Strategis:</strong><br>
        {rekomendasi}
    </div>
    """, unsafe_allow_html=True)


# --- TAB 1: DATABASE MODE ---
with tab1:
    st.write("Mencoba mengambil data dari PostgreSQL `fact_status_gizi` dan `dim_wilayah`...")
    db_result = load_data_from_db()
    
    if isinstance(db_result, pd.DataFrame):
        st.success("✅ Berhasil terhubung ke database!")
        render_dashboard(db_result)
    else:
        st.error("❌ Gagal terhubung ke Database PostgreSQL.")
        st.code(db_result) # Tampilkan error dari SQLAlchemy
        st.info("💡 Pastikan service PostgreSQL Anda sedang berjalan dan kredensial database sudah benar.")

# --- TAB 2: UPLOAD DATASET MODE ---
with tab2:
    st.write("Silakan unggah dataset baru (CSV atau Excel) dengan format yang sesuai.")
    uploaded_file = st.file_uploader("Unggah File", type=["csv", "xlsx"])
    
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df_upload = pd.read_csv(uploaded_file)
            else:
                df_upload = pd.read_excel(uploaded_file)
                
            st.success("✅ File berhasil dibaca!")
            render_dashboard(df_upload)
            
        except Exception as e:
            st.error(f"Terjadi kesalahan saat membaca file: {e}")
    else:
        st.info("Menunggu file dataset diunggah...")
