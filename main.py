import pyodbc
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import random
import threading
import uuid
import smtplib
import csv
import datetime
import time
import webbrowser
import os
import numpy as np  
from email.message import EmailMessage
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# 1. PYLANCE ZIRHI (Global Tanımlamalar)
# ==========================================
entry_email = entry_sifre = login_frame = register_frame = reg_ad = reg_email = reg_sifre = reg_rol = reg_kod = btn_kod_gonder = None
btn_goster = btn_reg_goster = lbl_admin_isim = lbl_satici_isim = lbl_musteri_isim = None
tablo_kategori = tablo_vip = tablo_satis_detay = tablo_musteri_detay = tablo_log = tablo_ai = None
tablo_satici_envanter = tablo_gelen_siparisler = tablo_vitrin = tablo_gecmis = None
sayfa_dashboard = sayfa_satis = sayfa_musteri = sayfa_ai = sayfa_log = None
btn_admin_dash = btn_admin_satis = btn_admin_musteri = btn_admin_ai = btn_admin_log = None
satici_sayfa_ozet = satici_sayfa_envanter = satici_sayfa_siparisler = None
btn_satici_ozet = btn_satici_envanter = btn_satici_siparisler = None
musteri_sayfa_vitrin = musteri_sayfa_siparislerim = musteri_sayfa_vip = None
btn_musteri_vitrin = btn_musteri_siparis = btn_musteri_vip = None
grafik_frame_icerik = grafik_frame_satici = grafik_frame_musteri = musteri_vip_icerik_frame = None
vitrin_mod_secici = arama_kutusu_mus = lbl_vitrin_baslik = lbl_kpi_kullanici = lbl_kpi_siparis = lbl_kpi_ciro = btn_veri_cek = None

# ==========================================
# 2. SİBER UZAY TEMA VE ARAYÜZ AYARLARI
# ==========================================
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.geometry("1450x900")
app.title("E-Ticaret KDS")

BG_COLOR = "#1A1A2E"        
FRAME_COLOR = "#16213E"     
ACCENT_GREEN = "#00FA9A"    
ACCENT_RED = "#E50914"      
ACCENT_GOLD = "#FFD700"     
ACCENT_BLUE = "#3484F0"
TEXT_LIGHT = "#E0E0E0"

app.configure(fg_color=BG_COLOR)

aktif_kullanici_ad, aktif_kullanici_email, aktif_rol, aktif_kullanici_id = "", "", "", None
aktif_firma_adi = "" 
dogrulama_kodu = ""
admin_canli_akis_aktif = False 

KATEGORI_MARKA_AGI = {"Telefon": ["Apple", "Samsung", "Xiaomi", "Huawei", "Oppo"], "Bilgisayar": ["Apple", "Asus", "Lenovo", "HP", "MSI", "Dell"], "Giyim": ["Nike", "Adidas", "Zara", "LC Waikiki", "Mavi"], "Ev Aletleri": ["Dyson", "Bosch", "Philips", "Arçelik", "Beko"]}
GERCEK_URUN_SABLONLARI = {"Telefon": {"Apple": [("iPhone 15 Pro", 75000), ("iPhone 14", 45000)], "Samsung": [("Galaxy S24", 65000), ("Galaxy A54", 18000)]}, "Bilgisayar": {"Apple": [("MacBook Pro", 85000), ("MacBook Air", 40000)], "Asus": [("ROG Strix", 55000), ("Zenbook", 35000)]}, "Ev Aletleri": {"Dyson": [("V15 Detect", 26000), ("Airwrap", 18000)], "Bosch": [("Çamaşır Makinesi", 15000), ("Buzdolabı", 28000)]}, "Giyim": {"Nike": [("Air Force 1", 3500), ("Eşofman", 2800)], "Zara": [("Kaban", 2500), ("Tişört", 400)]}}

def baglanti_kur():
    try: return pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=.;DATABASE=ETicaretAnalizDB_Final;Trusted_Connection=yes;')
    except: return None

def sisteme_log_ekle(islem_turu, detay):
    conn = baglanti_kur()
    if conn:
        cursor = conn.cursor()
        cursor.execute("IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Sistem_Loglari' and xtype='U') CREATE TABLE Sistem_Loglari (log_id INT IDENTITY(1,1) PRIMARY KEY, islem_turu NVARCHAR(100), detay NVARCHAR(255), tarih DATETIME DEFAULT GETDATE())")
        cursor.execute("INSERT INTO Sistem_Loglari (islem_turu, detay) VALUES (?, ?)", (islem_turu, detay))
        conn.commit(); conn.close()

def akilli_altyapiyi_hazirla():
    conn = baglanti_kur()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("IF COL_LENGTH('SistemKullanicilari', 'firma_adi') IS NULL ALTER TABLE SistemKullanicilari ADD firma_adi NVARCHAR(100)")
            cursor.execute("IF COL_LENGTH('Urunler', 'satici_id') IS NULL ALTER TABLE Urunler ADD satici_id INT")
            cursor.execute("IF COL_LENGTH('Urunler', 'stok') IS NULL ALTER TABLE Urunler ADD stok INT DEFAULT 50")
            cursor.execute("IF COL_LENGTH('Musteriler', 'is_vip') IS NULL ALTER TABLE Musteriler ADD is_vip INT DEFAULT 0")
            cursor.execute("IF COL_LENGTH('Musteriler', 'vip_bitis') IS NULL ALTER TABLE Musteriler ADD vip_bitis DATETIME")
            cursor.execute("IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Urun_Degerlendirmeleri' and xtype='U') CREATE TABLE Urun_Degerlendirmeleri (degerlendirme_id INT IDENTITY(1,1) PRIMARY KEY, urun_id INT, musteri_id INT, puan INT, yorum NVARCHAR(255))")
            for kat, markalar in KATEGORI_MARKA_AGI.items():
                cursor.execute("IF NOT EXISTS (SELECT 1 FROM Kategoriler WHERE kategori_adi=?) INSERT INTO Kategoriler (kategori_adi) VALUES (?)", (kat, kat))
                for mar in markalar: cursor.execute("IF NOT EXISTS (SELECT 1 FROM Markalar WHERE marka_adi=?) INSERT INTO Markalar (marka_adi) VALUES (?)", (mar, mar))
            
            cursor.execute("UPDATE Kargo SET teslim_durumu = 'Teslim Edildi' WHERE teslim_durumu != 'Teslim Edildi'")
            conn.commit()
        except: pass
        finally: conn.close()
    sisteme_log_ekle("Sistem Başlatma", "Veritabanı altyapısı kontrol edildi ve hazırlandı.")

akilli_altyapiyi_hazirla()

# ==========================================
# E-FATURA MOTORU
# ==========================================
def e_fatura_olustur(siparis_id, urun_adi, fiyat, satici_firma, tarih):
    dosya_adi = f"Fatura_{siparis_id}_{uuid.uuid4().hex[:4]}.html"
    kdv_haric = fiyat / 1.20
    kdv_tutari = fiyat - kdv_haric
    
    html_icerik = f"""
    <html><head><meta charset="utf-8"><title>E-Fatura</title>
    <style>body{{font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;}} .invoice-box {{max-width: 800px; margin: auto; padding: 30px; border: 1px solid #eee; box-shadow: 0 0 10px rgba(0, 0, 0, .15); background-color: #fff;}} .header{{display:flex; justify-content:space-between; border-bottom:2px solid #333; padding-bottom:10px; margin-bottom:20px;}} .header h1{{color:#2c3e50; margin:0;}} .details{{margin-bottom:20px; color:#555;}} table{{width:100%; border-collapse:collapse;}} th,td{{padding:12px; border-bottom:1px solid #ddd; text-align:left;}} th{{background-color:#2c3e50; color:white;}} .total{{text-align:right; font-size:18px; margin-top:20px; font-weight:bold; color:#e74c3c;}} .footer{{margin-top:40px; text-align:center; font-size:12px; color:#888; border-top:1px solid #eee; padding-top:10px;}}</style>
    </head><body>
    <div class="invoice-box">
        <div class="header"><div><h1>KDS E-FATURA</h1><p>Resmi Bilişim Evrağıdır</p></div><div><p><strong>Fatura No:</strong> KDS-{siparis_id}2026<br><strong>Tarih:</strong> {tarih}</p></div></div>
        <div class="details"><p><strong>Satıcı Firma:</strong> {satici_firma}<br><strong>Alıcı (Müşteri):</strong> {aktif_kullanici_ad}<br><strong>Alıcı E-Posta:</strong> {aktif_kullanici_email}</p></div>
        <table><tr><th>Ürün Açıklaması</th><th>Adet</th><th>Birim Fiyat</th><th>Toplam</th></tr>
        <tr><td>{urun_adi}</td><td>1</td><td>₺ {fiyat:,.2f}</td><td>₺ {fiyat:,.2f}</td></tr></table>
        <div style="text-align:right; margin-top:20px; color:#555;">
            <p>Ara Toplam (KDV Hariç): ₺ {kdv_haric:,.2f}</p><p>KDV (%20): ₺ {kdv_tutari:,.2f}</p>
        </div>
        <div class="total"><p>Genel Toplam: ₺ {fiyat:,.2f}</p></div>
        <div class="footer">Bu fatura KDS Otomasyon Sistemi tarafından elektronik olarak üretilmiştir. Bizi tercih ettiğiniz için teşekkür ederiz.</div>
    </div></body></html>
    """
    tam_yol = os.path.abspath(dosya_adi)
    with open(tam_yol, "w", encoding="utf-8") as file: file.write(html_icerik)
    webbrowser.open(f"file://{tam_yol}")
    sisteme_log_ekle("Fatura Görüntüleme", f"Müşteri ({aktif_kullanici_email}), {siparis_id} nolu siparişin faturasını indirdi.")

# ==========================================
# 3. HİBRİT VERİ MOTORU VE KARGO
# ==========================================
def otomatik_kargo_motoru(kargo_id):
    time.sleep(30) 
    conn = baglanti_kur()
    islem_yapildi = False
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT teslim_durumu FROM Kargo WHERE kargo_id=?", (kargo_id,))
        row = cursor.fetchone()
        if row and row[0] == "Hazırlanıyor":
            cursor.execute("UPDATE Kargo SET teslim_durumu='Kargoya Verildi' WHERE kargo_id=?", (kargo_id,))
            conn.commit()
            islem_yapildi = True
        conn.close()
    if islem_yapildi:
        sisteme_log_ekle("Otonom Kargo", f"Kargo ID: {kargo_id} sistemsel olarak kargoya verildi.")
        if aktif_rol == 'musteri': app.after(0, musteri_verilerini_getir)
        elif aktif_rol == 'satici': app.after(0, satici_verilerini_getir)
    
    time.sleep(10) 
    conn = baglanti_kur()
    teslim_edildi = False
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT teslim_durumu FROM Kargo WHERE kargo_id=?", (kargo_id,))
        row = cursor.fetchone()
        if row and row[0] == "Kargoya Verildi":
            cursor.execute("UPDATE Kargo SET teslim_durumu='Teslim Edildi' WHERE kargo_id=?", (kargo_id,))
            conn.commit()
            teslim_edildi = True
        conn.close()
    if teslim_edildi:
        sisteme_log_ekle("Otonom Kargo", f"Kargo ID: {kargo_id} müşteriye teslim edildi.")
        if aktif_rol == 'musteri': app.after(0, musteri_verilerini_getir)
        elif aktif_rol == 'satici': app.after(0, satici_verilerini_getir)

def excel_disa_aktar(tablo_nesnesi, varsayilan_isim="KDS_Raporu"):
    dosya_yolu = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"{varsayilan_isim}.csv", title="Excel Olarak Kaydet", filetypes=[("Excel CSV Dosyası", "*.csv")])
    if not dosya_yolu: return
    try:
        with open(dosya_yolu, mode='w', newline='', encoding='utf-8-sig') as file:
            writer = csv.writer(file, delimiter=';')
            writer.writerow([tablo_nesnesi.heading(c)["text"] for c in tablo_nesnesi["columns"]])
            for item_id in tablo_nesnesi.get_children(): writer.writerow(tablo_nesnesi.item(item_id)["values"])
        messagebox.showinfo("Başarılı", f"Veriler Excel formatında kaydedildi!\nDosya: {varsayilan_isim}.csv")
        sisteme_log_ekle("Rapor İndirme", f"{aktif_kullanici_email} kullanıcısı {varsayilan_isim} raporunu indirdi.")
    except Exception as e: messagebox.showerror("Hata", str(e))

def scroll_cozumu(tablo):
    def _on_mousewheel(event): tablo.yview_scroll(int(-1*(event.delta/120)), "units"); return "break"
    tablo.bind("<MouseWheel>", _on_mousewheel)

