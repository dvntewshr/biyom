# Kandilli Hava Kalitesi & Dış Mekân Güvenlik Paneli

**Etkinlik:** COP31 İklim ve Yapay Zekâ Hackathonu (14 Aralık 2026 – İstinye Üniversitesi)  
**Tema:** TA-3: İklime Dirençli Şehirler (Şehirler ve Sağlık)

## Proje Özeti
İstanbul Kandilli ölçüm istasyonuna ait 2024 dönemi gerçek hava kalitesi verilerini (`PM10`, `NO2`, `SO2`) Python ile temizleyip analiz eden; günlük ve aylık dış mekân güvenlik riskini (`Düşük`, `Orta`, `Yüksek Risk`) hesaplayarak TypeScript + Vite tek ekranlı arayüzünde sunan karar destek prototipidir.

## Veri Kaynağı ve Veri Dürüstlüğü
- **Veri Seti:** Marmara Air Quality Data 2024 – Istanbul Kandilli (Kaggle)
- **Tarih Aralığı:** 30 Kasım 2023 – 30 Kasım 2024
- **Temizlik:** 367 ham kayıttan `PM10`/`NO2` değeri eksik olan 5 satır çıkarılmış, **362 geçerli gün** analiz edilmiştir. Sentetik veya tahmini veri eklenmemiştir.

## Kural Mantığı
- **Düşük Risk (`PM10 <= 45 µg/m³`):** Açık alan etkinlikleri ve spor için uygun.
- **Orta Risk (`45 < PM10 <= 75 µg/m³`):** Hassas gruplar uzun süreli yoğun açık alan eforundan kaçınmalı.
- **Yüksek Risk (`PM10 > 75 µg/m³`):** Açık alan etkinlikleri kısıtlanmalı, kapalı alan tercih edilmeli.

## Kurulum ve Çalıştırma
```bash
# 1. Python paketlerini kur ve veri analizini çalıştır
pip install -r requirements.txt
python analyze.py

# 2. TypeScript + Vite web arayüzünü kur ve başlat
npm install
npm run dev
```
*(Not: Windows'ta `python` komutu tanınmıyorsa `py -m pip install -r requirements.txt` ve `py analyze.py` kullanabilirsiniz.)*
