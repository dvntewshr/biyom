import json
import os
import pandas as pd
import matplotlib.pyplot as plt

CSV_PATH = os.path.join("data", "kandilli.csv")
PUBLIC_DIR = "public"
os.makedirs(PUBLIC_DIR, exist_ok=True)

# 1. Veriyi oku
df_raw = pd.read_csv(CSV_PATH)
toplam_ham_satir = len(df_raw)

# Tarih ve sayısal sütunları standartlaştır
df_raw["Tarih_dt"] = pd.to_datetime(df_raw["Tarih"], errors="coerce")
for col in ["PM10 (µg/m³)", "SO2 (µg/m³)", "NO2 (µg/m³)", "NOX (µg/m³)", "NO (µg/m³)"]:
    df_raw[col] = pd.to_numeric(df_raw[col], errors="coerce")

# Eksik PM10 veya NO2 satırlarını temizle (sentetik/uydurma veri eklenmez)
df = df_raw.dropna(subset=["Tarih_dt", "PM10 (µg/m³)", "NO2 (µg/m³)"]).copy()
df = df.sort_values("Tarih_dt").reset_index(drop=True)
temizlenen_satir = toplam_ham_satir - len(df)

# 2. Kural Mantığı (PM10 bazlı dış mekân güvenlik sınıfı)
def risk_hesapla(pm10: float):
    if pm10 <= 45:
        return (
            "Düşük Risk",
            "low",
            "Açık alan etkinlikleri, okul bahçesi kullanımı ve dış mekân sporları için uygundur.",
        )
    elif pm10 <= 75:
        return (
            "Orta Risk",
            "medium",
            "Hassas gruplar (astım/solunum hassasiyeti olan öğrenciler, çocuklar) uzun süreli yoğun açık alan eforundan kaçınmalıdır.",
        )
    else:
        return (
            "Yüksek Risk",
            "high",
            "Açık alan etkinlikleri ve beden eğitimi dersleri kısıtlanmalı, mümkünse kapalı alanlar tercih edilmelidir.",
        )

risk_results = df["PM10 (µg/m³)"].apply(risk_hesapla)
df["Risk"] = [r[0] for r in risk_results]
df["RiskKod"] = [r[1] for r in risk_results]
df["Oneri"] = [r[2] for r in risk_results]

df["TarihStr"] = df["Tarih_dt"].dt.strftime("%Y-%m-%d")
df["Ay"] = df["Tarih_dt"].dt.strftime("%Y-%m")

AY_ADLARI = {
    "2023-11": "Kasım 2023 (1 gün)",
    "2023-12": "Aralık 2023",
    "2024-01": "Ocak 2024",
    "2024-02": "Şubat 2024",
    "2024-03": "Mart 2024",
    "2024-04": "Nisan 2024",
    "2024-05": "Mayıs 2024",
    "2024-06": "Haziran 2024",
    "2024-07": "Temmuz 2024",
    "2024-08": "Ağustos 2024",
    "2024-09": "Eylül 2024",
    "2024-10": "Ekim 2024",
    "2024-11": "Kasım 2024",
}

# 3. Aylık özetleri hesapla (2023-12'den 2024-11'e tam aylar + 2023-11 dahil)
aylik_liste = []
for ay, grup in df.groupby("Ay", sort=True):
    dusuk = int((grup["RiskKod"] == "low").sum())
    orta = int((grup["RiskKod"] == "medium").sum())
    yuksek = int((grup["RiskKod"] == "high").sum())
    ort_pm10 = round(float(grup["PM10 (µg/m³)"].mean()), 2)
    ort_no2 = round(float(grup["NO2 (µg/m³)"].mean()), 2)
    maks_pm10 = round(float(grup["PM10 (µg/m³)"].max()), 2)
    maks_no2 = round(float(grup["NO2 (µg/m³)"].max()), 2)

    # Aylık özet risk değerlendirmesi (yüksek/orta risk gün sayısına ve ortalamaya göre)
    if yuksek >= 2 or ort_pm10 > 75:
        ay_risk, ay_kod = "Yüksek Riskli Günler İçeriyor", "high"
        ay_oneri = f"Bu ayda {yuksek} gün Yüksek Risk eşiği (>75 µg/m³) aşıldı. Özellikle pik günlerde açık alan etkinlikleri kapalı alana alınmalıdır."
    elif (orta + yuksek) >= 3 or ort_pm10 > 45:
        ay_risk, ay_kod = "Orta Riskli Günler İçeriyor", "medium"
        ay_oneri = f"Bu ayda {orta + yuksek} gün PM10 eşiği (45 µg/m³) aşıldı. Hassas gruplar için günlük ölçüm kontrol edilerek dış mekân planlanmalıdır."
    else:
        ay_risk, ay_kod = "Genel Olarak Düşük Risk", "low"
        ay_oneri = "Ay genelinde hava kalitesi dış mekân etkinlikleri ve okul bahçesi kullanımı için uygundur."

    aylik_liste.append({
        "ay": ay,
        "ay_adi": AY_ADLARI.get(ay, ay),
        "gun_sayisi": int(len(grup)),
        "ort_pm10": ort_pm10,
        "ort_no2": ort_no2,
        "maks_pm10": maks_pm10,
        "maks_no2": maks_no2,
        "dusuk_gun": dusuk,
        "orta_gun": orta,
        "yuksek_gun": yuksek,
        "ay_risk": ay_risk,
        "ay_risk_kod": ay_kod,
        "ay_oneri": ay_oneri,
    })