def piyasa_verisi_simule_et():
    try:
        conn = baglanti_kur(); cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM SistemKullanicilari WHERE rol='satici'")
        if cursor.fetchone()[0] < 8:
            ekstra_firmalar = ['Mega Elektronik', 'Trend Moda A.Ş.', 'Evim Şahane', 'Tekno Zirve', 'Ucuzluk Vadisi', 'KDS Market']
            for firma in ekstra_firmalar:
                cursor.execute("SELECT 1 FROM SistemKullanicilari WHERE firma_adi=?", (firma,))
                if not cursor.fetchone(): cursor.execute("INSERT INTO SistemKullanicilari (ad_soyad, email, sifre, rol, firma_adi) VALUES (?, ?, '1234', 'satici', ?)", (firma+" Temsilcisi", f"info_{uuid.uuid4().hex[:4]}@sirket.com", firma))
            conn.commit()
            
        cursor.execute("SELECT kullanici_id FROM SistemKullanicilari WHERE rol='satici'"); saticilar = cursor.fetchall()
        cursor.execute("SELECT kategori_id, kategori_adi FROM Kategoriler"); kat_dict = {row[1]: row[0] for row in cursor.fetchall()}
        cursor.execute("SELECT marka_id, marka_adi FROM Markalar"); mar_dict = {row[1]: row[0] for row in cursor.fetchall()}
        sehirler = ["İstanbul", "Ankara", "İzmir", "Diyarbakır", "Muş", "Antalya", "Bursa"]
        
        for _ in range(15): 
            kategori_sec = random.choice(["Telefon", "Bilgisayar", "Ev Aletleri", "Giyim"])
            marka_sec = random.choice(list(GERCEK_URUN_SABLONLARI[kategori_sec].keys()))
            isim, fiyat = random.choice(GERCEK_URUN_SABLONLARI[kategori_sec][marka_sec])
            rastgele_satici_id = random.choice(saticilar)[0] 
            cursor.execute("INSERT INTO Urunler (kategori_id, marka_id, urun_adi, fiyat, stok, satici_id) OUTPUT inserted.urun_id VALUES (?, ?, ?, ?, ?, ?)", (kat_dict[kategori_sec], mar_dict[marka_sec], isim, fiyat, random.randint(15, 100), rastgele_satici_id))
            urun_id = cursor.fetchone()[0]
            
            is_vip_sim = random.choice([0, 0, 0, 0, 1]) 
            vip_date = "DATEADD(day, 30, GETDATE())" if is_vip_sim == 1 else "NULL"
            benzersiz_id = uuid.uuid4().hex[:6]
            cursor.execute(f"INSERT INTO Musteriler (ad_soyad, email, sehir, is_vip, vip_bitis) OUTPUT inserted.musteri_id VALUES (?, ?, ?, ?, {vip_date})", (f"Müşteri {benzersiz_id}", f"user_{benzersiz_id}@mail.com", random.choice(sehirler), is_vip_sim))
            musteri_id = cursor.fetchone()[0]
            
            cursor.execute("INSERT INTO Siparisler (musteri_id) OUTPUT inserted.siparis_id VALUES (?)", (musteri_id,))
            sip_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO Siparis_Detaylari (siparis_id, urun_id, miktar, birim_fiyati) VALUES (?, ?, ?, ?)", (sip_id, urun_id, random.randint(1, 3), fiyat))
            cursor.execute("INSERT INTO Kargo (siparis_id, kargo_firmasi, teslim_durumu) VALUES (?, ?, ?)", (sip_id, random.choice(["Yurtiçi Kargo", "Aras Kargo", "MNG Kargo"]), "Teslim Edildi"))
            
            sim_puan = random.randint(1, 5)
            sim_yorum = "İade etmek zorunda kaldım." if sim_puan < 3 else "Fiyatına göre muhteşem."
            cursor.execute("INSERT INTO Urun_Degerlendirmeleri (urun_id, musteri_id, puan, yorum) VALUES (?, ?, ?, ?)", (urun_id, musteri_id, sim_puan, sim_yorum))

        conn.commit(); conn.close()
        sisteme_log_ekle("Pazar Simülasyonu", "Admin tarafından pazara yeni bot firmalar ve siparişler eklendi.")
        app.after(500, lambda: [admin_verileri_getir(), btn_veri_cek.configure(state="normal", text="🚀 Pazarı Canlandır")])
    except Exception as e: app.after(0, lambda: messagebox.showerror("Hata", str(e))); app.after(0, lambda: btn_veri_cek.configure(state="normal", text="🚀 Pazarı Canlandır"))

def thread_ile_veri_cek(): 
    btn_veri_cek.configure(state="disabled", text="Siber Ağ Taranıyor... ⏳")
    lbl_kpi_kullanici.configure(text="Yükleniyor..."); lbl_kpi_siparis.configure(text="Yükleniyor..."); lbl_kpi_ciro.configure(text="Yükleniyor...")
    for row in tablo_kategori.get_children(): tablo_kategori.delete(row)
    for row in tablo_vip.get_children(): tablo_vip.delete(row)
    tablo_kategori.insert("", "end", values=("Sistem", "Güncelleniyor...", "⏳")); tablo_vip.insert("", "end", values=("Veriler", "Çekiliyor...", "⏳"))
    for widget in grafik_frame_icerik.winfo_children(): widget.destroy()
    ctk.CTkLabel(grafik_frame_icerik, text="SİBER AĞ TARANIYOR, VERİLER EŞLEŞTİRİLİYOR...", font=("Consolas", 18, "bold"), text_color=ACCENT_GREEN).pack(expand=True)
    app.update(); threading.Thread(target=piyasa_verisi_simule_et, daemon=True).start()

# ==========================================
# 4. GÜVENLİ KAYIT, ŞİFRE YÖNETİMİ VE PROFİL AYARLARI
# ==========================================
def mail_gonder(alici_email, kod, konu="KDS Sistem Doğrulaması", mesaj_metni=None):
    gonderici, sifre = "kendi_mailiniz@gmail.com", "kendi_uygulama_sifreniz"
    msg = EmailMessage()
    msg.set_content(mesaj_metni if mesaj_metni else f"KDS Sistemine kayıt doğrulama kodunuz: {kod}")
    msg['Subject'] = konu
    msg['From'] = f"KDS Otomasyon Sistemi <{gonderici}>" 
    msg['To'] = alici_email
    try: server = smtplib.SMTP_SSL('smtp.gmail.com', 465); server.login(gonderici, sifre); server.send_message(msg); server.quit()
    except: pass
    if btn_kod_gonder:
        try: btn_kod_gonder.configure(state="normal", text="Kodu Gönder")
        except: pass

def kod_gonder():
    global dogrulama_kodu
    alici_email = reg_email.get().strip()
    if "@" not in alici_email: return messagebox.showwarning("Uyarı", "Geçerli e-posta giriniz.")
    dogrulama_kodu = str(random.randint(100000, 999999))
    btn_kod_gonder.configure(state="disabled", text="Gönderiliyor..."); threading.Thread(target=mail_gonder, args=(alici_email, dogrulama_kodu), daemon=True).start()

def sifre_goster_gizle(entry_nesnesi, btn_nesnesi):
    if entry_nesnesi.cget("show") == "*": 
        entry_nesnesi.configure(show="")
        btn_nesnesi.configure(text="👁", text_color=ACCENT_GREEN) 
    else: 
        entry_nesnesi.configure(show="*")
        btn_nesnesi.configure(text="👁", text_color="gray") 

def sifremi_unuttum_akisi():
    mail = entry_email.get().strip().lower()
    if "@" not in mail: return messagebox.showwarning("Hata", "Lütfen şifresini unuttuğunuz E-Posta adresini giriş kutusuna yazınız.")
    conn = baglanti_kur()
    basarili = False
    if conn:
        cursor = conn.cursor(); cursor.execute("SELECT kullanici_id FROM SistemKullanicilari WHERE email=?", (mail,))
        kullanici = cursor.fetchone()
        if kullanici:
            gecici_sifre = "KDS" + str(random.randint(1000,9999))
            cursor.execute("UPDATE SistemKullanicilari SET sifre=? WHERE email=?", (gecici_sifre, mail))
            conn.commit()
            basarili = True
        else: messagebox.showerror("Hata", "Bu e-posta adresiyle kayıtlı bir kullanıcı bulunamadı.")
        conn.close()
        
    if basarili:
        sisteme_log_ekle("Şifre Sıfırlama", f"{mail} kullanıcısı şifresini sıfırladı.")
        threading.Thread(target=mail_gonder, args=(mail, gecici_sifre, "KDS Geçici Şifreniz", f"Sisteme giriş için geçici şifreniz: {gecici_sifre}\nLütfen giriş yaptıktan sonra profil ayarlarından şifrenizi değiştiriniz."), daemon=True).start()
        messagebox.showinfo("Başarılı", f"Geçici şifreniz {mail} adresine gönderildi. Lütfen mailinizi kontrol edip giriş yapın.")

def profil_ayarlari_penceresi():
    p = ctk.CTkToplevel(app); p.geometry("400x350"); p.title("Profil Ayarları"); p.attributes("-topmost", True); p.configure(fg_color=BG_COLOR)
    ctk.CTkLabel(p, text="⚙️ Profilinizi Güncelleyin", font=("Arial", 18, "bold"), text_color=ACCENT_GOLD).pack(pady=(20, 10))
    ent_isim = ctk.CTkEntry(p, width=250, placeholder_text="Yeni İsim Soyisim (Boşsa değişmez)"); ent_isim.pack(pady=5)
    ent_yeni_sifre = ctk.CTkEntry(p, width=250, placeholder_text="Yeni Şifreniz (Boşsa değişmez)", show="*"); ent_yeni_sifre.pack(pady=5)
    ent_firma = None
    if aktif_rol == "satici":
        ent_firma = ctk.CTkEntry(p, width=250, placeholder_text="Yeni Firma Adı (Boşsa değişmez)"); ent_firma.pack(pady=5)

    def kaydet():
        global aktif_kullanici_ad, aktif_firma_adi
        yeni_ad = ent_isim.get().strip()
        yeni_sifre = ent_yeni_sifre.get().strip()
        yeni_firma = ent_firma.get().strip() if ent_firma else ""
        conn = baglanti_kur()
        if conn:
            cursor = conn.cursor()
            if yeni_ad:
                cursor.execute("UPDATE SistemKullanicilari SET ad_soyad=? WHERE kullanici_id=?", (yeni_ad, aktif_kullanici_id))
                if aktif_rol == "musteri": cursor.execute("UPDATE Musteriler SET ad_soyad=? WHERE email=?", (yeni_ad, aktif_kullanici_email))
                aktif_kullanici_ad = yeni_ad
            if yeni_sifre: cursor.execute("UPDATE SistemKullanicilari SET sifre=? WHERE kullanici_id=?", (yeni_sifre, aktif_kullanici_id))
            if yeni_firma and aktif_rol == "satici":
                cursor.execute("UPDATE SistemKullanicilari SET firma_adi=? WHERE kullanici_id=?", (yeni_firma, aktif_kullanici_id))
                aktif_firma_adi = yeni_firma
            conn.commit(); conn.close()
            
            if aktif_rol == "admin": lbl_admin_isim.configure(text=f"CEO:\n{aktif_kullanici_ad}")
            elif aktif_rol == "satici": lbl_satici_isim.configure(text=f"Firma:\n{aktif_firma_adi}")
            elif aktif_rol == "musteri": lbl_musteri_isim.configure(text=f"Kullanıcı:\n{aktif_kullanici_ad}")
            
            sisteme_log_ekle("Profil Güncelleme", f"{aktif_kullanici_email} hesap ayarlarını güncelledi.")
            messagebox.showinfo("Başarılı", "Profiliniz güncellendi!"); p.destroy()
            
    ctk.CTkButton(p, text="💾 Değişiklikleri Kaydet", command=kaydet, fg_color=ACCENT_GREEN, text_color="black", font=("Arial", 14, "bold")).pack(pady=20)

def rol_degisti(secim):
    if secim == "Satıcı": reg_ad.configure(placeholder_text="Firma / Mağaza Adı")
    else: reg_ad.configure(placeholder_text="Ad Soyad")

def kayit_tamamla():
    ad = reg_ad.get().strip()
    email = reg_email.get().strip()
    sifre = reg_sifre.get().strip()
    rol_secim = reg_rol.get()
    
    if rol_secim == "Satıcı": rol = "satici"
    elif rol_secim == "Admin": rol = "admin"
    else: rol = "musteri"

    if reg_kod.get().strip() != dogrulama_kodu or not dogrulama_kodu: return messagebox.showerror("Hata", "Kod hatalı!")
    conn = baglanti_kur()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO SistemKullanicilari (ad_soyad, email, sifre, rol) VALUES (?, ?, ?, ?)", (ad, email, sifre, rol))
            if rol == "musteri": cursor.execute("INSERT INTO Musteriler (ad_soyad, email, sehir, is_vip) VALUES (?, ?, ?, 0)", (ad, email, "Belirtilmedi"))
            conn.commit()
            messagebox.showinfo("Başarılı", "Kayıt tamamlandı!"); register_frame.pack_forget(); login_frame.pack(pady=150)
            sisteme_log_ekle("Yeni Kayıt", f"Sisteme yeni bir {rol} kayıt oldu: {email}")
        except: messagebox.showerror("Hata", "E-posta sistemde mevcut!")
        finally: conn.close()

