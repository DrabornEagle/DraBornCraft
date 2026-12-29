# Devam

Son güncelleme: 2026-12-29

## Durum

- v0.1 (Android sürüm kodu 1) hazır. Oyun dosyaları `dist/`, Full HD paketi `dist-packs/fullhd/` içinde.
- Çevrimiçi sunucu yayında: `draborncraft-online` adlı Cloudflare Worker. Hesap, arkadaş listesi, davet ve beş kişilik ortak dünya burada çalışır.
- Launcher yeni sürümü bu deponun varsayılan dalındaki `dist/manifest.json` dosyasından görür.
- Site kopyası `DrabornEagle_Web` deposundaki `DraBornCraft/` klasöründedir. Oradaki "DraBornCraft web sync" akışı onu bu depodan eşitler.

## Telefondan geliştirme

1. Claude uygulamasında bu depoyu seçip ne istediğini yaz ya da GitHub'da dosyayı kalem simgesiyle düzenle.
2. Değişiklik varsayılan dala girince "Oyunu derle" akışı testleri çalıştırır, `dist/` klasörünü yeniler ve launcher güncellemeyi görür. Birkaç dakika sürer.
3. Launcher haberleri için yalnız `haberler.json` dosyasını düzenlemek yeter.

Yeni sürüm numarası için `version.json` içindeki `version` ile `client/src/game/data.js` içindeki `VERSION` aynı yapılır.

## APK

Yayındaki dosya `apk/DraBornCraft.apk`. Oyun güncellemesi için yeni APK gerekmez, yalnız `android/` değişince gerekir.

GitHub'ın imzalı APK üretmesi için bir kez şunlar eklenir (telefon tarayıcısında, depo sayfasında Settings, Secrets and variables, Actions, New repository secret):

| Ad | Değer |
|:--|:--|
| `DBC_KEYSTORE_B64` | Anahtar dosyasının base64 metni |
| `DBC_KEYSTORE_PASSWORD` | Anahtar deposu şifresi |
| `DBC_KEY_ALIAS` | Anahtar adı |
| `DBC_KEY_PASSWORD` | Anahtar şifresi |

Sonra `version.json` içindeki `code` bir artırılır. "Android APK" akışı imzalı dosyayı `apk/` klasörüne yazar, launcher da yeni APK'yı oradan kurar.

Anahtar kaybolursa kurulu uygulamalar güncellenemez. Yedeğini depo dışında sakla.

## Sunucu

`server/` değişince `cd server && npx wrangler deploy` gerekir (Cloudflare girişi ister). Oyuncu verisi SQLite tabanlı Durable Object içindedir.

## Sırada

- Gerçek telefonlarda performans ölçümü ve kalite ön ayarlarının buna göre ince ayarı.
- Yeni tarif, yaratık ve diyar düzenleri.
- Google Play'e çıkılırsa `assetlinks.json` kaydı ve AAB çıktısı.
