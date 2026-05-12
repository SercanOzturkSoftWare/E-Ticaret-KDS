# 🚀 E-Ticaret Karar Destek Sistemi (KDS) & Simülasyon Motoru

Bu proje, Python ve SQL Server kullanılarak geliştirilmiş, içerisinde otonom veri üretimi, makine öğrenmesi destekli tahminler ve detaylı güvenlik logları barındıran gelişmiş bir E-Ticaret ve Karar Destek Sistemi (KDS) mimarisidir.

## 🌟 Öne Çıkan Özellikler

- **🤖 Hibrit Veri ve Otonom Simülasyon Motoru:** Sistem, dışa bağımlı olmadan önceden tanımlanmış gerçek piyasa verilerini kullanarak saniyeler içinde binlerce satırlık (Müşteri, Sipariş, Kargo) sanal veri üretebilir.
- **🧠 Makine Öğrenmesi (AI) Tahmin Motoru:** Veritabanındaki geçmiş satış trendlerini analiz ederek, lineer eğilim algoritmalarıyla "Gelecek Ay Beklenen Artış" oranlarını hesaplar ve Admin'e stok önerilerinde bulunur.
- **🛡️ Güvenlik ve Audit Trail (Loglama):** Kullanıcı girişleri, şifre sıfırlamaları, kargo hareketleri ve profil güncellemeleri dahil tüm işlemler `Sistem_Loglari` tablosunda saniyesi saniyesine kayıt altına alınır. (Deadlock korumalı).
- **📄 Dinamik E-Fatura Kesimi:** Siparişler tamamlandığında arka planda otomatik KDV hesaplaması yapılır ve kullanıcıya anında HTML/PDF formatında kurumsal E-Fatura sunulur.
- **📊 Etkileşimli UI/UX:** `customtkinter` ve `matplotlib` kullanılarak, üzerine gelindiğinde detay veren (hover) canlı pasta ve sütun grafikleriyle donatılmış, 3 farklı kullanıcı paneli (Admin, Müşteri, Satıcı).

## 🛠️ Kurulum ve Kullanım

1. Veritabanı için bilgisayarınızda **SQL Server (MSSQL)** kurulu olmalıdır.
2. Repo'yu klonlayın ve kütüphaneleri yükleyin:
   `pip install -r requirements.txt`
3. E-Posta doğrulama (OTP) ve şifre sıfırlama sisteminin çalışması için `main.py` içindeki `mail_gonder` fonksiyonuna kendi Gmail adresinizi ve App Password'ünüzü (Uygulama Şifresi) girin.
4. `python main.py` komutu ile uygulamayı başlatın.
5. Sistem ilk açılışta `ETicaretAnalizDB_Final` veritabanına bağlanıp tabloları (Dynamic Schema Management) otomatik olarak onaracak ve kuracaktır.

## 👨‍💻 Mimari Yaklaşım

Bu proje, standart bir CRUD operasyonunun ötesine geçerek; Threading (Eşzamanlılık) ile otonom kargo yönetimi, Type Safety korumaları ve SQL Server üzerinde ağır `JOIN` operasyonlarıyla veri analizi yapacak şekilde tasarlanmıştır.