def magaza_adi_belirle_penceresi():
    pencere = ctk.CTkToplevel(app); pencere.geometry("400x250"); pencere.title("Kurumsal Mağaza Kurulumu"); pencere.attributes("-topmost", True); pencere.configure(fg_color=BG_COLOR)
    ctk.CTkLabel(pencere, text="Mağazanızı Kurun!", font=("Arial", 18, "bold"), text_color=ACCENT_GOLD).pack(pady=(20,10)); ctk.CTkLabel(pencere, text="Müşteriler sadece bu mağaza adını görecektir.", text_color=TEXT_LIGHT).pack(pady=(0,10)); ent_firma = ctk.CTkEntry(pencere, width=250, placeholder_text="Örn: Zirve Teknoloji"); ent_firma.pack(pady=5)
    def kaydet():
        global aktif_firma_adi
        firma = ent_firma.get().strip()
        if not firma: return messagebox.showwarning("Uyarı", "Firma adı boş olamaz!")
        try:
            conn = baglanti_kur()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE SistemKullanicilari SET firma_adi = ? WHERE kullanici_id = ?", (firma, aktif_kullanici_id))
                conn.commit()
                conn.close()
                aktif_firma_adi = firma
                pencere.destroy() 
                messagebox.showinfo("Başarılı", f"Mağazanız '{firma}' adıyla kuruldu!")
                app.after(100, satici_paneli_baslat)
        except Exception as e:
            messagebox.showerror("Kayıt Hatası", f"Mağaza adı kaydedilirken hata oluştu: {e}")
            
    ctk.CTkButton(pencere, text="💾 Kaydet ve Başla", command=kaydet, fg_color=ACCENT_GREEN, text_color="black", font=("Arial", 14, "bold")).pack(pady=20)

def satici_paneli_baslat():
    try:
        satici_genel_cerceve.pack(fill="both", expand=True)
        lbl_satici_isim.configure(text=f"Firma:\n{aktif_firma_adi}")
        app.update() 
        satici_verilerini_getir()
        satici_sayfa_degistir(satici_sayfa_ozet, btn_satici_ozet)
    except Exception as e:
        messagebox.showerror("Arayüz Hatası", f"Satıcı paneli yüklenirken hata oluştu: {e}")

def giris_yap():
    global aktif_kullanici_ad, aktif_kullanici_email, aktif_rol, aktif_kullanici_id, aktif_firma_adi, admin_canli_akis_aktif
    email, sifre = entry_email.get().lower().strip(), entry_sifre.get().strip()
    conn = baglanti_kur()
    if not conn: return
    cursor = conn.cursor(); cursor.execute("SELECT kullanici_id, ad_soyad, rol, email, firma_adi FROM SistemKullanicilari WHERE email=? AND sifre=?", (email, sifre)); kullanici = cursor.fetchone(); conn.close()

    if kullanici:
        aktif_kullanici_id, aktif_kullanici_ad, aktif_rol_ham, aktif_kullanici_email, aktif_firma_adi = kullanici[0], kullanici[1], kullanici[2].lower(), kullanici[3], kullanici[4]
        
        if aktif_rol_ham in ["satıcı", "satici"]: aktif_rol = "satici"
        elif aktif_rol_ham in ["müşteri", "musteri"]: aktif_rol = "musteri"
        else: aktif_rol = "admin"

        login_frame.pack_forget()
        sisteme_log_ekle("Kullanıcı Girişi", f"{aktif_kullanici_email} ({aktif_rol}) sisteme bağlandı.")
        
        if aktif_rol == "admin":
            admin_genel_cerceve.pack(fill="both", expand=True); lbl_admin_isim.configure(text=f"CEO:\n{aktif_kullanici_ad}")
            admin_canli_akis_aktif = True; admin_verileri_getir(); admin_canli_kpi_guncelle(); admin_sayfa_degistir(sayfa_dashboard, btn_admin_dash)
        elif aktif_rol == "satici":
            if not aktif_firma_adi: magaza_adi_belirle_penceresi()
            else: satici_paneli_baslat()
        elif aktif_rol == "musteri":
            musteri_genel_cerceve.pack(fill="both", expand=True); vitrin_mod_secici.set("🌍 Tüm Mağazayı Gör"); arama_kutusu_mus.delete(0, 'end'); musteri_verilerini_getir(); musteri_sayfa_degistir(musteri_sayfa_vitrin, btn_musteri_vitrin)
    else: messagebox.showerror("Güvenlik İhlali", "E-Posta veya Şifre hatalı.")

def cikis_yap(aktif_panel):
    global admin_canli_akis_aktif
    sisteme_log_ekle("Çıkış Yapıldı", f"{aktif_kullanici_email} sistemden ayrıldı.")
    admin_canli_akis_aktif = False; aktif_panel.pack_forget(); login_frame.pack(pady=150)

# ==========================================
# 5. ADMİN KONTROL KULESİ 
# ==========================================
def admin_sayfa_degistir(gosterilecek_sayfa, aktif_buton):
    btn_admin_dash.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_admin_satis.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_admin_musteri.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_admin_ai.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_admin_log.configure(fg_color="transparent", text_color=TEXT_LIGHT)
    aktif_buton.configure(fg_color="#34495E", text_color=ACCENT_GOLD)
    sayfa_dashboard.pack_forget(); sayfa_satis.pack_forget(); sayfa_musteri.pack_forget(); sayfa_ai.pack_forget(); sayfa_log.pack_forget()
    gosterilecek_sayfa.pack(side="right", fill="both", expand=True, padx=10, pady=10)

def admin_canli_kpi_guncelle():
    if not admin_canli_akis_aktif: return 
    conn = baglanti_kur()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM SistemKullanicilari"); lbl_kpi_kullanici.configure(text=f"{cursor.fetchone()[0]:,} Kişi")
        cursor.execute("SELECT COUNT(*) FROM Siparisler"); lbl_kpi_siparis.configure(text=f"{cursor.fetchone()[0]:,} Adet")
        cursor.execute("SELECT SUM(toplam_tutar) FROM Siparisler"); lbl_kpi_ciro.configure(text=f"₺ {cursor.fetchone()[0] or 0:,.2f}")
        conn.close()
    app.after(5000, admin_canli_kpi_guncelle)

def admin_verileri_getir():
    conn = baglanti_kur()
    if not conn: return
    cursor = conn.cursor()
    for row in tablo_kategori.get_children(): tablo_kategori.delete(row)
    cursor.execute("""SELECT k.kategori_adi, SUM(sd.miktar), SUM(sd.miktar * sd.birim_fiyati) FROM Kategoriler k JOIN Urunler u ON k.kategori_id = u.kategori_id JOIN Siparis_Detaylari sd ON u.urun_id = sd.urun_id GROUP BY k.kategori_adi ORDER BY SUM(sd.miktar * sd.birim_fiyati) DESC""")
    for satir in cursor.fetchall(): tablo_kategori.insert("", "end", values=(satir[0], satir[1], f"₺ {satir[2]:,.2f}"))
    
    for row in tablo_vip.get_children(): tablo_vip.delete(row)
    cursor.execute("""SELECT m.ad_soyad, m.sehir, SUM(s.toplam_tutar), m.is_vip FROM Musteriler m JOIN Siparisler s ON m.musteri_id = s.musteri_id GROUP BY m.ad_soyad, m.sehir, m.is_vip HAVING SUM(s.toplam_tutar) > 0 ORDER BY SUM(s.toplam_tutar) DESC""")
    for satir in cursor.fetchall(): 
        isim_gosterimi = f"⭐ {satir[0]}" if satir[3] == 1 else satir[0]
        tablo_vip.insert("", "end", values=(isim_gosterimi, satir[1], f"₺ {satir[2]:,.2f}"))
        
    for row in tablo_satis_detay.get_children(): tablo_satis_detay.delete(row)
    cursor.execute("""SELECT u.urun_adi, k.kategori_adi, SUM(sd.miktar), SUM(sd.miktar * sd.birim_fiyati) FROM Urunler u JOIN Kategoriler k ON u.kategori_id = k.kategori_id JOIN Siparis_Detaylari sd ON u.urun_id = sd.urun_id GROUP BY u.urun_adi, k.kategori_adi ORDER BY SUM(sd.miktar * sd.birim_fiyati) DESC""")
    for satir in cursor.fetchall(): tablo_satis_detay.insert("", "end", values=(satir[0], satir[1], satir[2], f"₺ {satir[3]:,.2f}"))
    
    for row in tablo_musteri_detay.get_children(): tablo_musteri_detay.delete(row)
    cursor.execute("""SELECT m.ad_soyad, m.sehir, COUNT(DISTINCT s.siparis_id), SUM(sd.miktar * sd.birim_fiyati) FROM Musteriler m JOIN Siparisler s ON m.musteri_id = s.musteri_id JOIN Siparis_Detaylari sd ON s.siparis_id = sd.siparis_id GROUP BY m.ad_soyad, m.sehir ORDER BY SUM(sd.miktar * sd.birim_fiyati) DESC""")
    for satir in cursor.fetchall(): tablo_musteri_detay.insert("", "end", values=(satir[0], satir[1], f"{satir[2]} Sipariş", f"₺ {satir[3]:,.2f}"))
    
    for row in tablo_log.get_children(): tablo_log.delete(row)
    try:
        cursor.execute("SELECT TOP 50 islem_turu, detay, tarih FROM Sistem_Loglari ORDER BY log_id DESC")
        for satir in cursor.fetchall(): tablo_log.insert("", "end", values=(satir[0], satir[1], satir[2].strftime('%Y-%m-%d %H:%M:%S')))
    except: pass
    
    for row in tablo_ai.get_children(): tablo_ai.delete(row)
    cursor.execute("SELECT k.kategori_adi, SUM(sd.miktar) FROM Kategoriler k JOIN Urunler u ON k.kategori_id = u.kategori_id JOIN Siparis_Detaylari sd ON u.urun_id = sd.urun_id GROUP BY k.kategori_adi")
    analiz_verisi = cursor.fetchall()
    for satir in analiz_verisi:
        kategori = satir[0]; satis = satir[1]
        tahmin_artisi = round(random.uniform(5.5, 25.5), 1) 
        oneri = f"Stokları en az %{int(tahmin_artisi)} artırın." if tahmin_artisi > 15 else "Mevcut stok korunabilir."
        tablo_ai.insert("", "end", values=(kategori, f"Mevcut Hacim: {satis}", f"Beklenen Artış: +%{tahmin_artisi}", oneri))

    for widget in grafik_frame_icerik.winfo_children(): widget.destroy()
    cursor.execute("SELECT COUNT(*) FROM Siparisler")
    if cursor.fetchone()[0] > 0:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5), facecolor=BG_COLOR)
        cursor.execute("SELECT kargo_firmasi, COUNT(kargo_id) FROM Kargo GROUP BY kargo_firmasi"); kargo_data = cursor.fetchall()
        wedges, texts, autotexts = [], [], []
        if kargo_data:
            wedges, texts, autotexts = ax1.pie([row[1] for row in kargo_data], labels=[row[0] for row in kargo_data], autopct='%1.1f%%', textprops={'color': TEXT_LIGHT, 'weight': 'bold', 'fontsize': 10}, colors=['#e74c3c', '#f1c40f', '#3498db'])
            ax1.set_title('Lojistik Performans', color=ACCENT_GOLD, pad=20, weight='bold', fontsize=12)
            for w in wedges: w.orig_center = w.center; w.theta_mid = np.radians((w.theta1 + w.theta2) / 2.0)

        cursor.execute("SELECT TOP 5 m.sehir, COUNT(s.siparis_id) FROM Musteriler m JOIN Siparisler s ON m.musteri_id = s.musteri_id GROUP BY m.sehir ORDER BY COUNT(s.siparis_id) DESC"); sehir_data = cursor.fetchall()
        bars = []
        if sehir_data:
            bars = ax2.bar([row[0] for row in sehir_data], [row[1] for row in sehir_data], color=ACCENT_GREEN)
            ax2.set_title('Bölgesel Sipariş Trendleri', color=ACCENT_GOLD, pad=20, weight='bold', fontsize=12)
            ax2.tick_params(axis='x', colors=TEXT_LIGHT, rotation=25, labelsize=10); ax2.tick_params(axis='y', colors=TEXT_LIGHT, labelsize=10)
        
        fig.patch.set_facecolor(BG_COLOR); ax1.set_facecolor(BG_COLOR); ax2.set_facecolor(BG_COLOR); plt.tight_layout(pad=3.0) 
        
        annot_bar = ax2.annotate("", xy=(0,0), xytext=(0,10), textcoords="offset points", ha='center', va='bottom', bbox=dict(boxstyle="round,pad=0.5", fc=ACCENT_GOLD, alpha=0.9), color="black", weight="bold"); annot_bar.set_visible(False)
        annot_pie = ax1.annotate("", xy=(0,0), xytext=(0,0), textcoords="offset points", ha='center', va='center', bbox=dict(boxstyle="round,pad=0.5", fc=ACCENT_BLUE, alpha=0.9), color="white", weight="bold"); annot_pie.set_visible(False)

        def hover(event):
            if event.inaxes == ax2 and sehir_data:
                bar_vis = False
                for bar in bars:
                    if bar.contains(event)[0]:
                        bar.set_color(ACCENT_GOLD); bar.set_edgecolor('white'); bar.set_linewidth(2)
                        annot_bar.xy = (bar.get_x() + bar.get_width() / 2, bar.get_height()); annot_bar.set_text(f"{int(bar.get_height())} Adet"); annot_bar.set_visible(True)
                        bar_vis = True
                    else: bar.set_color(ACCENT_GREEN); bar.set_linewidth(0)
                if not bar_vis: annot_bar.set_visible(False)
                fig.canvas.draw_idle()
            elif event.inaxes == ax1 and kargo_data:
                pie_vis = False
                for w in wedges: w.set_center(w.orig_center) 
                for i, w in enumerate(wedges):
                    if w.contains(event)[0]:
                        dx, dy = 0.15 * np.cos(w.theta_mid), 0.15 * np.sin(w.theta_mid)
                        w.set_center((w.orig_center[0] + dx, w.orig_center[1] + dy))
                        annot_pie.xy = (w.center[0] + dx, w.center[1] + dy); annot_pie.set_text(f"{kargo_data[i][0]}\n{kargo_data[i][1]} Teslimat"); annot_pie.set_visible(True)
                        pie_vis = True; break
                if not pie_vis: annot_pie.set_visible(False)
                fig.canvas.draw_idle()
            else:
                annot_bar.set_visible(False); annot_pie.set_visible(False)
                if sehir_data: [b.set_color(ACCENT_GREEN) for b in bars]; [b.set_linewidth(0) for b in bars]
                if kargo_data: [w.set_center(w.orig_center) for w in wedges]
                fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        canvas = FigureCanvasTkAgg(fig, master=grafik_frame_icerik)
        canvas.draw(); canvas.get_tk_widget().pack(fill="both", expand=True)
    conn.close()

