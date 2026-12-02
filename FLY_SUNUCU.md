# Fly.io Sunucusu — Gür-Techs Ajan Ofisi

> Hazırlanma tarihi: 2 Aralık 2026. Kaynak: depodaki kod ve yapılandırma dosyaları
> (`ofis-sunucu/fly.toml`, `Dockerfile`, `server.js`, `.github/workflows/fly-yukle.yml`).
>
> **Önemli dürüstlük notu:** Bu belgeyi hazırlarken canlı Fly hesabına erişimim yoktu
> (Fly API anahtarı bende yok, ağ kısıtlı). Aşağıdaki bilgiler **koddan okunan
> yapılandırmadır**; "şu an gerçekte kaç makine çalışıyor, ne kadar CPU/RAM kullanıyor,
> fatura ne" gibi canlı değerler **ölçülmemiştir**. Bunları 7. bölümdeki komutlarla
> kendi bilgisayarından öğrenebilirsin. Ölçülmeyen/tahmin olan her şey **(tahmin)**
> ya da **(doğrulanmadı)** diye işaretlidir.

---

## 1. Tek bakışta özet

| Konu | Değer |
|---|---|
| Fly uygulama adı | `gurtechs-ajan-ofisi` |
| Bölge | `ams` (Amsterdam) |
| Makine tipi | `shared-cpu-1x`, **512 MB RAM** |
| Çalışma biçimi | **Her zaman açık** (uyumaz, durmaz) |
| Kalıcı disk (volume) | **Yok** — disk geçicidir, yeniden başlatınca silinir |
| Çalışma ortamı | Node.js 22 (`node:22-slim`), tek süreç |
| Bağımlılık | Yalnızca `web-push` |
| Port | 3000 (dışarıya HTTPS, `force_https`) |
| Ne iş yapar? | Ajan Ofisi paneli (PWA) + API + GitHub vekili + zamanlayıcı + bildirim |
| Veriler nerede? | **Sunucuda değil, GitHub deposunda** (`ferhatatlasai-del/ferhat`) |
| Dağıtım | GitHub Actions → "Ajan Ofisi'ni Fly'a yükle" (`onay=EVET`) |
| Fly hesabı/kuruluşu | (doğrulanmadı — `fly orgs list` ile bak) |

**Tek cümleyle:** Bu sunucu "ince bir ön yüz + zamanlayıcı"dır. Kendi başına veri saklamaz,
video üretmez; paneli gösterir, GitHub'daki iş akışlarını (workflow) doğru saatte tetikler
ve depodaki dosyaları panele taşır.

---

## 2. Kimlik ve yapılandırma

### 2.1 `fly.toml` (özet)

```toml
app = "gurtechs-ajan-ofisi"
primary_region = "ams"

[http_service]
  internal_port = 3000
  force_https = true
  auto_stop_machines = "off"     # makine asla otomatik durmaz
  auto_start_machines = true
  min_machines_running = 1       # en az 1 makine hep çalışır

[[vm]]
  size = "shared-cpu-1x"
  memory = "512mb"
```

### 2.2 `Dockerfile`

```dockerfile
FROM node:22-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY server.js ./
COPY public ./public
ENV PORT=3000
EXPOSE 3000
USER node
CMD ["node","server.js"]
```

- Yalnızca `server.js` ve `public/` klasörü imaja girer. Depodaki diğer her şey
  (Python ajanları, video motoru, veri klasörleri) **sunucuya girmez**.
- `USER node`: root olmayan kullanıcıyla çalışır.

### 2.3 Dağıtım (deploy)

- İş akışı: `.github/workflows/fly-yukle.yml` ("Ajan Ofisi'ni Fly'a yükle").
- `onay=EVET` seçilirse: `ofis-sunucu/` klasöründen `flyctl deploy --remote-only -a gurtechs-ajan-ofisi`.
- `onay` EVET değilse: yalnızca `flyctl status` çalışır (hiçbir şey değişmez) — **bu, canlı durumu
  görmenin en kolay yoludur.**
- Güvenlik bekçisi: iş akışı uygulama adı `alkor-kalip-sistem` ise **durur**. (Aşağıdaki uyarıya bak.)
- Gereken GitHub sırrı: `FLY_API_TOKEN`.
- Panel/sunucu kodunda her değişiklikten sonra canlıya almak için bu iş akışı elle çalıştırılmalıdır;
  depoya birleştirmek (merge) tek başına Fly'ı güncellemez.

### 2.4 ⚠️ Karıştırılmaması gereken ayrı uygulama

