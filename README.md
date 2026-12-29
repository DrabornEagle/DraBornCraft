<p align="center"><a href="https://www.draborneagle.com/DraBornCraft/"><img src="docs/gorsel/baslik.svg" width="100%" alt="DraBornCraft: 2D, 2.5D ve 3D arasında dönüşen hayatta kalma ve üretim oyunu"></a></p>

<h3 align="center">Gök yarıldı, boyutlar birbirine karıştı. Topla, üret, kur ve dünyayı arkadaşlarınla onar.</h3>

<p align="center">
<a href="https://www.draborneagle.com/DraBornCraft/"><img src="docs/gorsel/dugme-oyna.svg" width="46%" alt="Tarayıcıda oyna"></a>
<a href="https://raw.githubusercontent.com/DrabornEagle/DraBornCraft/HEAD/apk/DraBornCraft.apk"><img src="docs/gorsel/dugme-apk.svg" width="46%" alt="Android APK indir"></a>
</p>

<img src="docs/gorsel/ayrac.svg" width="100%" alt="">

## 🌀 Dünya tek boyutta durmuyor

<img src="docs/gorsel/boyut.webp" width="100%" alt="Oyuncu dünyayı 3D, 2.5D ve 2D arasında dönüştürüyor">

**Boyut Kırma.** Prizmanı kullan, dünya 2D düzleme insin. Derinlik kaybolur; uçurumun ötesi yanına gelir, tek vuruş arka arkaya duran her şeye değer.

<img src="docs/gorsel/kharzul.webp" width="100%" alt="Dünya Yutan Kharzul çevreyi içine çekerek büyüyor">

**Kharzul, Dünya Yutan.** Taşı, ağacı, toprağı içine çeker ve evre evre büyür. Büyüdükçe dünyayı 2D, 2.5D ve 3D arasında savurur.

Ana görünümü sen seçersin: omuz üstünden **3D** ya da yukarıdan **2.5D**. Portalların ardındaki diyarlarda ve boss savaşlarında boyutu dünya seçer.

## 👹 Yedi bölge, yedi dev muhafız

<img src="docs/gorsel/muhafizlar.svg" width="100%" alt="Verdanor, Sahruk, Iskaryn, Ferrox, Mycella, Prizmark ve Kharzul">

Her muhafızın kendi arenası, kendi saldırıları, kendi boyut oyunu ve kendi müziği var.

<img src="docs/gorsel/ayrac.svg" width="100%" alt="">

## ⚒️ Neler yapabilirsin?

| | |
|:--|:--|
| 🌲 **Hayatta kal** | Açlık, susuzluk, sıcaklık, gece ve gündüz. Ağaç kes, maden kaz, avlan, ek ve pişir. |
| 🔨 **Üret** | Taştan prizmaya dört alet ve zırh düzeyi. Tezgâh, fırın, örs, simya masası ve prizma tezgâhı. |
| 🏠 **Kur** | Zemin, duvar, kapı, çatı, sandık ve ocak. Yapıların kayıtta ve haritada kalır. |
| 🧬 **Gezginini yarat** | Beden, saç, sakal, pelerin, renkler ve dört köken. Üç dallı yetenek ağacı. |
| 🗺️ **3D harita** | Döndür, yaklaştır, süz. Yol taşları, portallar, hazineler, yapıların ve arkadaşların üzerinde. |
| 🪂 **Prizma Kanadı** | İlk muhafızın özünden kanadını yap, zirvelerden aşağı süzül. |

<p align="center">
<img src="docs/gorsel/launcher.webp" width="100%" alt="Launcher ekranı">
<img src="docs/gorsel/karakter.webp" width="49%" alt="Karakter yaratma ekranı">
<img src="docs/gorsel/harita.webp" width="49%" alt="Üç boyutlu dünya haritası">
</p>

## 🤝 Birlikte oyna

1. Launcher'da **Hesap aç**. E-posta istenmez, kullanıcı adı ve şifre yeter.
2. **Arkadaşlar** sekmesinden arkadaşının adını ekle.
3. Arkadaşın oyundayken **Katıl**'a bas. Aynı dünyaya inersiniz; bir dünyada beş kişiye kadar oynanır.

Çevrimiçi oyun ücretsizdir. Hesap açmadan tek başına da oynayabilirsin.

## 🚀 Kendini güncelleyen launcher

Bu depoya yeni sürüm girince launcher bunu görür, yalnızca değişen dosyaları indirir, her dosyayı doğrular ve oyunu yeniler. Yeni APK kurman gerekmez. Standart HD dokular oyunla gelir; **Full HD** düğmesi 1024 piksellik doku paketini kurar.

<img src="docs/gorsel/ayrac.svg" width="100%" alt="">

<details>
<summary><b>🛠️ Geliştirmek isteyenler için</b></summary>

<br>

| Klasör | İçinde ne var |
|:--|:--|
| `client/` | Oyun ve launcher (three.js, Vite) |
| `server/` | Hesap, arkadaş ve ortak dünya sunucusu (Cloudflare Workers) |
| `android/` | Android kabuğu, güncelleyici ve imzalama ayarı |
| `tools/` | Model, doku, dünya, müzik ve README görseli üreticileri |
| `apk/` | İmzalı Android uygulaması |
| `dist/`, `dist-packs/` | Yayındaki oyun dosyaları ve Full HD paketi (otomatik üretilir) |

```bash
cd client && npm ci
npm run dev      # http://127.0.0.1:5199
npm test
npm run build    # ../dist
```

Telefondan geliştirme, sürüm çıkarma ve APK imzalama adımları [DEVAM.md](DEVAM.md) dosyasında.

Modeller, dokular, dünya, müzik ve arayüz bu proje için sıfırdan üretildi. Yazı tipleri: Grenze Gotisch ve Exo 2 (SIL Open Font License).

</details>

<p align="center"><sub>v0.1 · <a href="https://www.draborneagle.com">DrabornEagle</a></sub></p>