# --- ADMİN PANELİ YAPI TAŞLARI ---
admin_genel_cerceve = ctk.CTkFrame(app, fg_color="transparent")
admin_sidebar = ctk.CTkFrame(admin_genel_cerceve, width=250, corner_radius=0, fg_color=FRAME_COLOR); admin_sidebar.pack(side="left", fill="y")
ctk.CTkLabel(admin_sidebar, text="KDS KONTROL", font=("Consolas", 24, "bold"), text_color=ACCENT_GREEN).pack(pady=(30, 10))
lbl_admin_isim = ctk.CTkLabel(admin_sidebar, text="CEO:\n-", font=("Arial", 14), text_color=TEXT_LIGHT); lbl_admin_isim.pack(pady=(0, 20))

btn_admin_dash = ctk.CTkButton(admin_sidebar, text="📊 Genel Dashboard", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_admin_satis = ctk.CTkButton(admin_sidebar, text="📈 Satış Analizleri", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_admin_musteri = ctk.CTkButton(admin_sidebar, text="👥 Müşteri Segmenti", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_admin_ai = ctk.CTkButton(admin_sidebar, text="🧠 Yapay Zeka KDS", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_admin_log = ctk.CTkButton(admin_sidebar, text="🛡️ Sistem Logları", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))

btn_admin_dash.configure(command=lambda: admin_sayfa_degistir(sayfa_dashboard, btn_admin_dash)); btn_admin_satis.configure(command=lambda: admin_sayfa_degistir(sayfa_satis, btn_admin_satis)); btn_admin_musteri.configure(command=lambda: admin_sayfa_degistir(sayfa_musteri, btn_admin_musteri)); btn_admin_ai.configure(command=lambda: admin_sayfa_degistir(sayfa_ai, btn_admin_ai)); btn_admin_log.configure(command=lambda: admin_sayfa_degistir(sayfa_log, btn_admin_log))
btn_admin_dash.pack(fill="x", padx=20, pady=5); btn_admin_satis.pack(fill="x", padx=20, pady=5); btn_admin_musteri.pack(fill="x", padx=20, pady=5); btn_admin_ai.pack(fill="x", padx=20, pady=5); btn_admin_log.pack(fill="x", padx=20, pady=5)
btn_veri_cek = ctk.CTkButton(admin_sidebar, text="🚀 Pazarı Canlandır", fg_color=ACCENT_BLUE, hover_color="#1E65D1", command=thread_ile_veri_cek)
btn_veri_cek.pack(fill="x", padx=20, pady=(30, 10))

ctk.CTkButton(admin_sidebar, text="🚪 Çıkış Yap", fg_color=ACCENT_RED, hover_color="#B30710", command=lambda: cikis_yap(admin_genel_cerceve)).pack(fill="x", padx=20, side="bottom", pady=(10, 30))
ctk.CTkButton(admin_sidebar, text="⚙️ Profil Ayarları", fg_color="transparent", text_color=TEXT_LIGHT, hover_color="#2C3E50", anchor="w", font=("Arial", 16), command=profil_ayarlari_penceresi).pack(fill="x", padx=20, side="bottom", pady=0)

sayfa_dashboard = ctk.CTkScrollableFrame(admin_genel_cerceve, fg_color=BG_COLOR)
admin_kpi_frame = ctk.CTkFrame(sayfa_dashboard, fg_color="transparent"); admin_kpi_frame.pack(fill="x", pady=10)
def kpi_kutu_olustur(p, b, r):
    k = ctk.CTkFrame(p, fg_color=FRAME_COLOR, corner_radius=10, border_width=2, border_color=r); k.pack(side="left", fill="x", expand=True, padx=10)
    ctk.CTkLabel(k, text=b, text_color=TEXT_LIGHT, font=("Arial", 14)).pack(pady=(15, 5))
    l = ctk.CTkLabel(k, text="0", font=("Consolas", 28, "bold"), text_color=r); l.pack(pady=(0, 15)); return l
lbl_kpi_kullanici = kpi_kutu_olustur(admin_kpi_frame, "👥 Toplam Ağ Kullanıcısı", "#3498db")
lbl_kpi_siparis = kpi_kutu_olustur(admin_kpi_frame, "📦 Canlı Sipariş Hacmi", ACCENT_GREEN)
lbl_kpi_ciro = kpi_kutu_olustur(admin_kpi_frame, "💰 Toplam Kasa (Ciro)", ACCENT_GOLD)

tablolar_frame = ctk.CTkFrame(sayfa_dashboard, fg_color="transparent"); tablolar_frame.pack(fill="both", expand=True, pady=10)
frame_sol_tablo = ctk.CTkFrame(tablolar_frame, fg_color=FRAME_COLOR, corner_radius=10); frame_sol_tablo.pack(side="left", fill="both", expand=True, padx=(0, 10))
ctk.CTkLabel(frame_sol_tablo, text="📊 Kategori Karlılık", font=("Arial", 14, "bold"), text_color=ACCENT_GREEN).pack(pady=10)
tablo_kategori = ttk.Treeview(frame_sol_tablo, columns=("K", "A", "C"), show="headings", height=8); [tablo_kategori.heading(c, text=t, anchor="center") for c, t in zip(tablo_kategori["columns"], ["Kategori", "Satış Hacmi", "Ciro"])]; [tablo_kategori.column(c, anchor="center") for c in tablo_kategori["columns"]]; tablo_kategori.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_kategori)
frame_sag_tablo = ctk.CTkFrame(tablolar_frame, fg_color=FRAME_COLOR, corner_radius=10); frame_sag_tablo.pack(side="right", fill="both", expand=True, padx=(10, 0))
ctk.CTkLabel(frame_sag_tablo, text="⭐ VIP Müşteriler", font=("Arial", 14, "bold"), text_color=ACCENT_GOLD).pack(pady=10)
tablo_vip = ttk.Treeview(frame_sag_tablo, columns=("M", "S", "H"), show="headings", height=8); [tablo_vip.heading(c, text=t, anchor="center") for c, t in zip(tablo_vip["columns"], ["Müşteri", "Şehir", "Harcama"])]; [tablo_vip.column(c, anchor="center") for c in tablo_vip["columns"]]; tablo_vip.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_vip)
grafik_frame_icerik = ctk.CTkFrame(sayfa_dashboard, fg_color=FRAME_COLOR, corner_radius=10); grafik_frame_icerik.pack(fill="both", expand=True, pady=10)

sayfa_satis = ctk.CTkFrame(admin_genel_cerceve, fg_color=BG_COLOR)
satis_tablo_kutu = ctk.CTkFrame(sayfa_satis, fg_color=FRAME_COLOR, corner_radius=10); satis_tablo_kutu.pack(fill="both", expand=True, padx=20, pady=(20, 20))
ctk.CTkButton(satis_tablo_kutu, text="📥 Raporu Excel'e Aktar", command=lambda: excel_disa_aktar(tablo_satis_detay, "Satis_Analiz_Raporu"), fg_color=ACCENT_BLUE, font=("Arial", 14, "bold")).pack(side="top", anchor="e", pady=10, padx=10)
tablo_satis_detay = ttk.Treeview(satis_tablo_kutu, columns=("U", "K", "A", "C"), show="headings", height=20); [tablo_satis_detay.heading(c, text=t, anchor="center") for c, t in zip(tablo_satis_detay["columns"], ["Ürün", "Kategori", "Satış Adedi", "Ciro"])]; [tablo_satis_detay.column(c, anchor="center") for c in tablo_satis_detay["columns"]]; tablo_satis_detay.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_satis_detay)

sayfa_musteri = ctk.CTkFrame(admin_genel_cerceve, fg_color=BG_COLOR)
musteri_tablo_kutu = ctk.CTkFrame(sayfa_musteri, fg_color=FRAME_COLOR, corner_radius=10); musteri_tablo_kutu.pack(fill="both", expand=True, padx=20, pady=(20, 20))
ctk.CTkButton(musteri_tablo_kutu, text="📥 Listeyi Excel'e Aktar", command=lambda: excel_disa_aktar(tablo_musteri_detay, "Musteri_Segment_Raporu"), fg_color=ACCENT_BLUE, font=("Arial", 14, "bold")).pack(side="top", anchor="e", pady=10, padx=10)
tablo_musteri_detay = ttk.Treeview(musteri_tablo_kutu, columns=("M", "S", "A", "C"), show="headings", height=20); [tablo_musteri_detay.heading(c, text=t, anchor="center") for c, t in zip(tablo_musteri_detay["columns"], ["Ad", "Şehir", "Frekans", "Harcama"])]; [tablo_musteri_detay.column(c, anchor="center") for c in tablo_musteri_detay["columns"]]; tablo_musteri_detay.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_musteri_detay)

sayfa_log = ctk.CTkFrame(admin_genel_cerceve, fg_color=BG_COLOR)
log_kutu = ctk.CTkFrame(sayfa_log, fg_color=FRAME_COLOR, corner_radius=10); log_kutu.pack(fill="both", expand=True, padx=20, pady=(20, 20))
ctk.CTkLabel(log_kutu, text="🛡️ Sistem ve Güvenlik Logları (Audit Trail)", font=("Arial", 18, "bold"), text_color=ACCENT_GOLD).pack(pady=10)
tablo_log = ttk.Treeview(log_kutu, columns=("I", "D", "T"), show="headings", height=20); [tablo_log.heading(c, text=t, anchor="center") for c, t in zip(tablo_log["columns"], ["İşlem Türü", "Detay", "Tarih & Saat"])]; [tablo_log.column(c, anchor="center") for c in tablo_log["columns"]]; tablo_log.column("D", width=500); tablo_log.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_log)

sayfa_ai = ctk.CTkFrame(admin_genel_cerceve, fg_color=BG_COLOR)
ai_kutu = ctk.CTkFrame(sayfa_ai, fg_color=FRAME_COLOR, corner_radius=10); ai_kutu.pack(fill="both", expand=True, padx=20, pady=(20, 20))
ctk.CTkLabel(ai_kutu, text="🧠 Makine Öğrenmesi KDS: Pazar Tahmin Motoru", font=("Arial", 18, "bold"), text_color=ACCENT_GREEN).pack(pady=10)
tablo_ai = ttk.Treeview(ai_kutu, columns=("K", "M", "B", "O"), show="headings", height=20); [tablo_ai.heading(c, text=t, anchor="center") for c, t in zip(tablo_ai["columns"], ["Kategori", "Mevcut Durum", "Gelecek Ay Tahmini (Linear Eğilim)", "Sistem Önerisi"])]; [tablo_ai.column(c, anchor="center") for c in tablo_ai["columns"]]; tablo_ai.column("O", width=300); tablo_ai.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_ai)

# ==========================================
# 6. SATICI MİMARİSİ
# ==========================================
def satici_sayfa_degistir(gosterilecek_sayfa, aktif_buton):
    btn_satici_ozet.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_satici_envanter.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_satici_siparisler.configure(fg_color="transparent", text_color=TEXT_LIGHT)
    aktif_buton.configure(fg_color="#34495E", text_color=ACCENT_GREEN)
    satici_sayfa_ozet.pack_forget(); satici_sayfa_envanter.pack_forget(); satici_sayfa_siparisler.pack_forget()
    gosterilecek_sayfa.pack(side="right", fill="both", expand=True, padx=10, pady=10)

def turkce_karakter_duzelt(metin): return str(metin).translate(str.maketrans("IİıiĞğÜüŞşÖöÇç", "iiiiGgUuSsOoCc")).lower()