`alkor-kalip-sistem` (ve `C:\KalipTakipSistemi`) **ayrı bir projedir**. Bu belgedeki sunucuyla
ilgisi yoktur. Ona dokunulmaz, bu depodan dağıtım yapılmaz.

---

## 3. Sunucu ne iş yapar?

`ofis-sunucu/server.js` (~1200 satır) tek dosyada şu görevleri yürütür:

### 3.1 Paneli sunar (PWA)
- `public/index.html` (~245 KB): "Ajan Ofisi" ekranları — Ana ekran, Yayın, Yorumlar, Yönetici,
  Üret, İstatistik vb.
- `sw.js` (servis çalışanı — bildirim alma) ve `manifest.webmanifest` (telefona uygulama gibi
  kurulum; ad: "Gür-Techs Ajan Ofisi").

### 3.2 JSON API (yaklaşık 51 rota tanımı)
- **14 rota şifresiz** (okuma/sağlık: örn. `/api/ping`, `/api/viral-durum`).
- **37 rota korumalı:** `X-Sifre` başlığı **ya da** 30 gün geçerli imzalı `ofis_oturum` çerezi
  ile (şifre her işlemde sorulmasın diye çerez eklendi).
- Yanlış şifre koruması: 8 hatalı denemede 15 dakika kilit.

### 3.3 GitHub vekili
- GitHub **Contents API** ile depodaki JSON/medya dosyalarını okur ve yazar.
- GitHub **Actions API** ile iş akışlarını başlatır (dispatch) ve durumlarını sorar.
- GitHub erişimi tek bir token ile yapılır; token **yalnızca Fly sırrı olarak** durur.

### 3.4 Zamanlayıcı (`zamKontrol`, 60 saniyede bir)
Sunucu her dakika saate bakar ve ilgili iş akışını tetikler. Saatler **Türkiye saati (UTC+3)**:

| Görev | Zamanlama |
|---|---|
| Hikâye yayını | 08:05–22:45, her 20 dakikada |
| Hikâye üretimi | 08:20 / 13:20 / 17:20 |
| Trend taraması | Pzt/Prş 06:30 sonrası |
| Viral video | Pzt/Çar/Cmt 14:00–21:00 arası |
| Nöbetçi (sağlık denetimi) | 08 / 12 / 16 / 20 (:10 sonrası) |
| İstatistik raporu | 09 / 12 / 15 / 18 / 21 |
| Temizlik | Her saat :40 |
| Otomatik hat (üret+yayınla) | 10:05 / 15:05 / 20:05 |
| Yönetici ajan | 08:30 ve 18:30 |
| Yorum ajanı | 08–22 arası her 30 dakikada |
| Akademi | Pazar 18:00 sonrası |

Notlar:
- "Bu saatte zaten tetikledim" kaydı (`zamYapilan`) **bellekte** tutulur; sunucu yeniden
  başlarsa sıfırlanır. İş akışları kendi içinde de çift çalışmaya karşı kontrol yapar.
- **Harcama kilidi (`durdur`):** `yapay_zeka/ayar.json` içinde `durdur` işareti varsa
  zamanlayıcı **OpenAI harcatan iş akışlarını hiç tetiklemez**. (Panelden açılıp kapatılır.)
  Şu an depoda `durdur` **ayarlı değil**.
- Zamanlayıcı `ZAMANLAYICI=kapali` ortam değişkeniyle kapatılabilir (varsayılan: açık).

### 3.5 Web push (telefon bildirimi)
- VAPID anahtarlarıyla bildirim gönderir (yayın yapıldı, sorun var vb.).
- Abonelikler şifreli olarak depoda saklanır: `bildirim/abonelikler.enc`
  (şifreleme anahtarı `BILDIRIM_SIRRI`).

### 3.6 Yüklemeler
- Panelden video (≤ 30 MB), STL modeli (≤ 25 MB), fotoğraf (≤ 3 MB) yüklenebilir.
- Dosyalar sunucuda **diske yazılmaz**; **bellekte tamponlanır** ve doğrudan GitHub deposuna
  gönderilir.

---

## 4. Sunucunun tuttuğu veri

**Kalıcı veri yok.** Sunucunun diski geçici olduğu için yeniden başlatma/dağıtımda her şey
sıfırlanır. Sistemin "veritabanı" GitHub deposudur:

| Depodaki yer | İçerik |
|---|---|
| `hikaye/` | Hikâye üretim/yayın kayıtları |
| `shorts/` | Kısa video kayıtları |
| `zincir/` | İçerik zinciri çıktıları |
| `yonetici/` | Yönetici ajanın raporları ve hafızası |
| `yorum/` | Yorum ajanı verileri |
| `yapay_zeka/ayar.json` | Model rolleri ve `durdur` anahtarı |
| `modeller/` | STL modelleri (örn. `ornek_kup.stl`) |
| `videolar/` | Üretilmiş videolar (~22 MB) |
| `bildirim/abonelikler.enc` | Şifreli push abonelikleri |