gunluk_liste = []
for _, row in df.iterrows():
    so2_val = None if pd.isna(row["SO2 (µg/m³)"]) else round(float(row["SO2 (µg/m³)"]), 2)
    gunluk_liste.append({
        "tarih": row["TarihStr"],
        "ay": row["Ay"],
        "pm10": round(float(row["PM10 (µg/m³)"]), 2),
        "no2": round(float(row["NO2 (µg/m³)"]), 2),
        "so2": so2_val,
        "risk": row["Risk"],
        "risk_kod": row["RiskKod"],
        "oneri": row["Oneri"],
    })

en_yuksek_pm10_satir = df.loc[df["PM10 (µg/m³)"].idxmax()]
en_yuksek_no2_satir = df.loc[df["NO2 (µg/m³)"].idxmax()]

output_data = {
    "meta": {
        "istasyon": str(df["İstasyon"].iloc[0]),
        "veri_kaynagi": "Marmara Air Quality Data 2024 – Istanbul Kandilli (Kaggle, Gerçek Ölçüm Verisi)",
        "tarih_araligi": f"{df['TarihStr'].min()} – {df['TarihStr'].max()}",
        "toplam_ham_satir": toplam_ham_satir,
        "temizlenen_eksik_satir": temizlenen_satir,
        "analiz_edilen_gun": int(len(df)),
        "genel_ort_pm10": round(float(df["PM10 (µg/m³)"].mean()), 2),
        "genel_ort_no2": round(float(df["NO2 (µg/m³)"].mean()), 2),
        "en_yuksek_pm10": {
            "tarih": en_yuksek_pm10_satir["TarihStr"],
            "deger": round(float(en_yuksek_pm10_satir["PM10 (µg/m³)"]), 2),
        },
        "en_yuksek_no2": {
            "tarih": en_yuksek_no2_satir["TarihStr"],
            "deger": round(float(en_yuksek_no2_satir["NO2 (µg/m³)"]), 2),
        },
        "risk_ozeti": {
            "dusuk": int((df["RiskKod"] == "low").sum()),
            "orta": int((df["RiskKod"] == "medium").sum()),
            "yuksek": int((df["RiskKod"] == "high").sum()),
        },
    },
    "aylik": aylik_liste,
    "gunluk": gunluk_liste,
}

with open(os.path.join(PUBLIC_DIR, "data.json"), "w", encoding="utf-8") as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)

# 4. Grafik 1: Aylık Ortalama PM10 ve NO2 Değişimi (tam aylar: 2023-12 – 2024-11)
plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

tam_aylar = [a for a in aylik_liste if a["gun_sayisi"] >= 15]
etiketler = [a["ay"] for a in tam_aylar]
pm10_ort = [a["ort_pm10"] for a in tam_aylar]
no2_ort = [a["ort_no2"] for a in tam_aylar]

fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
ax.plot(etiketler, pm10_ort, marker="o", linewidth=2.5, color="#0f766e", label="PM10 Aylık Ortalama (µg/m³)")
ax.plot(etiketler, no2_ort, marker="s", linewidth=2.5, color="#ea580c", label="NO2 Aylık Ortalama (µg/m³)")
ax.axhline(45, color="#d97706", linestyle="--", linewidth=1.3, label="PM10 Orta Risk Eşiği (45 µg/m³)")

ax.set_title("Kandilli İstasyonu Aylık Ortalama PM10 ve NO2 Trendi (Aralık 2023 – Kasım 2024)", fontsize=11.5, fontweight="bold", pad=12)
ax.set_xlabel("Ay", fontsize=10)
ax.set_ylabel("Konsantrasyon (µg/m³)", fontsize=10)
ax.grid(True, linestyle=":", alpha=0.55)
ax.legend(frameon=True, facecolor="white", fontsize=9)
plt.xticks(rotation=35, ha="right", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(PUBLIC_DIR, "grafik1_aylik_trend.png"), dpi=160)
plt.close()

# 5. Grafik 2: Risk Seviyelerine Göre Gün Dağılımı
risk_labels = ["Düşük Risk\n(PM10 ≤ 45)", "Orta Risk\n(45 < PM10 ≤ 75)", "Yüksek Risk\n(PM10 > 75)"]
risk_counts = [
    output_data["meta"]["risk_ozeti"]["dusuk"],
    output_data["meta"]["risk_ozeti"]["orta"],
    output_data["meta"]["risk_ozeti"]["yuksek"],
]
colors = ["#16a34a", "#f59e0b", "#dc2626"]

fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=160)
bars = ax.bar(risk_labels, risk_counts, color=colors, width=0.52, edgecolor="#1f2937", linewidth=0.6)

toplam = sum(risk_counts)
for bar, val in zip(bars, risk_counts):
    yuzde = (val / toplam) * 100
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        val + 6,
        f"{val} gün\n(%{yuzde:.1f})",
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
        color="#111827",
    )

ax.set_ylim(0, max(risk_counts) * 1.18)
ax.set_title("Kandilli İstasyonu Dış Mekân Güvenlik Risk Dağılımı (Toplam 362 Gün)", fontsize=11.5, fontweight="bold", pad=12)
ax.set_ylabel("Gün Sayısı", fontsize=10)
ax.grid(axis="y", linestyle=":", alpha=0.55)
plt.tight_layout()
plt.savefig(os.path.join(PUBLIC_DIR, "grafik2_risk_dagilimi.png"), dpi=160)
plt.close()

print("Analiz tamamlandı!")
print(f"Ham satır: {toplam_ham_satir}, Temizlenen eksik satır: {temizlenen_satir}, Kullanılan gün: {len(df)}")
print(f"Risk dağılımı -> Düşük: {risk_counts[0]}, Orta: {risk_counts[1]}, Yüksek: {risk_counts[2]}")