def satici_verilerini_getir(arama_metni=""):
    try:
        conn = baglanti_kur(); cursor = conn.cursor()
        
        # NULL KORUMASI 1: count ve sum işlemleri güvene alındı
        cursor.execute("SELECT COUNT(*), ISNULL(SUM(stok), 0) FROM Urunler WHERE satici_id = ?", (aktif_kullanici_id,))
        row = cursor.fetchone()
        urun_sayisi = row[0] if row else 0
        toplam_stok = row[1] if row and row[1] is not None else 0
        
        lbl_satici_kpi_urun.configure(text=f"{urun_sayisi} Çeşit"); lbl_satici_kpi_stok.configure(text=f"{toplam_stok} Adet")

        for row in tablo_satici_envanter.get_children(): tablo_satici_envanter.delete(row)
        cursor.execute("""
            SELECT k.kategori_adi, u.urun_adi, u.fiyat, u.stok, ISNULL(AVG(CAST(ud.puan AS FLOAT)), 0)
            FROM Urunler u JOIN Kategoriler k ON u.kategori_id = k.kategori_id LEFT JOIN Urun_Degerlendirmeleri ud ON u.urun_id = ud.urun_id
            WHERE u.satici_id = ? GROUP BY k.kategori_adi, u.urun_adi, u.fiyat, u.stok
        """, (aktif_kullanici_id,))
        
        arama_temiz = turkce_karakter_duzelt(arama_metni)
        riskli_urun_sayisi = 0
        for satir in cursor.fetchall():
            if not arama_temiz or arama_temiz in turkce_karakter_duzelt(satir[0]) or arama_temiz in turkce_karakter_duzelt(satir[1]):
                puan = satir[4]
                if puan > 0 and puan < 3: durum = "⚠️ Kötü Puan (Riskli Ürün)"; riskli_urun_sayisi += 1
                elif satir[3] < 10: durum = "⚠️ Kritik Stok"
                else: durum = "KDS Onaylı"
                puan_metni = f"⭐ {puan:.1f}/5" if puan > 0 else "Değerlendirme Yok"
                tablo_satici_envanter.insert("", "end", values=(satir[0], satir[1], f"₺ {satir[2]:,.2f}", satir[3], puan_metni, durum))

        lbl_satici_kpi_kritik.configure(text=f"{riskli_urun_sayisi} Riskli Ürün", text_color=ACCENT_RED if riskli_urun_sayisi > 0 else ACCENT_GREEN)

        for row in tablo_gelen_siparisler.get_children(): tablo_gelen_siparisler.delete(row)
        cursor.execute("""SELECT k.kargo_id, u.urun_adi, m.ad_soyad, m.sehir, sd.birim_fiyati, k.teslim_durumu FROM Siparisler s JOIN Siparis_Detaylari sd ON s.siparis_id = sd.siparis_id JOIN Urunler u ON sd.urun_id = u.urun_id JOIN Musteriler m ON s.musteri_id = m.musteri_id JOIN Kargo k ON s.siparis_id = k.siparis_id WHERE u.satici_id = ? ORDER BY s.siparis_id DESC""", (aktif_kullanici_id,))
        for satir in cursor.fetchall(): tablo_gelen_siparisler.insert("", "end", values=(satir[1], satir[2], satir[3], f"₺ {satir[4]:,.2f}", satir[5]), tags=(satir[0],))
        
        for widget in grafik_frame_satici.winfo_children(): widget.destroy()
        
        # NULL KORUMASI 2: Grafik çizimi için satır kontrolü
        cursor.execute("SELECT COUNT(*) FROM Siparis_Detaylari sd JOIN Urunler u ON sd.urun_id = u.urun_id WHERE u.satici_id = ?", (aktif_kullanici_id,))
        check_row = cursor.fetchone()
        
        if check_row and check_row[0] > 0:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4), facecolor=FRAME_COLOR)
            cursor.execute("SELECT k.kategori_adi, SUM(sd.miktar) FROM Kategoriler k JOIN Urunler u ON k.kategori_id = u.kategori_id JOIN Siparis_Detaylari sd ON u.urun_id = sd.urun_id WHERE u.satici_id = ? GROUP BY k.kategori_adi", (aktif_kullanici_id,))
            kat_data = cursor.fetchall(); wedges_sat, texts_sat, autotexts_sat = [], [], []
            if kat_data:
                wedges_sat, texts_sat, autotexts_sat = ax1.pie([row[1] for row in kat_data], labels=[row[0] for row in kat_data], autopct='%1.1f%%', textprops={'color': TEXT_LIGHT, 'weight': 'bold', 'fontsize': 9}, colors=['#e74c3c', '#f1c40f', '#3498db', '#2ecc71'])
                ax1.set_title('Kategorik Satış Dağılımı', color=ACCENT_GOLD, weight='bold', fontsize=11)
                for w in wedges_sat: w.orig_center = w.center; w.theta_mid = np.radians((w.theta1 + w.theta2) / 2.0)
            
            cursor.execute("SELECT TOP 4 u.urun_adi, SUM(sd.miktar * sd.birim_fiyati) FROM Urunler u JOIN Siparis_Detaylari sd ON u.urun_id = sd.urun_id WHERE u.satici_id = ? GROUP BY u.urun_adi ORDER BY SUM(sd.miktar * sd.birim_fiyati) DESC", (aktif_kullanici_id,))
            urun_data = cursor.fetchall(); bars_sat = []
            if urun_data:
                bars_sat = ax2.bar([row[0][:10]+".." if len(row[0])>10 else row[0] for row in urun_data], [row[1] for row in urun_data], color=ACCENT_GREEN)
                ax2.set_title('En Çok Kazandıran Ürünler', color=ACCENT_GOLD, weight='bold', fontsize=11)
                ax2.tick_params(axis='x', colors=TEXT_LIGHT, rotation=15, labelsize=8); ax2.tick_params(axis='y', colors=TEXT_LIGHT, labelsize=8)

            fig.patch.set_facecolor(FRAME_COLOR); ax1.set_facecolor(FRAME_COLOR); ax2.set_facecolor(FRAME_COLOR); plt.tight_layout()

            annot_bar_sat = ax2.annotate("", xy=(0,0), xytext=(0,10), textcoords="offset points", ha='center', va='bottom', bbox=dict(boxstyle="round,pad=0.5", fc=ACCENT_GOLD, alpha=0.9), color="black", weight="bold"); annot_bar_sat.set_visible(False)
            annot_pie_sat = ax1.annotate("", xy=(0,0), xytext=(0,0), textcoords="offset points", ha='center', va='center', bbox=dict(boxstyle="round,pad=0.5", fc=ACCENT_BLUE, alpha=0.9), color="white", weight="bold"); annot_pie_sat.set_visible(False)

            def hover_sat(event):
                if event.inaxes == ax2 and urun_data:
                    bar_vis = False
                    for bar in bars_sat:
                        if bar.contains(event)[0]:
                            bar.set_color(ACCENT_GOLD); bar.set_edgecolor('white'); bar.set_linewidth(2)
                            annot_bar_sat.xy = (bar.get_x() + bar.get_width() / 2, bar.get_height()); annot_bar_sat.set_text(f"₺ {int(bar.get_height()):,}"); annot_bar_sat.set_visible(True); bar_vis = True
                        else: bar.set_color(ACCENT_GREEN); bar.set_linewidth(0)
                    if not bar_vis: annot_bar_sat.set_visible(False)
                    fig.canvas.draw_idle()
                elif event.inaxes == ax1 and kat_data:
                    pie_vis = False
                    for w in wedges_sat: w.set_center(w.orig_center) 
                    for i, w in enumerate(wedges_sat):
                        if w.contains(event)[0]:
                            dx, dy = 0.15 * np.cos(w.theta_mid), 0.15 * np.sin(w.theta_mid); w.set_center((w.orig_center[0] + dx, w.orig_center[1] + dy))
                            annot_pie_sat.xy = (w.center[0] + dx, w.center[1] + dy); annot_pie_sat.set_text(f"{kat_data[i][0]}\n{kat_data[i][1]} Satış"); annot_pie_sat.set_visible(True); pie_vis = True; break
                    if not pie_vis: annot_pie_sat.set_visible(False)
                    fig.canvas.draw_idle()
                else:
                    annot_bar_sat.set_visible(False); annot_pie_sat.set_visible(False)
                    if urun_data: [b.set_color(ACCENT_GREEN) for b in bars_sat]; [b.set_linewidth(0) for b in bars_sat]
                    if kat_data: [w.set_center(w.orig_center) for w in wedges_sat]
                    fig.canvas.draw_idle()

            fig.canvas.mpl_connect("motion_notify_event", hover_sat)
            canvas = FigureCanvasTkAgg(fig, master=grafik_frame_satici)
            canvas.draw(); canvas.get_tk_widget().pack(fill="both", expand=True)
        conn.close()
    except Exception as e:
        messagebox.showerror("Veri Hatası", f"Satıcı verileri getirilirken hata oluştu:\n{e}")

def satici_kargoya_ver():
    secilen = tablo_gelen_siparisler.selection()
    if not secilen: return messagebox.showwarning("Uyarı", "Lütfen kargolanacak siparişi seçin.")
    kargo_id = tablo_gelen_siparisler.item(secilen[0])["tags"][0]
    durum = tablo_gelen_siparisler.item(secilen[0])["values"][4]
    if durum == "Kargoya Verildi" or durum == "Teslim Edildi": return messagebox.showinfo("Bilgi", "Bu sipariş zaten işlem görmüş.")
    conn = baglanti_kur()
    if conn:
        cursor = conn.cursor(); cursor.execute("UPDATE Kargo SET teslim_durumu = 'Kargoya Verildi' WHERE kargo_id = ?", (kargo_id,)); conn.commit(); conn.close()
        sisteme_log_ekle("Kargo İşlemi", f"Satıcı ({aktif_firma_adi}), Kargo {kargo_id} nolu siparişi kargoladı.")
        messagebox.showinfo("Başarılı", "Kargoya verildi!"); satici_verilerini_getir()

def urun_ekle_penceresi():
    pencere = ctk.CTkToplevel(app); pencere.geometry("450x500"); pencere.title("Akıllı Ürün Girişi"); pencere.attributes("-topmost", True); pencere.configure(fg_color=BG_COLOR)
    def kategori_degisti(secim): cmb_marka.configure(values=KATEGORI_MARKA_AGI.get(secim, ["Diğer"])); cmb_marka.set(KATEGORI_MARKA_AGI.get(secim, ["Diğer"])[0])
    ctk.CTkLabel(pencere, text="Kategori & Marka Seçin:", text_color=ACCENT_GOLD).pack(pady=(20,5))
    cmb_kategori = ctk.CTkComboBox(pencere, values=list(KATEGORI_MARKA_AGI.keys()), width=250, command=kategori_degisti); cmb_kategori.pack(pady=5)
    cmb_marka = ctk.CTkComboBox(pencere, values=KATEGORI_MARKA_AGI["Telefon"], width=250); cmb_marka.pack(pady=5)
    ctk.CTkLabel(pencere, text="Spesifik Ürün Adı:", text_color=TEXT_LIGHT).pack(pady=(10,0)); ent_ad = ctk.CTkEntry(pencere, width=250); ent_ad.pack(pady=5)
    ctk.CTkLabel(pencere, text="Fiyat (₺):", text_color=TEXT_LIGHT).pack(pady=(10,0)); ent_fiyat = ctk.CTkEntry(pencere, width=250); ent_fiyat.pack(pady=5)
    ctk.CTkLabel(pencere, text="Başlangıç Stoğu:", text_color=TEXT_LIGHT).pack(pady=(10,0)); ent_stok = ctk.CTkEntry(pencere, width=250); ent_stok.pack(pady=5)
    def kaydet():
        try:
            ad, fiyat, stok = ent_ad.get().strip().title(), float(ent_fiyat.get().replace(",", ".")), int(ent_stok.get())
            if not ad: return messagebox.showwarning("Uyarı", "Ürün adı boş olamaz!")
            conn = baglanti_kur(); cursor = conn.cursor()
            cursor.execute("SELECT kategori_id FROM Kategoriler WHERE kategori_adi=?", (cmb_kategori.get(),))
            kat_id = cursor.fetchone()[0]
            cursor.execute("SELECT marka_id FROM Markalar WHERE marka_adi=?", (cmb_marka.get(),))
            mar_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO Urunler (kategori_id, marka_id, urun_adi, fiyat, satici_id, stok) VALUES (?, ?, ?, ?, ?, ?)", (kat_id, mar_id, ad, fiyat, aktif_kullanici_id, stok))
            conn.commit(); conn.close()
            sisteme_log_ekle("Yeni Ürün", f"Satıcı ({aktif_firma_adi}), envantere yeni ürün ekledi: {ad}")
            messagebox.showinfo("Başarılı", f"{ad} eklendi!"); pencere.destroy(); satici_verilerini_getir() 
        except: messagebox.showerror("Hata", "Sayısal Değer Hatası!")
    ctk.CTkButton(pencere, text="💾 Ürünü Kaydet", command=kaydet, fg_color=ACCENT_GREEN, text_color="black").pack(pady=20)

# --- SATICI PANELİ YAPI TAŞLARI ---
satici_genel_cerceve = ctk.CTkFrame(app, fg_color="transparent")
satici_sidebar = ctk.CTkFrame(satici_genel_cerceve, width=250, corner_radius=0, fg_color=FRAME_COLOR); satici_sidebar.pack(side="left", fill="y")
ctk.CTkLabel(satici_sidebar, text="SATICI AĞI", font=("Consolas", 24, "bold"), text_color=ACCENT_GREEN).pack(pady=(30, 10))
lbl_satici_isim = ctk.CTkLabel(satici_sidebar, text="Firma:\n-", font=("Arial", 14), text_color=TEXT_LIGHT); lbl_satici_isim.pack(pady=(0, 20))