Depo boyutu (`.git` dahil) yaklaşık **657 MB** (ölçüm: 2 Aralık 2026). Bu, GitHub tarafında
büyüyen asıl yüktür; Fly sunucusunu etkilemez ama depo büyüdükçe `git clone` yavaşlar.

**Sunucu belleğinde geçici duran şeyler:** zamanlayıcı "yapıldı" kayıtları, yanlış-şifre sayaçları,
kısa süreli önbellekler, yükleme tamponları. Yeniden başlatmada hepsi kaybolur; sistem bundan
zarar görmez (iş akışları kendini korur).

---

## 5. Ortam değişkenleri ve sırlar (yalnızca adlar — değerler asla yazılmaz)

### Fly tarafında (kodun beklediği; hangilerinin gerçekten tanımlı olduğu doğrulanmadı)
`fly secrets list -a gurtechs-ajan-ofisi` yalnızca **adları** gösterir, değerleri göstermez.

| Ad | Ne için |
|---|---|
| `GITHUB_TOKEN` | Depoyu okuma/yazma ve iş akışı tetikleme |
| `PANEL_SIFRE` | Panel şifresi |
| `VAPID_PUBLIC_KEY` / `VAPID_PRIVATE_KEY` / `VAPID_KONU` | Web push kimliği |
| `BILDIRIM_SIRRI` | Abonelik dosyasının şifrelenmesi |
| `GH_REPO`, `GH_API` | Depo adı / API adresi (varsayılanları var) |
| `BILDIRIM_KURU` | Yalnızca test: bildirimi gerçekten göndermek yerine kaydeder (canlıda tanımlı olmamalı) |
| `ZAMANLAYICI` | `kapali` yazılırsa zamanlayıcı durur |
| `ZAM_ZAMAN` | Yalnızca test: sahte saat (canlıda tanımlı olmamalı) |
| `PORT` | 3000 |

