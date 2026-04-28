import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta
import streamlit.components.v1 as components

# --- Dosya Yolları ---
DATA_FILE = "uygulama_verileri.csv"
WATER_FILE = "su_verileri.csv"
WORKOUT_FILE = "antrenman_verileri.csv"

# --- Ayarlar ve Konfigürasyon ---
st.set_page_config(page_title="Fitness App", page_icon="🔥", layout="wide")

# --- CSS Tasarımı ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Outfit', sans-serif !important; }
    
    /* Gelişmiş Görünüm ve Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
        color: white !important;
        border-right: none;
    }
    
    [data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }
    
    /* Sekme Özelleştirme */
    .stTabs [data-baseweb="tab-list"] { gap: 15px; margin-bottom: 20px; }
    .stTabs [data-baseweb="tab"] {
        height: 55px;
        background-color: transparent;
        border-radius: 12px;
        gap: 10px;
        padding: 5px 20px;
        font-weight: 600;
        font-size: 17px;
        transition: all 0.3s;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] { background: rgba(99, 102, 241, 0.1); border-bottom: 3px solid #6366f1; color: #6366f1;}
    
    /* Premium Butonlar */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        color: white !important; border: none; border-radius: 12px; padding: 12px 24px; font-weight: 600;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4); transition: transform 0.2s, box-shadow 0.2s;
    }
    div.stButton > button:first-child:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(99, 102, 241, 0.6); color: white !important;}
    
    /* Form Butonu CSS Patch */
    [data-testid="stFormSubmitButton"] button {
        background: linear-gradient(135deg, #22c55e 0%, #10b981 100%) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Veritabanı Fonksiyonları ---
def load_csv(path, default_cols):
    if os.path.exists(path):
        try:
            df = pd.read_csv(path)
            # Eski veri dosyalarında yeni sütunlar yoksa otomatik ekle (Migration)
            for c in default_cols:
                if c not in df.columns:
                    df[c] = 0.0
            return df
        except Exception:
            return pd.DataFrame(columns=default_cols)
    return pd.DataFrame(columns=default_cols)

def load_data(): return load_csv(DATA_FILE, ["Tarih", "Kilo", "Boy", "YagOrani", "BelCevresi"])
def load_water(): return load_csv(WATER_FILE, ["Tarih", "SuMiktari_ml"])
def load_workout(): return load_csv(WORKOUT_FILE, ["Tarih", "Egzersiz", "Set", "Tekrar", "Agirlik", "RPE"])

def save_csv(df, path): df.to_csv(path, index=False)
def calculate_bmi(weight, height_cm): return round(weight / ((height_cm/100)**2), 2) if height_cm > 0 else 0

# --- Özel Bileşenler ---
def render_1rm_calculator():
    st.markdown("""
    <div style="background:linear-gradient(145deg, #1e293b, #0f172a); color:white; padding:15px; border-radius:12px; font-family:'Outfit',sans-serif; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin-bottom: 10px;">
        <h4 style="margin:0; color:#38bdf8; font-weight:600;">💪 1RM (1 Tekrar Maks) Hesaplayıcı</h4>
        <p style="font-size:13px; color:#cbd5e1; margin-top:5px; margin-bottom:0;">Bir ağırlıkta kaç tekrar çıktığını gir, teorik rekorunu (Maksimum 1 Tekrar) hesaplayalım.</p>
    </div>
    """, unsafe_allow_html=True)
    
    rm_agirlik = st.number_input("Kaldırdığın Ağırlık (kg)", min_value=0.0, max_value=400.0, value=60.0, step=2.5)
    rm_tekrar = st.number_input("kaç tekrar çıktı?", min_value=1, max_value=30, value=8, step=1)
    
    # Epley Formula for 1RM
    rm_1 = round(rm_agirlik * (1 + (rm_tekrar / 30)), 1)
    st.success(f"🔥 Senin Teorik 1RM Rekorun: **{rm_1} kg**")

# --- Arayüz Başlangıcı ---
st.title("Fitness App 🏋")
st.markdown("<p style='font-size:18px; color:#64748b; margin-bottom:20px;'>Plateau tespiti, akıllı hacim önerileri (Progressive Overload), dinlenme zamanlayıcısı ve interaktif Dashboard ile hedeflerinize %100 odaklanın.</p>", unsafe_allow_html=True)

# --- Sidebar: Profil ve Log Kaydı ---
with st.sidebar:
    st.header("👤 Vücut Analiz Kaydı")
    st.markdown("Değişimlerinizi düzenli kaydederek Zeki Sistemimin **Plateau (Gelişim Durması)** analizi yapmasını sağlayın.")
    
    with st.form("kilo_kayit_v2"):
        tarih = st.date_input("Kayıt Tarihi", datetime.today())
        gunluk_kilo = st.number_input("Güncel Kilonuz (kg)", min_value=30.0, max_value=300.0, value=75.0, step=0.1)
        gunluk_boy = st.number_input("Boyunuz (cm)", min_value=100, max_value=250, value=170, step=1)
        yas_girdisi = st.number_input("Yaşınız", min_value=12, max_value=100, value=25, step=1)
        cinsiyet_girdisi = st.selectbox("Cinsiyetiniz", ["Erkek", "Kadın"])
        gunluk_bel = st.number_input("Bel Çevresi (cm)", min_value=50.0, max_value=200.0, value=85.0, step=0.5)
        kaydet_btn = st.form_submit_button("Analizimi Kaydet 📌")
        
        if kaydet_btn:
            # Boy, yaş, kilo ve cinsiyet bilgilerinden Yağ Oranı hesaplama (Standard YMCA/BMI Body Fat formülü)
            bmi = calculate_bmi(gunluk_kilo, gunluk_boy)
            gender_val = 1 if cinsiyet_girdisi == "Erkek" else 0
            hesaplanan_yag = round((1.20 * bmi) + (0.23 * yas_girdisi) - (10.8 * gender_val) - 5.4, 2)
            hesaplanan_yag = max(1.0, min(60.0, hesaplanan_yag))
            
            df = load_data()
            yeni_veri = { "Tarih": str(tarih), "Kilo": gunluk_kilo, "Boy": gunluk_boy, "YagOrani": hesaplanan_yag, "BelCevresi": gunluk_bel }
            df = pd.concat([df, pd.DataFrame([yeni_veri])], ignore_index=True)
            df = df.drop_duplicates(subset=['Tarih'], keep='last').sort_values(by='Tarih')
            save_csv(df, DATA_FILE)
            st.success("Tebrikler! Veriniz işlendi.")

# --- Tab Yapısı ---
tab1, tab2, tab3, tab4 = st.tabs(["🏠 Günlük Check-in", "🧠 Akıllı Koçluk", "🏋️ Antrenman Günlüğü", "📈 Detaylı Analiz"])

# --- TAB 1: DASHBOARD ---
with tab1:
    col_mood, col_water = st.columns(2)
    
    with col_mood:
        st.markdown("### 🤖 Bugün Kendini Nasıl Hissediyorsun?")
        st.markdown("<p style='color:#64748b;'>Adaptif Antrenörlük (Adaptif Sistem): Hissiyatına göre antrenman hacmini otonom olarak ayarlayacak.</p>", unsafe_allow_html=True)
        mood = st.selectbox("Hissiyatın:", ["💪 Mükemmel, 120% Hazırım!", "😐 Normal, standart ilerliyorum.", "😞 Yorgun hissediyorum"], index=1, label_visibility="collapsed")
        
        # DOM çökmesini önlemek için doğrudan statik tag render ediliyor (translate=no etiketiyle beraber)
        if 'Mükemmel' in mood:
            bg, tcolor, icon, text = ("#dcfce7", "#166534", "🌟", "Bu enerji süper! Ağırlıkları artır ve **Progressive Overload** bölgesine giriş yap.")
        elif 'Normal' in mood:
            bg, tcolor, icon, text = ("#fef9c3", "#854d0e", "⚖️", "Standart ağırlıklarla mevcut kas hacmini (Hypertrophy) koruyarak istikrarını sürdür.")
        else:
            bg, tcolor, icon, text = ("#fee2e2", "#991b1b", "🛌", "Kas yıkımını önlemek için antrenman hacmini %50 azalt veya bugünü pas geçerek 'Active Recovery' yap.")
        
        st.markdown(f"<div translate='no' style='background:{bg}; color:{tcolor}; padding:15px; border-radius:10px; margin-top:10px; border:1px solid rgba(0,0,0,0.1);'><b>{icon} Koçun Modülü:</b> {text}</div>", unsafe_allow_html=True)
        
    with col_water:
        st.markdown("### 💧 Su Takipçisi (Water Tracker)")
        df_water = load_water()
        bugun_str = str(datetime.today().date())
        bugun_su = df_water[df_water['Tarih'] == bugun_str]['SuMiktari_ml'].sum() if not df_water.empty else 0
        
        hedef_su = 3000
        fark = hedef_su - bugun_su
        
        st.metric(label="Bugün İçilen Su", value=f"{bugun_su} ml", delta=f"{max(0, fark)} ml kaldı", delta_color="inverse" if fark > 0 else "normal")
        st.progress(min(bugun_su / float(hedef_su), 1.0))
        
        wc1, wc2, wc3 = st.columns(3)
        su_artti = False
        with wc1:
            if st.button("🥤 +250ml İçtim", use_container_width=True): bugun_su += 250; su_artti = True
        with wc2:
            if st.button("🚰 +500ml İçtim", use_container_width=True): bugun_su += 500; su_artti = True
        with wc3:
            if st.button("❌ -250ml Düş", use_container_width=True): bugun_su = max(0, bugun_su - 250); su_artti = True
            
        if su_artti:
            yeni_water = pd.DataFrame([{"Tarih": bugun_str, "SuMiktari_ml": bugun_su}])
            df_water = df_water[df_water['Tarih'] != bugun_str]
            df_water = pd.concat([df_water, yeni_water], ignore_index=True)
            save_csv(df_water, WATER_FILE)
            st.experimental_rerun() if hasattr(st, 'experimental_rerun') else st.rerun()

# --- TAB 2: AKILLI KOÇLUK ---
with tab2:
    st.markdown("### 🧠 Gelişim Duraklaması (Plato) Tespiti ve Akıllı Diyet")
    
    df_data = load_data()
    cc1, cc2 = st.columns([1, 2])
    with cc1:
        hedef_v = st.selectbox("Algoritma Amacınızı Seçin", ["Kilo Vermek (Definasyon)", "Kas Yapmak (Bulking)"], index=0)
        alerjiler_input = st.text_input("Alerjik Olduğunuz Besinler:", placeholder="Örn: Fıstık, Yulaf")
        btn_hesapla = st.button("Hesapla & Taktiği Güncelle")
        
    plateau_metni = ""
    kalori_tavsiyesi = "Güncel kalorinizde kalmaya devam edin."
    
    if not df_data.empty and len(df_data) >= 7:
        df_data['DT'] = pd.to_datetime(df_data['Tarih'])
        son_kayit = df_data.iloc[-1]
        yedi_gun_once = son_kayit['DT'] - timedelta(days=7)
        gecmis_veriler = df_data[df_data['DT'] <= yedi_gun_once]
        
        if not gecmis_veriler.empty:
            onceki_kayit = gecmis_veriler.iloc[-1]
            kilo_farki = round(son_kayit['Kilo'] - onceki_kayit['Kilo'], 2)
            
            if "Vermek" in hedef_v:
                if kilo_farki > 0:
                    plateau_metni = f"🚨 **PLATEAU TESPİT EDİLDİ:** Son 7 günde kilo verimi durdu (Fark: {kilo_farki} kg)."
                    kalori_tavsiyesi = "🔴 **Diyet Güncellemesi:** Vücut metabolizmanız alıştı. Günlük kalori alımınızı **-200 kcal** azaltın veya Kardiyo sürenizi %20 artırın."
                elif kilo_farki < -1.5:
                    plateau_metni = f"⚠️ Çok Hızlı Kilo Kaybı ({kilo_farki} kg)."
                    kalori_tavsiyesi = "🟡 **Diyet Güncellemesi:** Kas erimesi riski (Katabolik evre)! Günlük kaloriyi **+150 kcal** artırabilirsiniz."
                else:
                    plateau_metni = f"✅ Harika ilerliyorsun! Son haftada ideal seviyede {abs(kilo_farki)} kg verdin."
            else:
                if kilo_farki <= 0:
                    plateau_metni = f"🚨 **GELİŞİM TESPİTİ:** Son 7 günde vücut kitleniz sabit kaldı veya düştü."
                    kalori_tavsiyesi = "🔵 **Diyet Güncellemesi:** Hücrelerin büyümek için enerjiye ihtiyacı var (Anabolik durum için). Kaloriyi **+250 kcal/gün** (Özellikle kompleks Karbonhidrat) artırın."
                else:
                    plateau_metni= f"✅ Harika ilerliyorsun! Son haftada {kilo_farki} kg kas hacmi veya kilo aldın."
    else:
        plateau_metni = "⏳ Lütfen analiz işlemi için sol menüden sistemime farklı tarihlere ait en az 7 adet günlük vücut verisi girin."

    with cc2:
        if plateau_metni:
            if "🚨" in plateau_metni or "⚠️" in plateau_metni:
                st.error(plateau_metni)
                st.warning(kalori_tavsiyesi)
            elif "✅" in plateau_metni:
                st.success(plateau_metni)
            else:
                st.info(plateau_metni)
                
    st.divider()
    
    if btn_hesapla or not alerjiler_input:
        alerji_listesi = [a.strip().lower() for a in alerjiler_input.split(",") if a.strip()]
        
        # Dinamik Diyet
        diyet_temel = [
            "Kahvaltı: 100gr Pirinç Unu / Yulaf + 3 Tam Organik Yumurta + 1 Bardak Süt",
            "Ara Öğün 1: 30gr Çiğ Badem / Fıstık + 1 Porsiyon Antioksidan Yeşil Elma",
            "Öğle: 200gr Izgara Tavuk Göğsü + 150gr Basmati Pilav + Buharda Brokoli",
            "Ara Öğün 2: 1 Kase Lor Peyniri (Kalsiyum) veya Kefir",
            "Akşam: 200gr Fırında Somon Balığı + Bol Yeşillikli Salata (1 yk Zeytinyağlı)",
            "Gece Uyumadan: Rahatlatıcı Papatya/Yeşil Çay + 2 Adet Ceviz"
        ]
        f_diyet_html = ""
        for u in diyet_temel:
            if any(a in u.lower() for a in alerji_listesi) and alerji_listesi:
                f_diyet_html += f'<li style="color:#ef4444; text-decoration:line-through; margin-bottom:10px;">🚫 {u} <span style="font-size:12px; background:#fee2e2; color:#991b1b; padding:2px 6px; border-radius:4px; margin-left:5px;">Çıkarıldı</span></li>'
            else:
                f_diyet_html += f'<li style="margin-bottom:10px; color:#1f2937;">✅ {u}</li>'
                
        # Antrenman Hacmi Modal
        if "Vermek" in hedef_v:
            w_items = [
                "Pazartesi: Tüm Vücut HIIT (4 Tur) + 20 Dk Eğimli Bant Yürüyüşü",
                "Salı: Dinlenme veya Aktif Esneme (Pilates / Yoga)",
                "Çarşamba: Yoğun Bacak & Karın Çalışması + İp Atlama (10 Dk)",
                "Perşembe: Tam Dinlenme veya Uzun Tempolu Yürüyüş",
                "Cuma: İtme/Çekme Süper Set Ağırlık Antrenmanı + 30 Dk Eliptik",
                "Hafta Sonu: Doğa Yürüyüşü veya Bisiklet Aktivitesi"
            ]
        else:
            w_items = [
                "Pazartesi: İtme Günü (Göğüs Press 4x8, Omuz Press 3x10, Arka Kol)",
                "Salı: Çekme Günü (Barbell Row 4x8, Lat Pulldown 3x10, Pazu Curl)",
                "Çarşamba: Sinerjik Dinlenme / Karın Antrenmanı (Plank 3x1dk)",
                "Perşembe: Bacak Günü (Squat 4x8, Leg Press 3x12, Kalf)",
                "Cuma: Üst Vücut (Hypertrophy) - İzole Göğüs & Sırt Hareketleri",
                "Hafta Sonu: Kas Onarımı ve Dinlenme"
            ]
        
        w_html = "".join([f'<li style="margin-bottom: 12px; font-weight: 500; color: #1f2937;"><span style="color:#db2777;">⚡</span> {i}</li>' for i in w_items])

        col_d, col_w = st.columns(2)
        col_d.markdown(f'<div style="background:#f0fdf4; padding:20px; border-radius:15px; border-left:6px solid #22c55e;"><h3 style="color:#166534; margin-top:0;">🍽️ Smart Diyet Listesi</h3><ul style="list-style:none; padding-left:0;">{f_diyet_html}</ul></div>', unsafe_allow_html=True)
        col_w.markdown(f'<div style="background:#fdf2f8; padding:20px; border-radius:15px; border-left:6px solid #db2777;"><h3 style="color:#9d174d; margin-top:0;">🏋️ Rutin Antrenman Planı</h3><ul style="list-style:none; padding-left:0;">{w_html}</ul></div>', unsafe_allow_html=True)


# --- TAB 3: ANTRENMAN GÜNLÜĞÜ (SET & REP TRACKER) ---
with tab3:
    st.markdown("### 🏋️ Set & Rep Tracker (Progressive Overload Modülü)")
    
    wc1, wc2 = st.columns([2, 1])
    with wc1:
        egzersizler = ["Bench Press", "Squat", "Deadlift", "Overhead Press", "Barbell Row", "Dumbbell Curl", "Lat Pulldown", "Leg Press"]
        secilen_hareket = st.selectbox("Egzersiz Seç", egzersizler)
        
        df_workout = load_workout()
        gecmis = df_workout[df_workout['Egzersiz'] == secilen_hareket]
        
        if not gecmis.empty:
            son_kayit = gecmis.iloc[-1]
            st.success(f"📈 **Progressive Overload Önerisi:** \n\nÖnceki İdman Maksimumun: **{son_kayit['Agirlik']} kg** ile **{son_kayit['Tekrar']} tekrar** \n\nKas gelişimi için bu idmanda **{float(son_kayit['Agirlik']) + 2.5} kg** denemelisin!")
        else:
            st.info(f"'{secilen_hareket}' için daha önce veri kaydetmemişsin. İlk başlangıç ağırlığını belirle!")
            
        with st.form("set_form"):
            cc1, cc2, cc3 = st.columns(3)
            with cc1:
                set_no = st.number_input("Set No", min_value=1, max_value=10, value=1)
            with cc2:
                tekrar = st.number_input("Tekrar (Rep)", min_value=1, max_value=50, value=10)
            with cc3:
                agirlik = st.number_input("Ağırlık (kg)", min_value=0.0, max_value=300.0, value=20.0, step=2.5)
                
            ekle_b = st.form_submit_button("Seti Günlüğe Kaydet 🔥")
            if ekle_b:
                yeni = pd.DataFrame([{"Tarih": str(datetime.today().date()), "Egzersiz": secilen_hareket, "Set": set_no, "Tekrar": tekrar, "Agirlik": agirlik, "RPE": 8}])
                df_workout = pd.concat([df_workout, yeni], ignore_index=True)
                save_csv(df_workout, WORKOUT_FILE)
                st.success("Set Kaydedildi! Harika ilerliyorsun, gelişime devam.")
                
        with st.expander("Geçmiş Antrenman Kayıtlarım (Tablo)"):
            st.dataframe(df_workout.tail(15), use_container_width=True)
                
    with wc2:
        render_1rm_calculator()

# --- TAB 4: DETAYLI ANALİZ ---
with tab4:
    st.markdown("### 📈 Gelişim Grafikleri ve Veri Analizi")
    df_chart = load_data()
    if df_chart.empty:
        st.info("Kayıtlı Vücut Analiz verisi bulunamadı. Sol menüden giriş yapabilirsiniz.")
    else:
        # Convert date to display beautifully
        df_chart['Tarih'] = pd.to_datetime(df_chart['Tarih'])
        df_chart = df_chart.set_index("Tarih")
        
        gh1, gh2, gh3 = st.columns(3)
        with gh1:
            st.markdown("##### Kilo Eğilimi (kg)")
            st.line_chart(df_chart[['Kilo']], color="#3b82f6", use_container_width=True)
        with gh2:
            st.markdown("##### Yağ Oranı Eğilimi (%)")
            st.line_chart(df_chart[['YagOrani']], color="#ef4444", use_container_width=True)
        with gh3:
            st.markdown("##### Bel Çevresi İncelmesi (cm)")
            st.line_chart(df_chart[['BelCevresi']], color="#10b981", use_container_width=True)
            
        st.markdown("##### Ham Veri Tablosu")
        st.dataframe(df_chart, use_container_width=True)