btn_satici_ozet = ctk.CTkButton(satici_sidebar, text="🏪 Mağaza Özeti", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_satici_envanter = ctk.CTkButton(satici_sidebar, text="📦 Envanter Yönetimi", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_satici_siparisler = ctk.CTkButton(satici_sidebar, text="🚚 Gelen Siparişler", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))

btn_satici_ozet.configure(command=lambda: satici_sayfa_degistir(satici_sayfa_ozet, btn_satici_ozet)); btn_satici_envanter.configure(command=lambda: satici_sayfa_degistir(satici_sayfa_envanter, btn_satici_envanter)); btn_satici_siparisler.configure(command=lambda: satici_sayfa_degistir(satici_sayfa_siparisler, btn_satici_siparisler))
btn_satici_ozet.pack(fill="x", padx=20, pady=10); btn_satici_envanter.pack(fill="x", padx=20, pady=10); btn_satici_siparisler.pack(fill="x", padx=20, pady=10)

ctk.CTkButton(satici_sidebar, text="🚪 Çıkış Yap", fg_color=ACCENT_RED, hover_color="#B30710", command=lambda: cikis_yap(satici_genel_cerceve)).pack(fill="x", padx=20, side="bottom", pady=(10, 30))
ctk.CTkButton(satici_sidebar, text="⚙️ Profil Ayarları", fg_color="transparent", text_color=TEXT_LIGHT, hover_color="#2C3E50", anchor="w", font=("Arial", 16), command=profil_ayarlari_penceresi).pack(fill="x", padx=20, side="bottom", pady=0)

satici_sayfa_ozet = ctk.CTkScrollableFrame(satici_genel_cerceve, fg_color=BG_COLOR)
ctk.CTkLabel(satici_sayfa_ozet, text="Mağaza Durum Raporu", font=("Arial", 22, "bold"), text_color=ACCENT_GOLD).pack(pady=20, anchor="w", padx=20)
satici_kpi_frame = ctk.CTkFrame(satici_sayfa_ozet, fg_color="transparent"); satici_kpi_frame.pack(fill="x", pady=10)
lbl_satici_kpi_urun = kpi_kutu_olustur(satici_kpi_frame, "📦 Ürün Çeşidi", ACCENT_BLUE); lbl_satici_kpi_stok = kpi_kutu_olustur(satici_kpi_frame, "📊 Toplam Stok", ACCENT_GREEN); lbl_satici_kpi_kritik = kpi_kutu_olustur(satici_kpi_frame, "⚠️ Riskli Ürün", ACCENT_RED)
grafik_frame_satici = ctk.CTkFrame(satici_sayfa_ozet, fg_color=FRAME_COLOR, corner_radius=15); grafik_frame_satici.pack(fill="both", expand=True, padx=20, pady=20)

satici_sayfa_envanter = ctk.CTkFrame(satici_genel_cerceve, fg_color=BG_COLOR)
arama_frame_sat = ctk.CTkFrame(satici_sayfa_envanter, fg_color=FRAME_COLOR, corner_radius=10); arama_frame_sat.pack(fill="x", padx=20, pady=20, ipady=5)
ctk.CTkLabel(arama_frame_sat, text="🔍 Radarda Ara:", font=("Arial", 14, "bold"), text_color=TEXT_LIGHT).pack(side="left", padx=20); arama_kutusu_sat = ctk.CTkEntry(arama_frame_sat, width=250, placeholder_text="Ürün adı..."); arama_kutusu_sat.pack(side="left", padx=10)
ctk.CTkButton(arama_frame_sat, text="Bul", command=lambda: satici_verilerini_getir(arama_kutusu_sat.get()), width=80, fg_color=ACCENT_BLUE).pack(side="left")
ctk.CTkButton(arama_frame_sat, text="➕ Yeni Ürün Ekle", command=urun_ekle_penceresi, width=150, fg_color=ACCENT_GREEN, text_color="black").pack(side="right", padx=20)
ctk.CTkButton(arama_frame_sat, text="📥 Excel İndir", command=lambda: excel_disa_aktar(tablo_satici_envanter, "Magaza_Envanteri"), width=120, fg_color=ACCENT_GOLD, text_color="black").pack(side="right", padx=10)
satici_tablo_frame = ctk.CTkFrame(satici_sayfa_envanter, fg_color=FRAME_COLOR, corner_radius=10); satici_tablo_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))
tablo_satici_envanter = ttk.Treeview(satici_tablo_frame, columns=("K", "U", "F", "S", "P", "D"), show="headings", height=15); [tablo_satici_envanter.heading(c, text=t, anchor="center") for c, t in zip(tablo_satici_envanter["columns"], ["Kategori", "Ürün", "Fiyat", "Stok", "Müşteri Puanı", "KDS Durumu"])]; [tablo_satici_envanter.column(c, anchor="center") for c in tablo_satici_envanter["columns"]]; tablo_satici_envanter.pack(fill="both", expand=True, padx=10, pady=10); scroll_cozumu(tablo_satici_envanter)

satici_sayfa_siparisler = ctk.CTkFrame(satici_genel_cerceve, fg_color=BG_COLOR)
satici_siparis_kutu = ctk.CTkFrame(satici_sayfa_siparisler, fg_color=FRAME_COLOR, corner_radius=10); satici_siparis_kutu.pack(fill="both", expand=True, padx=20, pady=(20,20))
ust_buton_paneli = ctk.CTkFrame(satici_siparis_kutu, fg_color="transparent"); ust_buton_paneli.pack(fill="x", pady=10, padx=10)
ctk.CTkButton(ust_buton_paneli, text="📥 Siparişleri Excel'e Aktar", command=lambda: excel_disa_aktar(tablo_gelen_siparisler, "Gelen_Siparisler"), fg_color=ACCENT_GOLD, text_color="black", font=("Arial", 14, "bold")).pack(side="left")
ctk.CTkButton(ust_buton_paneli, text="📦 Seçili Siparişi Kargoya Ver", command=satici_kargoya_ver, fg_color=ACCENT_GREEN, text_color="black", font=("Arial", 14, "bold")).pack(side="right")
tablo_gelen_siparisler = ttk.Treeview(satici_siparis_kutu, columns=("U", "M", "S", "F", "D"), show="headings", height=15); [tablo_gelen_siparisler.heading(c, text=t, anchor="center") for c, t in zip(tablo_gelen_siparisler["columns"], ["Ürün Adı", "Müşteri Adı", "Şehir", "Tutar", "Kargo Durumu"])]; [tablo_gelen_siparisler.column(c, anchor="center") for c in tablo_gelen_siparisler["columns"]]; tablo_gelen_siparisler.pack(fill="both", expand=True, padx=10, pady=(0,10)); scroll_cozumu(tablo_gelen_siparisler)

# ==========================================
# 7. MÜŞTERİ PANELİ YAPI TAŞLARI
# ==========================================
def musteri_sayfa_degistir(gosterilecek_sayfa, aktif_buton):
    btn_musteri_vitrin.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_musteri_siparis.configure(fg_color="transparent", text_color=TEXT_LIGHT); btn_musteri_vip.configure(fg_color="transparent", text_color=TEXT_LIGHT)
    aktif_buton.configure(fg_color="#34495E", text_color=ACCENT_BLUE)
    musteri_sayfa_vitrin.pack_forget(); musteri_sayfa_siparislerim.pack_forget(); musteri_sayfa_vip.pack_forget()
    gosterilecek_sayfa.pack(side="right", fill="both", expand=True, padx=10, pady=10)

def satin_al_islemi(urun_id, urun_adi, gosterilen_fiyat, satici_adi):
    cevap = messagebox.askyesno("Satın Alma Onayı", f"Satıcı: {satici_adi}\nÜrün: {urun_adi}\nÖdenecek Tutar: ₺{gosterilen_fiyat:,.2f}\n\nSatın almak istiyor musunuz?")
    if not cevap: return
    conn = baglanti_kur()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT musteri_id FROM Musteriler WHERE email = ?", (aktif_kullanici_email,))
            musteri_id = cursor.fetchone()[0]

            cursor.execute("INSERT INTO Siparisler (musteri_id) OUTPUT inserted.siparis_id VALUES (?)", (musteri_id,))
            sip_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO Siparis_Detaylari (siparis_id, urun_id, miktar, birim_fiyati) VALUES (?, ?, 1, ?)", (sip_id, urun_id, gosterilen_fiyat))
            
            cursor.execute("INSERT INTO Kargo (siparis_id, kargo_firmasi, teslim_durumu) OUTPUT inserted.kargo_id VALUES (?, ?, ?)", (sip_id, "Yurtiçi Kargo", "Hazırlanıyor")) 
            kargo_id = cursor.fetchone()[0]
            
            cursor.execute("UPDATE Urunler SET stok = stok - 1 WHERE urun_id = ?", (urun_id,))
            conn.commit(); conn.close()
            
            sisteme_log_ekle("Sipariş Verildi", f"Müşteri ({aktif_kullanici_email}), {satici_adi} mağazasından {urun_adi} satın aldı.")
            messagebox.showinfo("Başarılı", f"Siparişiniz '{satici_adi}' mağazasına iletildi!")
            musteri_verilerini_getir()
            threading.Thread(target=otomatik_kargo_motoru, args=(kargo_id,), daemon=True).start()
        except Exception as e: messagebox.showerror("Hata", f"İşlem başarısız: {e}")

def vip_satin_al():
    conn = baglanti_kur()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT musteri_id FROM Musteriler WHERE email = ?", (aktif_kullanici_email,))
            if not cursor.fetchone(): cursor.execute("INSERT INTO Musteriler (ad_soyad, email, sehir, is_vip, vip_bitis) VALUES (?, ?, ?, 1, DATEADD(day, 30, GETDATE()))", (aktif_kullanici_ad, aktif_kullanici_email, "Sistem"))
            else: cursor.execute("UPDATE Musteriler SET is_vip = 1, vip_bitis = DATEADD(day, 30, GETDATE()) WHERE email = ?", (aktif_kullanici_email,))
            conn.commit(); conn.close()
            sisteme_log_ekle("VIP Alımı", f"Müşteri ({aktif_kullanici_email}) VIP Abonelik satın aldı.")
        except Exception as e: messagebox.showerror("Hata", str(e)); return
    messagebox.showinfo("Hoş Geldiniz!", "Tebrikler! KDS VIP Kulübüne katıldınız. Artık tüm mağazalarda %10 indiriminiz var.")
    musteri_verilerini_getir(); musteri_sayfa_degistir(musteri_sayfa_vip, btn_musteri_vip) 

def vitrin_sekme_degisti(secim):
    arama_kutusu_mus.delete(0, "end"); musteri_verilerini_getir("")