### GitHub Secrets tarafında (iş akışlarından okunan adlar; bunlar Fly'da değil, GitHub'da durur)
`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_TTS_API_KEY`,
`IG_ACCESS_TOKEN`, `IG_ISTATISTIK_TOKEN`, `IG_YORUM_TOKEN`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`,
`YT_REFRESH_TOKEN`, `YT_OKU_REFRESH_TOKEN`, `THINGIVERSE_TOKEN`, `BILDIRIM_SIRRI`,
`FLY_API_TOKEN`.

> Kural: Anahtar/şifre sohbete yapıştırılmaz; yalnızca GitHub Secrets (ya da `fly secrets set`)
> ile girilir.

---

## 6. Kapasite ve kullanım durumu

### 6.1 Kaynaklar
- **1 paylaşımlı vCPU, 512 MB RAM.** Küçük bir makinedir; bu iş için bilinçli seçilmiştir
  çünkü ağır iş (yapay zekâ, video üretimi) GitHub Actions'ta yapılır.
- Sunucu işi esasen "bekle ve yönlendir"dir: dakikada bir saat kontrolü + ara sıra gelen
  panel istekleri. Normal yükte CPU ve RAM çok düşük kullanılır **(tahmin — ölçülmedi)**.

### 6.2 Gerçek darboğazlar
1. **Bellek:** Yükleme tamponları RAM'de durur. Aynı anda birkaç büyük yükleme
   (30 MB video + 25 MB STL gibi) 512 MB'ı zorlayabilir.
2. **GitHub API sınırları:** Asıl pratik sınır budur (saatlik istek kotası, dosya yazma çakışmaları).
3. **Tek süreç:** Her şey tek Node.js sürecinde döner; süreç çökerse sistem yeniden başlar
   (zamanlayıcı kayıtları sıfırlanır).

### 6.3 ⚠️ Olası çift makine (doğrulanmadı — kontrol edilmeli)
`otomatik-yayin` iş akışı çalışmalarının **~30 saniye arayla çiftler hâlinde** başladığını
gördüm. Bunun en olası açıklaması **iki Fly makinesinin** aynı anda çalışması ve ikisinin de
zamanlayıcıyı çalıştırmasıdır (zamanlayıcı kayıtları bellekte olduğundan makineler birbirini
bilmez).

Kontrol:
```bash
fly machine list -a gurtechs-ajan-ofisi
fly scale show -a gurtechs-ajan-ofisi
```
Eğer 2 makine görünüyorsa ve amaç tek ise:
```bash
fly scale count 1 -a gurtechs-ajan-ofisi
```
Sonuç: hem **çift tetikleme** (çift iş akışı = olası çift harcama) durur, hem de **fatura yarıya** iner.

### 6.4 Maliyet (tahmin)
Fly fiyatları sürüme göre değişiyor; resmî sayfayı doğrulamadan kesin rakam verilemez:
- [Fly.io Resource Pricing](https://fly.io/docs/about/pricing/)
- [2026 Pricing Update](https://fly.io/pricing-update/)

Arama sonuçlarına göre `shared-cpu-1x` + 512 MB için **aylık kabaca 3–4 USD / makine**
(**tahmin**: 2026 fiyatlarıyla 256 MB için ~2,19 USD, ek RAM GB başına ~6 USD → 512 MB ≈ 3,7 USD;
eski fiyat listesinde ≈ 3,2 USD). Çift makine varsa bunun iki katı. Gerçek fatura için:
Fly panelinde **Billing** sayfasına bak.

Not: Asıl para harcayan yer **Fly değil, OpenAI** (video/ses/görsel üretimi). Fly sabit ve küçük bir
gider kalemidir.

---

## 7. Canlı durumu nasıl öğrenirim?

**En kolay (komut gerekmez):** GitHub → Actions → **"Ajan Ofisi'ni Fly'a yükle"** →
*Run workflow* → `onay` boş bırak. Bu yalnızca `flyctl status` çalıştırır, hiçbir şeyi değiştirmez.

**Kendi bilgisayarında** (`flyctl` kurulu ve giriş yapılmışsa):

```bash
fly apps list
```
```bash
fly status -a gurtechs-ajan-ofisi
```
```bash
fly machine list -a gurtechs-ajan-ofisi
```
```bash
fly scale show -a gurtechs-ajan-ofisi
```
```bash
fly volumes list -a gurtechs-ajan-ofisi
```
```bash
fly secrets list -a gurtechs-ajan-ofisi
```
```bash
fly logs -a gurtechs-ajan-ofisi
```
```bash
fly dashboard -a gurtechs-ajan-ofisi
```

Hızlı sağlık testi (tarayıcıdan): `https://gurtechs-ajan-ofisi.fly.dev/api/ping`
(adres, uygulama adından türetilmiştir — **doğrulanmadı**). `/api/ping` şifresizdir ve `{ok, hazir, bildirim, oturum…}` döner; `hazir:true` ise sunucuda GitHub token'ı ve panel şifresi tanımlı demektir.

---

## 8. Başka işlerde bu sunucuyu kullanmak istersen

- **Bu uygulamaya başka kod yükleme.** `flyctl deploy` imajı tamamen değiştirir; panel ve
  zamanlayıcı ölür. Başka bir proje için **ayrı bir Fly uygulaması** aç (aşağıdaki not).
- **Boş kapasite sınırlı:** 512 MB'ın büyük kısmı boş olsa da makine zaten her dakika zamanlayıcı
  çalıştırıyor; ağır iş (video işleme, model çalıştırma) buraya uygun değildir.
- **Kalıcı depolama yok:** Veri saklaması gereken bir iş için Fly Volume eklemek ya da veriyi
  GitHub/harici veritabanında tutmak gerekir.
- **Yeni küçük proje için öneri:** ayrı uygulama, aynı bölge (`ams`), `shared-cpu-1x`,
  gerekirse `auto_stop_machines = "stop"` ile (kullanılmadığı zaman durur → neredeyse ücretsiz).
- Başka bir projeden bu panelin API'sini çağırmak mümkündür (korumalı rotalar `X-Sifre` ister),
  fakat şifreyi başka projeye gömmek riskli olduğundan önerilmez.

---

## 9. Bilinen eksikler / yapılacaklar

- [ ] Makine sayısını doğrula (6.3) — gerekirse tek makineye indir.
- [ ] Fly **Billing** sayfasından gerçek aylık gideri not et.
- [ ] Panelde son değişiklikler (harcama durdurma bandı, biçim seçici, model yükleme, oturum çerezi)
  için "Ajan Ofisi'ni Fly'a yükle" iş akışını `onay=EVET` ile çalıştır — yapılmadıysa canlı panel
  eski sürümdedir.
- [ ] İsteğe bağlı: sağlık denetimi (`[[http_service.checks]]` ile `/api/ping`) ve kullanım metriği
  eklenebilir; şu an `fly.toml`'da sağlık kontrolü tanımlı değil.
