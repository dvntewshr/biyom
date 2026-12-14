import './style.css';

interface AylikVeri {
  ay: string;
  ay_adi: string;
  gun_sayisi: number;
  ort_pm10: number;
  ort_no2: number;
  maks_pm10: number;
  maks_no2: number;
  dusuk_gun: number;
  orta_gun: number;
  yuksek_gun: number;
  ay_risk: string;
  ay_risk_kod: 'low' | 'medium' | 'high';
  ay_oneri: string;
}

interface GunlukVeri {
  tarih: string;
  ay: string;
  pm10: number;
  no2: number;
  so2: number | null;
  risk: string;
  risk_kod: 'low' | 'medium' | 'high';
  oneri: string;
}

interface PanelVerisi {
  meta: {
    istasyon: string;
    veri_kaynagi: string;
    tarih_araligi: string;
    toplam_ham_satir: number;
    temizlenen_eksik_satir: number;
    analiz_edilen_gun: number;
    genel_ort_pm10: number;
    genel_ort_no2: number;
    en_yuksek_pm10: { tarih: string; deger: number };
    en_yuksek_no2: { tarih: string; deger: number };
    risk_ozeti: { dusuk: number; orta: number; yuksek: number };
  };
  aylik: AylikVeri[];
  gunluk: GunlukVeri[];
}

const app = document.querySelector<HTMLDivElement>('#app')!;

async function baslat() {
  try {
    const response = await fetch('/data.json');
    if (!response.ok) {
      throw new Error('data.json yüklenemedi. Önce python analyze.py çalıştırın.');
    }
    const data: PanelVerisi = await response.json();
    arayuzuCiz(data);
  } catch (err) {
    app.innerHTML = `<div class="container"><div class="card"><h2>Veri Yükleme Hatası</h2><p>${String(err)}</p></div></div>`;
  }
}