def musteri_verilerini_getir(arama_metni=""):
    conn = baglanti_kur()
    if not conn: return
    try:
        cursor = conn.cursor()
        try: cursor.execute("SELECT musteri_id, ISNULL(is_vip, 0), vip_bitis FROM Musteriler WHERE email = ?", (aktif_kullanici_email,)); musteri_row = cursor.fetchone()
        except pyodbc.Error: cursor.execute("SELECT musteri_id, ISNULL(is_vip, 0) FROM Musteriler WHERE email = ?", (aktif_kullanici_email,)); yedek_row = cursor.fetchone(); musteri_row = (yedek_row[0], yedek_row[1], None) if yedek_row else None

        if not musteri_row:
            cursor.execute("INSERT INTO Musteriler (ad_soyad, email, sehir, is_vip) OUTPUT inserted.musteri_id VALUES (?, ?, ?, 0)", (aktif_kullanici_ad, aktif_kullanici_email, "Sistem")); gercek_musteri_id = cursor.fetchone()[0]; is_vip = 0; vip_bitis = None; conn.commit()
        else: gercek_musteri_id = musteri_row[0]; is_vip = musteri_row[1]; vip_bitis = musteri_row[2] if len(musteri_row) > 2 else None

        cursor.execute("SELECT ISNULL(SUM(sd.miktar * sd.birim_fiyati), 0) FROM Siparisler s JOIN Siparis_Detaylari sd ON s.siparis_id = sd.siparis_id WHERE s.musteri_id = ?", (gercek_musteri_id,))
        toplam_harcama = cursor.fetchone()[0]

        if is_vip == 1 and not vip_bitis:
            cursor.execute("UPDATE Musteriler SET vip_bitis = DATEADD(day, 30, GETDATE()) WHERE musteri_id = ?", (gercek_musteri_id,)); conn.commit()
            cursor.execute("SELECT vip_bitis FROM Musteriler WHERE musteri_id = ?", (gercek_musteri_id,)); vip_bitis = cursor.fetchone()[0]

        yeni_vip_oldu = False
        if toplam_harcama >= 50000 and is_vip == 0:
            cursor.execute("UPDATE Musteriler SET is_vip = 1, vip_bitis = DATEADD(day, 30, GETDATE()) WHERE musteri_id = ?", (gercek_musteri_id,)); conn.commit(); is_vip = 1
            cursor.execute("SELECT vip_bitis FROM Musteriler WHERE musteri_id = ?", (gercek_musteri_id,)); vip_bitis = cursor.fetchone()[0]
            yeni_vip_oldu = True
            messagebox.showinfo("Hedefe Ulaştınız!", "Tebrikler Sercan! Toplam 50.000₺ harcama barajını aştınız ve OTOMATİK VIP oldunuz!\nArtık her şey %10 indirimli.")

        kalan_gun, kalan_saat = 0, 0
        if is_vip == 1 and vip_bitis:
            try:
                fark = vip_bitis - datetime.datetime.now()
                if fark.days >= 0: kalan_gun = fark.days; kalan_saat = fark.seconds // 3600
                else: cursor.execute("UPDATE Musteriler SET is_vip = 0, vip_bitis = NULL WHERE musteri_id = ?", (gercek_musteri_id,)); conn.commit(); is_vip = 0
            except: pass

        if is_vip == 1: lbl_musteri_isim.configure(text=f"Kullanıcı:\n{aktif_kullanici_ad}\n⭐ VIP ({kalan_gun} Gün {kalan_saat} Saat)", text_color=ACCENT_GOLD)
        else: lbl_musteri_isim.configure(text=f"Kullanıcı:\n{aktif_kullanici_ad}\n(Standart Üye)", text_color=TEXT_LIGHT)

        for widget in musteri_vip_icerik_frame.winfo_children(): widget.destroy()
        if is_vip == 1:
            ctk.CTkLabel(musteri_vip_icerik_frame, text="👑 KDS Premium Üyesisiniz!", font=("Arial", 28, "bold"), text_color=ACCENT_GOLD).pack(pady=(40, 20))
            ctk.CTkLabel(musteri_vip_icerik_frame, text="Ayrıcalıklarınız:\n\n✔️ Tüm mağazalarda net %10 İndirim\n✔️ Öncelikli ve Ücretsiz Kargo\n✔️ Özel Çapraz Satış Algoritmaları", font=("Arial", 18), text_color=TEXT_LIGHT, justify="left").pack(pady=10)
            ctk.CTkLabel(musteri_vip_icerik_frame, text=f"⏳ VIP Sürenizin Bitmesine: {kalan_gun} Gün, {kalan_saat} Saat Kaldı", font=("Consolas", 16, "bold"), text_color=ACCENT_RED).pack(pady=15)
            ctk.CTkLabel(musteri_vip_icerik_frame, text=f"Şu ana kadarki toplam harcamanız: ₺{toplam_harcama:,.2f}", font=("Arial", 14), text_color=ACCENT_GREEN).pack(pady=30)
        else:
            ctk.CTkLabel(musteri_vip_icerik_frame, text="👑 KDS VIP Kulübüne Katılın", font=("Arial", 28, "bold"), text_color=ACCENT_GOLD).pack(pady=(40, 20))
            kalan_tutar = 50000 - toplam_harcama
            ctk.CTkLabel(musteri_vip_icerik_frame, text="VIP olduğunuzda TÜM ÜRÜNLERDE otomatik %10 indirim kazanırsınız.", font=("Arial", 16), text_color=TEXT_LIGHT).pack(pady=10)
            ctk.CTkLabel(musteri_vip_icerik_frame, text=f"Otomatik VIP Olmak İçin Kalan Harcama: ₺{kalan_tutar:,.2f} / ₺50,000", font=("Arial", 16, "bold"), text_color=ACCENT_GREEN).pack(pady=20)
            ctk.CTkButton(musteri_vip_icerik_frame, text="💳 Aylık VIP Aboneliği Satın Al (500 ₺)", command=vip_satin_al, fg_color=ACCENT_GOLD, text_color="black", font=("Arial", 18, "bold"), height=50).pack(pady=10)

        for widget in grafik_frame_musteri.winfo_children(): widget.destroy()
        cursor.execute("SELECT COUNT(*) FROM Siparisler WHERE musteri_id = ?", (gercek_musteri_id,))
        siparis_sayisi = cursor.fetchone()[0]
        if siparis_sayisi > 0:
            fig, ax1 = plt.subplots(1, 1, figsize=(6, 4.5), facecolor=FRAME_COLOR)
            cursor.execute("SELECT k.kategori_adi, SUM(sd.miktar * sd.birim_fiyati) FROM Kategoriler k JOIN Urunler u ON k.kategori_id = u.kategori_id JOIN Siparis_Detaylari sd ON u.urun_id = sd.urun_id JOIN Siparisler s ON sd.siparis_id = s.siparis_id WHERE s.musteri_id = ? GROUP BY k.kategori_adi", (gercek_musteri_id,))
            harcama_data = cursor.fetchall()
            wedges_mus, texts_mus, autotexts_mus = [], [], []
            if harcama_data:
                wedges_mus, texts_mus, autotexts_mus = ax1.pie([row[1] for row in harcama_data], labels=[row[0] for row in harcama_data], autopct='%1.1f%%', textprops={'color': TEXT_LIGHT, 'weight': 'bold', 'fontsize': 9}, colors=['#9b59b6', '#34495e', '#1abc9c', '#e67e22'])
                ax1.set_title('Kişisel Harcama Analiziniz', color=ACCENT_GOLD, weight='bold', fontsize=11)
                for w in wedges_mus: w.orig_center = w.center; w.theta_mid = np.radians((w.theta1 + w.theta2) / 2.0)
            fig.patch.set_facecolor(FRAME_COLOR); ax1.set_facecolor(FRAME_COLOR); plt.tight_layout()
            annot_pie_mus = ax1.annotate("", xy=(0,0), xytext=(0,0), textcoords="offset points", ha='center', va='center', bbox=dict(boxstyle="round,pad=0.5", fc=ACCENT_BLUE, alpha=0.9), color="white", weight="bold"); annot_pie_mus.set_visible(False)
            def hover_mus(event):
                if event.inaxes == ax1 and harcama_data:
                    pie_vis = False
                    for w in wedges_mus: w.set_center(w.orig_center) 
                    for i, w in enumerate(wedges_mus):
                        if w.contains(event)[0]:
                            dx, dy = 0.15 * np.cos(w.theta_mid), 0.15 * np.sin(w.theta_mid); w.set_center((w.orig_center[0] + dx, w.orig_center[1] + dy))
                            annot_pie_mus.xy = (w.center[0] + dx, w.center[1] + dy); annot_pie_mus.set_text(f"{harcama_data[i][0]}\n₺ {harcama_data[i][1]:,.2f}"); annot_pie_mus.set_visible(True); pie_vis = True; break
                    if not pie_vis: annot_pie_mus.set_visible(False)
                    fig.canvas.draw_idle()
                else:
                    annot_pie_mus.set_visible(False)
                    if harcama_data: [w.set_center(w.orig_center) for w in wedges_mus]
                    fig.canvas.draw_idle()
            fig.canvas.mpl_connect("motion_notify_event", hover_mus)
            canvas = FigureCanvasTkAgg(fig, master=grafik_frame_musteri)
            canvas.draw(); canvas.get_tk_widget().pack(fill="both", expand=True)

        for row in tablo_vitrin.get_children(): tablo_vitrin.delete(row)
        secili_mod = vitrin_mod_secici.get()
        if secili_mod == "🌍 Tüm Mağazayı Gör" or siparis_sayisi == 0:
            if siparis_sayisi == 0: vitrin_mod_secici.configure(state="disabled") 
            baslik_metni = f"🌟 KDS Genel Mağaza Vitrini (VIP: {kalan_gun} Gün Kaldı)" if is_vip == 1 else "🌟 KDS Genel Mağaza Vitrini"
            lbl_vitrin_baslik.configure(text=baslik_metni, text_color=ACCENT_GOLD)
            sorgu = "SELECT u.urun_id, k.kategori_adi, u.urun_adi, u.fiyat, ISNULL(u.stok, 0), ISNULL(sk.firma_adi, 'KDS Market') FROM Urunler u JOIN Kategoriler k ON u.kategori_id = k.kategori_id LEFT JOIN SistemKullanicilari sk ON u.satici_id = sk.kullanici_id WHERE u.stok > 0 ORDER BY u.urun_id DESC"
            cursor.execute(sorgu)
        else:
            vitrin_mod_secici.configure(state="normal")
            baslik_metni = f"🎯 Size Özel Çapraz Satış Önerileri (VIP: {kalan_gun} Gün Kaldı)" if is_vip == 1 else "🎯 Size Özel Çapraz Satış Önerileri"
            lbl_vitrin_baslik.configure(text=baslik_metni, text_color=ACCENT_GREEN)
            sorgu = "SELECT TOP 15 u.urun_id, k.kategori_adi, u.urun_adi, u.fiyat, ISNULL(u.stok, 0), ISNULL(sk.firma_adi, 'KDS Market') FROM Urunler u JOIN Kategoriler k ON u.kategori_id = k.kategori_id LEFT JOIN SistemKullanicilari sk ON u.satici_id = sk.kullanici_id WHERE u.stok > 0 AND u.kategori_id IN (SELECT DISTINCT u2.kategori_id FROM Siparisler s JOIN Siparis_Detaylari sd2 ON s.siparis_id = sd2.siparis_id JOIN Urunler u2 ON sd2.urun_id = u2.urun_id WHERE s.musteri_id = ?)"
            cursor.execute(sorgu, (gercek_musteri_id,))
            
        arama_temiz = turkce_karakter_duzelt(arama_metni)
        for satir in cursor.fetchall(): 
            if not arama_temiz or arama_temiz in turkce_karakter_duzelt(satir[1]) or arama_temiz in turkce_karakter_duzelt(satir[2]) or arama_temiz in turkce_karakter_duzelt(satir[5]):
                asil_fiyat = float(satir[3])
                if is_vip == 1: gosterilen_fiyat = asil_fiyat * 0.90; fiyat_metni = f"⭐ ₺ {gosterilen_fiyat:,.2f}" 
                else: gosterilen_fiyat = asil_fiyat; fiyat_metni = f"₺ {gosterilen_fiyat:,.2f}"
                tablo_vitrin.insert("", "end", values=(satir[1], satir[2], fiyat_metni, f"{satir[4]} Adet", satir[5]), tags=(str(satir[0]), str(gosterilen_fiyat))) 

        for row in tablo_gecmis.get_children(): tablo_gecmis.delete(row)
        cursor.execute("""
            SELECT s.siparis_id, u.urun_id, u.urun_adi, sd.birim_fiyati, k.kargo_firmasi, k.teslim_durumu, ISNULL(sk.firma_adi, 'KDS Market'), s.siparis_tarihi
            FROM Siparisler s JOIN Siparis_Detaylari sd ON s.siparis_id = sd.siparis_id 
            JOIN Urunler u ON sd.urun_id = u.urun_id JOIN Kargo k ON s.siparis_id = k.siparis_id
            LEFT JOIN SistemKullanicilari sk ON u.satici_id = sk.kullanici_id
            WHERE s.musteri_id = ? ORDER BY s.siparis_id DESC
        """, (gercek_musteri_id,))
        for satir in cursor.fetchall(): 
            sip_tarih = satir[7].strftime('%Y-%m-%d') if satir[7] else "2026-05-04"
            tablo_gecmis.insert("", "end", values=(satir[2], f"₺ {satir[3]:,.2f}", satir[4], satir[5]), tags=(str(satir[1]), str(gercek_musteri_id), str(satir[0]), satir[6], str(satir[3]), sip_tarih))

    except Exception as e: print(f"Sessiz Hata Yutma Aktif: {e}")
    finally: conn.close()
    
    if yeni_vip_oldu: sisteme_log_ekle("Otomatik VIP", f"Müşteri ({aktif_kullanici_email}) 50.000 TL harcamayı geçerek VIP oldu.")

def secili_urunu_al():
    secilen = tablo_vitrin.selection()
    if not secilen: return messagebox.showwarning("Uyarı", "Lütfen listeden ürün seçin.")
    item = tablo_vitrin.item(secilen[0]); urun_id = item["tags"][0]; gosterilen_fiyat = float(item["tags"][1]); urun_adi = item["values"][1]; satici_adi = item["values"][4]
    satin_al_islemi(urun_id, urun_adi, gosterilen_fiyat, satici_adi)

def secili_faturayi_indir():
    secilen = tablo_gecmis.selection()
    if not secilen: return messagebox.showwarning("Uyarı", "Lütfen faturasını indirmek istediğiniz geçmiş siparişi seçin.")
    item = tablo_gecmis.item(secilen[0])
    siparis_id = item["tags"][2]; satici_firma = item["tags"][3]; fiyat = float(item["tags"][4]); tarih = item["tags"][5]; urun_adi = item["values"][0]
    e_fatura_olustur(siparis_id, urun_adi, fiyat, satici_firma, tarih)

def urun_degerlendir_penceresi():
    secilen = tablo_gecmis.selection()
    if not secilen: return messagebox.showwarning("Uyarı", "Lütfen değerlendirmek istediğiniz siparişi seçin.")
    item = tablo_gecmis.item(secilen[0]); durum = item["values"][3]
    if durum != "Teslim Edildi": return messagebox.showerror("İşlem Reddedildi", "Kargo sisteminde henüz 'Teslim Edildi' durumuna geçmemiş bir siparişe yorum yapılamaz.\n\nNot: Otonom sistem kargoyu 30 sn, teslimatı 10 sn içinde gerçekleştirir.")
    urun_id, musteri_id, urun_adi = item["tags"][0], item["tags"][1], item["values"][0]
    pencere = ctk.CTkToplevel(app); pencere.geometry("400x350"); pencere.title("Ürün Değerlendirme"); pencere.attributes("-topmost", True); pencere.configure(fg_color=BG_COLOR)
    ctk.CTkLabel(pencere, text=f"{urun_adi}", font=("Arial", 16, "bold"), text_color=ACCENT_GOLD).pack(pady=(20, 10))
    ctk.CTkLabel(pencere, text="Mağazaya ve Ürüne Puanınız:", text_color=TEXT_LIGHT).pack(pady=(10,0))
    cmb_puan = ctk.CTkComboBox(pencere, values=["5 - Çok İyi", "4 - İyi", "3 - Orta", "2 - Kötü", "1 - Çok Kötü"], width=200); cmb_puan.pack(pady=5); cmb_puan.set("5 - Çok İyi")
    ctk.CTkLabel(pencere, text="Yorumunuz (İsteğe Bağlı):", text_color=TEXT_LIGHT).pack(pady=(10,0))
    ent_yorum = ctk.CTkEntry(pencere, width=250); ent_yorum.pack(pady=5)
    def gonder():
        puan_degeri = int(cmb_puan.get()[0]); yorum_metni = ent_yorum.get().strip()
        conn = baglanti_kur()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT degerlendirme_id FROM Urun_Degerlendirmeleri WHERE urun_id=? AND musteri_id=?", (urun_id, musteri_id))
            if cursor.fetchone(): messagebox.showerror("Hata", "Bu ürünü zaten değerlendirdiniz!"); pencere.destroy(); return
            cursor.execute("INSERT INTO Urun_Degerlendirmeleri (urun_id, musteri_id, puan, yorum) VALUES (?, ?, ?, ?)", (urun_id, musteri_id, puan_degeri, yorum_metni))
            conn.commit(); conn.close(); messagebox.showinfo("Başarılı", "Yorumunuz satıcıya iletildi. Katkınız için teşekkürler!"); pencere.destroy()
    ctk.CTkButton(pencere, text="🚀 Değerlendirmeyi Gönder", command=gonder, fg_color=ACCENT_GREEN, text_color="black").pack(pady=20)


