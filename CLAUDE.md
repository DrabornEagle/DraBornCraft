# DraBornCraft

2D, 2.5D ve 3D arasında dönüşen hayatta kalma ve üretim oyunu. Web ve Android aynı `dist/` dosyalarını kullanır.

## Oturum kuralı

Oturum başında DEVAM.md dosyasını oku. İş bitince DEVAM.md'yi güncelle ve commit et.

## Yapı

- `client/src/game/data.js`: eşya, tarif, yaratık, görev, boss verisi ve `VERSION`.
- `client/src/game/`: oynanış; `bosses.js` muhafızlar, `player.js` hareket, `build.js` inşa.
- `client/src/core/`: render, boyut kamerası, malzemeler. `client/src/world/`: arazi, bitki, diyarlar.
- `client/src/ui/`: launcher, HUD, harita. `client/src/net/`: çevrimiçi oyun ve güncelleyici.
- `server/src/index.js`: Cloudflare sunucusu (`Hub` hesaplar, `World` ortak dünya).
- `android/`: Java kabuk. `Patcher.java` oyun dosyalarını, `MainActivity.java` APK'yı günceller.
- `dist/` ve `dist-packs/fullhd/pack.json` üretilir, elle düzenleme.

## Komutlar

```bash
cd client && npm ci && npm run dev        # yerel oyun, 127.0.0.1:5199
cd client && npm run build && npm test    # dist/ ve testler
cd server && npm ci && npx wrangler dev   # yerel sunucu, 8787; sonra npm test
cd android && ./gradlew :app:testDebugUnitTest :app:assembleRelease
python3 tools/readme/uret.py              # README görselleri
```

`client/dev/ikili.mjs` iki oyuncuyla çevrimiçi oyunu, `client/dev/guncelle.mjs` launcher güncellemesini dener.

## Kurallar

- Sürüm numarası iki yerde aynı olmalı: `version.json` ve `data.js` içindeki `VERSION`. APK çıkacaksa `code` bir artar.
- Android kabuğu değiştiyse ve oyun yeni kabuğa muhtaçsa `minShell` yeni `code` olur; oyuncular APK'yı yenilemeden devam edemez.
- Metinler Türkçe. Hiçbir ekranda mor zemin kullanma. Palet: #07130f, #ff7a2f, #4dffd0, #ffc94d.
- Anahtar, şifre ve `keystore.properties` commit edilmez.
- Sunucudaki kayıtlı oyuncu verisini bozacak bir değişiklikte `server/wrangler.jsonc` göçlerine yeni bir etiket ekle, eskisini değiştirme.