function arayuzuCiz(data: PanelVerisi) {
  const varsayilanAy = data.aylik.find((a) => a.ay === '2024-04')?.ay ?? data.aylik[0].ay;

  app.innerHTML = `
    <div class="container">
      <header>
        <div>
          <h1>Kandilli Hava Kalitesi &amp; Dış Mekân Güvenlik Paneli</h1>
          <p>COP31 – TA-3 İklime Dirençli Şehirler | İstasyon: ${data.meta.istasyon}</p>
        </div>
        <div class="controls">
          <div class="control-group">
            <label for="aySec">Ay Seçin</label>
            <select id="aySec">
              ${data.aylik
                .map(
                  (a) =>
                    `<option value="${a.ay}" ${a.ay === varsayilanAy ? 'selected' : ''}>${a.ay_adi}</option>`
                )
                .join('')}
            </select>
          </div>
          <div class="control-group">
            <label for="gunSec">Gün Seçin (İsteğe Bağlı)</label>
            <select id="gunSec"></select>
          </div>
        </div>
      </header>

      <section id="riskBanner" class="risk-banner risk-low"></section>

      <section id="cardsGrid" class="cards-grid"></section>

      <section class="charts-grid">
        <div class="chart-card">
          <h2>Grafik 1: Aylık Ortalama PM10 ve NO2 Değişimi</h2>
          <img src="/grafik1_aylik_trend.png" alt="Aylık Ortalama PM10 ve NO2 Trendi" />
        </div>
        <div class="chart-card">
          <h2>Grafik 2: Yıllık Dış Mekân Risk Gün Dağılımı</h2>
          <img src="/grafik2_risk_dagilimi.png" alt="Risk Gün Dağılımı" />
        </div>
      </section>

      <footer>
        <div>
          <strong>Veri Kaynağı:</strong> ${data.meta.veri_kaynagi} (${data.meta.tarih_araligi})
        </div>
        <div>
          <strong>Veri Temizliği:</strong> ${data.meta.toplam_ham_satir} ham kayıt &rarr; ${data.meta.temizlenen_eksik_satir} eksik satır çıkarıldı &rarr; <strong>${data.meta.analiz_edilen_gun} geçerli gün</strong> analiz edildi (sentetik veri içermez).
        </div>
      </footer>
    </div>
  `;

  const aySec = document.getElementById('aySec') as HTMLSelectElement;
  const gunSec = document.getElementById('gunSec') as HTMLSelectElement;

  const gunleriDoldur = (seciliAy: string) => {
    const ayGunleri = data.gunluk.filter((g) => g.ay === seciliAy);
    gunSec.innerHTML =
      `<option value="ALL">Tüm Ay Özeti (${ayGunleri.length} gün)</option>` +
      ayGunleri
        .map((g) => `<option value="${g.tarih}">${g.tarih} — ${g.risk} (PM10: ${g.pm10})</option>`)
        .join('');
  };

  const guncelle = () => {
    const seciliAy = aySec.value;
    const seciliGun = gunSec.value;
    const banner = document.getElementById('riskBanner')!;
    const grid = document.getElementById('cardsGrid')!;

    if (seciliGun === 'ALL') {
      const ayObj = data.aylik.find((a) => a.ay === seciliAy)!;
      banner.className = `risk-banner risk-${ayObj.ay_risk_kod}`;
      banner.innerHTML = `
        <span class="risk-badge">${ayObj.ay_adi}: ${ayObj.ay_risk}</span>
        <div class="risk-advice">${ayObj.ay_oneri}</div>
      `;

      grid.innerHTML = `
        <div class="card">
          <div class="card-label">Aylık Ortalama PM10</div>
          <div class="card-value">${ayObj.ort_pm10} µg/m³</div>
          <div class="card-sub">Ay içi zirve: ${ayObj.maks_pm10} µg/m³</div>
        </div>
        <div class="card">
          <div class="card-label">Aylık Ortalama NO2</div>
          <div class="card-value">${ayObj.ort_no2} µg/m³</div>
          <div class="card-sub">Ay içi zirve: ${ayObj.maks_no2} µg/m³</div>
        </div>
        <div class="card">
          <div class="card-label">Aylık Riskli Gün Sayısı</div>
          <div class="card-value">${ayObj.orta_gun + ayObj.yuksek_gun} / ${ayObj.gun_sayisi} gün</div>
          <div class="card-sub">Düşük: ${ayObj.dusuk_gun} | Orta: ${ayObj.orta_gun} | Yüksek: ${ayObj.yuksek_gun}</div>
        </div>
        <div class="card">
          <div class="card-label">Yıllık En Yüksek PM10</div>
          <div class="card-value">${data.meta.en_yuksek_pm10.deger} µg/m³</div>
          <div class="card-sub">Tarih: ${data.meta.en_yuksek_pm10.tarih}</div>
        </div>
      `;
    } else {
      const gunObj = data.gunluk.find((g) => g.tarih === seciliGun)!;
      banner.className = `risk-banner risk-${gunObj.risk_kod}`;
      banner.innerHTML = `
        <span class="risk-badge">${gunObj.tarih}: ${gunObj.risk}</span>
        <div class="risk-advice">${gunObj.oneri}</div>
      `;

      grid.innerHTML = `
        <div class="card">
          <div class="card-label">Günlük PM10</div>
          <div class="card-value">${gunObj.pm10} µg/m³</div>
          <div class="card-sub">Eşik: ≤45 Düşük | 45–75 Orta | &gt;75 Yüksek</div>
        </div>
        <div class="card">
          <div class="card-label">Günlük NO2</div>
          <div class="card-value">${gunObj.no2} µg/m³</div>
          <div class="card-sub">Yıllık ortalama: ${data.meta.genel_ort_no2} µg/m³</div>
        </div>
        <div class="card">
          <div class="card-label">Günlük SO2</div>
          <div class="card-value">${gunObj.so2 !== null ? `${gunObj.so2} µg/m³` : 'Ölçüm yok'}</div>
          <div class="card-sub">Gerçek istasyon kaydı</div>
        </div>
        <div class="card">
          <div class="card-label">Dış Mekân Durumu</div>
          <div class="card-value">${gunObj.risk}</div>
          <div class="card-sub">PM10 kural motoru çıktısı</div>
        </div>
      `;
    }
  };

  aySec.addEventListener('change', () => {
    gunleriDoldur(aySec.value);
    guncelle();
  });
  gunSec.addEventListener('change', guncelle);

  gunleriDoldur(varsayilanAy);
  guncelle();
}

baslat();