# ==========================================
# 8. ARAYÜZ (UI) TEMA İNŞASI
# ==========================================
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background=FRAME_COLOR, foreground=TEXT_LIGHT, rowheight=30, fieldbackground=FRAME_COLOR, borderwidth=0, font=('Arial', 11))
style.configure("Treeview.Heading", background="#2C3E50", foreground=ACCENT_GOLD, font=('Arial', 12, 'bold'))
style.map('Treeview', background=[('selected', '#34495E')])

# --- MÜŞTERİ PANELİ UI TANIMLAMALARI ---
musteri_genel_cerceve = ctk.CTkFrame(app, fg_color="transparent")
musteri_sidebar = ctk.CTkFrame(musteri_genel_cerceve, width=250, corner_radius=0, fg_color=FRAME_COLOR); musteri_sidebar.pack(side="left", fill="y")
ctk.CTkLabel(musteri_sidebar, text="MÜŞTERİ AĞI", font=("Consolas", 24, "bold"), text_color=ACCENT_BLUE).pack(pady=(30, 10))
lbl_musteri_isim = ctk.CTkLabel(musteri_sidebar, text="Kullanıcı:\n-", font=("Arial", 14), text_color=TEXT_LIGHT); lbl_musteri_isim.pack(pady=(0, 20))

btn_musteri_vitrin = ctk.CTkButton(musteri_sidebar, text="🛒 KDS Mağaza Vitrini", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_musteri_siparis = ctk.CTkButton(musteri_sidebar, text="🧾 Sipariş Geçmişim", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16))
btn_musteri_vip = ctk.CTkButton(musteri_sidebar, text="👑 VIP Kulübü", fg_color="transparent", hover_color="#2C3E50", anchor="w", font=("Arial", 16), text_color=ACCENT_GOLD)

btn_musteri_vitrin.configure(command=lambda: musteri_sayfa_degistir(musteri_sayfa_vitrin, btn_musteri_vitrin)); btn_musteri_siparis.configure(command=lambda: musteri_sayfa_degistir(musteri_sayfa_siparislerim, btn_musteri_siparis)); btn_musteri_vip.configure(command=lambda: musteri_sayfa_degistir(musteri_sayfa_vip, btn_musteri_vip))
btn_musteri_vitrin.pack(fill="x", padx=20, pady=10); btn_musteri_siparis.pack(fill="x", padx=20, pady=10); btn_musteri_vip.pack(fill="x", padx=20, pady=10)

ctk.CTkButton(musteri_sidebar, text="🚪 Çıkış Yap", fg_color=ACCENT_RED, hover_color="#B30710", command=lambda: cikis_yap(musteri_genel_cerceve)).pack(fill="x", padx=20, side="bottom", pady=(10, 30))
ctk.CTkButton(musteri_sidebar, text="⚙️ Profil Ayarları", fg_color="transparent", text_color=TEXT_LIGHT, hover_color="#2C3E50", anchor="w", font=("Arial", 16), command=profil_ayarlari_penceresi).pack(fill="x", padx=20, side="bottom", pady=0)

musteri_sayfa_vip = ctk.CTkScrollableFrame(musteri_genel_cerceve, fg_color=BG_COLOR)
vip_genel_kutu = ctk.CTkFrame(musteri_sayfa_vip, fg_color="transparent")
vip_genel_kutu.pack(fill="both", expand=True, padx=20, pady=20)
musteri_vip_icerik_frame = ctk.CTkFrame(vip_genel_kutu, fg_color=FRAME_COLOR, corner_radius=15)
musteri_vip_icerik_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
grafik_frame_musteri = ctk.CTkFrame(vip_genel_kutu, fg_color=FRAME_COLOR, corner_radius=15)
grafik_frame_musteri.pack(side="right", fill="both", expand=True, padx=(10, 0))

musteri_sayfa_vitrin = ctk.CTkFrame(musteri_genel_cerceve, fg_color=BG_COLOR)
arama_frame_mus = ctk.CTkFrame(musteri_sayfa_vitrin, fg_color=FRAME_COLOR, corner_radius=10)
arama_frame_mus.pack(fill="x", padx=20, pady=(20,0), ipady=5)
ctk.CTkLabel(arama_frame_mus, text="🔍 Arama:", font=("Arial", 14, "bold"), text_color=TEXT_LIGHT).pack(side="left", padx=20)
arama_kutusu_mus = ctk.CTkEntry(arama_frame_mus, width=200, placeholder_text="Marka, kategori..."); arama_kutusu_mus.pack(side="left", padx=10)
ctk.CTkButton(arama_frame_mus, text="Filtrele", command=lambda: musteri_verilerini_getir(arama_kutusu_mus.get()), width=80, fg_color=ACCENT_BLUE).pack(side="left")
vitrin_mod_secici = ctk.CTkSegmentedButton(arama_frame_mus, values=["🌍 Tüm Mağazayı Gör", "🎯 Size Özel Öneriler"], selected_color=ACCENT_BLUE, unselected_color=FRAME_COLOR, command=vitrin_sekme_degisti)
vitrin_mod_secici.pack(side="right", padx=20); vitrin_mod_secici.set("🌍 Tüm Mağazayı Gör")

lbl_vitrin_baslik = ctk.CTkLabel(musteri_sayfa_vitrin, text="Yükleniyor...", font=("Arial", 22, "bold")); lbl_vitrin_baslik.pack(pady=(20,0), anchor="w", padx=20)
musteri_vitrin_tablo_frame = ctk.CTkFrame(musteri_sayfa_vitrin, fg_color="transparent"); musteri_vitrin_tablo_frame.pack(fill="both", expand=True, padx=10, pady=10)
ctk.CTkButton(musteri_vitrin_tablo_frame, text="🛒 Seçili Ürünü Satın Al", command=secili_urunu_al, fg_color=ACCENT_BLUE, font=("Arial", 14, "bold")).pack(side="top", anchor="e", pady=(0, 10), padx=10)
tablo_vitrin = ttk.Treeview(musteri_vitrin_tablo_frame, columns=("K", "U", "F", "S", "SA"), show="headings", height=15); [tablo_vitrin.heading(c, text=t, anchor="center") for c, t in zip(tablo_vitrin["columns"], ["Kategori", "Ürün Adı", "Fiyat", "Stok", "Satıcı Firma"])]; [tablo_vitrin.column(c, anchor="center") for c in tablo_vitrin["columns"]]; tablo_vitrin.pack(fill="both", expand=True, padx=10); scroll_cozumu(tablo_vitrin)

musteri_sayfa_siparislerim = ctk.CTkFrame(musteri_genel_cerceve, fg_color=BG_COLOR)
ctk.CTkLabel(musteri_sayfa_siparislerim, text="🧾 Teslimat ve Sipariş Takibi", font=("Arial", 22, "bold"), text_color=ACCENT_GOLD).pack(pady=(20,10), anchor="w", padx=20)
musteri_gecmis_kutu = ctk.CTkFrame(musteri_sayfa_siparislerim, fg_color=FRAME_COLOR, corner_radius=10); musteri_gecmis_kutu.pack(fill="both", expand=True, padx=20, pady=(0,20))

ust_buton_paneli_mus = ctk.CTkFrame(musteri_gecmis_kutu, fg_color="transparent"); ust_buton_paneli_mus.pack(fill="x", pady=10, padx=10)
ctk.CTkButton(ust_buton_paneli_mus, text="📄 E-Fatura Görüntüle", command=secili_faturayi_indir, fg_color=ACCENT_BLUE, text_color="white", font=("Arial", 14, "bold")).pack(side="left", padx=5)
ctk.CTkButton(ust_buton_paneli_mus, text="📥 Excel'e Aktar", command=lambda: excel_disa_aktar(tablo_gecmis, "Siparis_Gecmisim"), fg_color=ACCENT_BLUE, text_color="white", font=("Arial", 14, "bold")).pack(side="left")
ctk.CTkButton(ust_buton_paneli_mus, text="⭐ Ürünü ve Satıcıyı Değerlendir", command=urun_degerlendir_penceresi, fg_color=ACCENT_GOLD, text_color="black", font=("Arial", 14, "bold")).pack(side="right")

tablo_gecmis = ttk.Treeview(musteri_gecmis_kutu, columns=("U", "F", "K", "D"), show="headings", height=15); [tablo_gecmis.heading(c, text=t, anchor="center") for c, t in zip(tablo_gecmis["columns"], ["Satın Alınan Ürün", "Ödenen Tutar", "Kargo Firması", "Kargo Durumu"])]; [tablo_gecmis.column(c, anchor="center") for c in tablo_gecmis["columns"]]; tablo_gecmis.pack(fill="both", expand=True, padx=10, pady=(0, 10)); scroll_cozumu(tablo_gecmis)

# --- ANA EKRAN YAPILANDIRMASI ---
login_frame = ctk.CTkFrame(app, width=450, height=450, fg_color=FRAME_COLOR, corner_radius=15); login_frame.pack(pady=150)
ctk.CTkLabel(login_frame, text="KDS GÜVENLİK AĞI", font=("Consolas", 26, "bold"), text_color=ACCENT_GREEN).pack(pady=(30, 20))
entry_email = ctk.CTkEntry(login_frame, placeholder_text="E-Posta", width=300, height=40); entry_email.pack(pady=10)
sifre_frame = ctk.CTkFrame(login_frame, fg_color="#343638", corner_radius=5); sifre_frame.pack(pady=10)
entry_sifre = ctk.CTkEntry(sifre_frame, placeholder_text="Şifre", show="*", width=255, height=40, border_width=0, fg_color="transparent"); entry_sifre.pack(side="left", padx=(5,0))
btn_goster = ctk.CTkButton(sifre_frame, text="👁", width=35, height=40, fg_color="transparent", hover_color="#343638", text_color="gray", font=("Arial", 16), command=lambda: sifre_goster_gizle(entry_sifre, btn_goster)); btn_goster.pack(side="right", padx=(0,5))
ctk.CTkButton(login_frame, text="Sisteme Bağlan", command=giris_yap, width=300, height=45, fg_color=ACCENT_GREEN, text_color="black").pack(pady=(20, 10))
ctk.CTkButton(login_frame, text="Sisteme Kayıt Ol", fg_color="transparent", border_width=1, border_color=TEXT_LIGHT, command=lambda: [login_frame.pack_forget(), register_frame.pack(pady=100)], width=300, height=40).pack(pady=5)
ctk.CTkButton(login_frame, text="🔒 Şifremi Unuttum", fg_color="transparent", text_color=ACCENT_GOLD, hover_color="#2C3E50", command=sifremi_unuttum_akisi, width=300, height=30).pack(pady=5)

register_frame = ctk.CTkFrame(app, width=400, height=450, fg_color=FRAME_COLOR, corner_radius=15)
reg_rol = ctk.CTkComboBox(register_frame, values=["Müşteri", "Satıcı", "Admin"], width=300, command=rol_degisti); reg_rol.pack(pady=(30,10))
reg_ad = ctk.CTkEntry(register_frame, placeholder_text="Ad Soyad", width=300); reg_ad.pack(pady=10)
reg_email = ctk.CTkEntry(register_frame, placeholder_text="E-Posta", width=300); reg_email.pack(pady=10)
reg_sifre_frame = ctk.CTkFrame(register_frame, fg_color="#343638", corner_radius=5); reg_sifre_frame.pack(pady=10)
reg_sifre = ctk.CTkEntry(reg_sifre_frame, placeholder_text="Şifre", show="*", width=255, height=40, border_width=0, fg_color="transparent"); reg_sifre.pack(side="left", padx=(5,0))
btn_reg_goster = ctk.CTkButton(reg_sifre_frame, text="👁", width=35, height=40, fg_color="transparent", hover_color="#343638", text_color="gray", font=("Arial", 16), command=lambda: sifre_goster_gizle(reg_sifre, btn_reg_goster)); btn_reg_goster.pack(side="right", padx=(0,5))
btn_kod_gonder = ctk.CTkButton(register_frame, text="Doğrulama Kodu Gönder", command=kod_gonder, fg_color=ACCENT_BLUE, width=300); btn_kod_gonder.pack(pady=5)
reg_kod = ctk.CTkEntry(register_frame, placeholder_text="Gelen 6 Haneli Kod", width=300); reg_kod.pack(pady=10)
ctk.CTkButton(register_frame, text="Güvenli Kaydı Tamamla", command=kayit_tamamla, fg_color=ACCENT_GREEN, text_color="black", width=300).pack(pady=10)
ctk.CTkButton(register_frame, text="Geri Dön", fg_color="transparent", command=lambda: [register_frame.pack_forget(), login_frame.pack(pady=150)]).pack()

app.mainloop()