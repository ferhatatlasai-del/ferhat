# Ajan Ofisi sunucusu (Fly.io)

Kalıp Takip uygulamasından **tamamen ayrı** bir Fly uygulaması: `gurtechs-ajan-ofisi`.
Ofis sayfasını sunar ve GitHub'daki içerik ajanını (`icerik-direktif.yml`) çalıştırıp durumunu okur.

## Güvenlik
- GitHub anahtarı ve ofis şifresi **yalnızca Fly gizli anahtarı** olarak durur, depoda yoktur.
- Yanlış şifreye hız sınırı vardır; saatte en fazla 12 direktif kabul edilir.
- Ajan yalnızca **taslak yazar**. Yayın hâlâ ayrı iş akışlarında ve onay (EVET) ister.
- Müşteri verisi, Kalıp Takip diski ya da anahtarları bu uygulamaya hiçbir zaman bağlanmaz.

## Kurulum (bir kez, kendi bilgisayarında)
1. `fly apps create gurtechs-ajan-ofisi` (ad alınmışsa farklı bir ad seç; `fly.toml` ve `.github/workflows/fly-yukle.yml` içindeki adı da değiştir)
2. `fly tokens create deploy -a gurtechs-ajan-ofisi` çıktısını GitHub > Settings > Secrets > Actions içine **FLY_API_TOKEN** olarak yaz.
3. GitHub'da yalnızca bu depoya erişen, **Actions: Read and write** ve **Contents: Read** izinli bir "fine-grained" anahtar üret.
4. `fly secrets set -a gurtechs-ajan-ofisi GITHUB_TOKEN=... PANEL_SIFRE=...` (komutu klavyeyle kendin yaz; değerleri kimseyle paylaşma).
5. GitHub > Actions > "Ajan Ofisi'ni Fly'a yükle" > onay kutusuna `EVET`.

Her komutta `-a gurtechs-ajan-ofisi` yaz; yanlış uygulamaya dokunma.

## Panelden video yayınlama
- Panelde "Video yayınla" kartı: MP4 seç (en fazla 30 MB), önizle, yükle, başlık ve açıklama yaz, onay kutusundan sonra yayınla.
- Sunucu videoyu ve metinleri depoya kaydeder (`videolar/yukleme_*.mp4`, `yayin/yukleme_*_instagram.txt`, `_youtube.txt`) ve mevcut `yayinla.yml` ile `youtube-yukle.yml` iş akışlarını `onay=EVET` ile çalıştırır.
- Açıklamaya "Doktor Filament yapay zekâ ile üretilmiş bir karakterdir." satırı kodla eklenir, YouTube için #Shorts da.
- Saatte en fazla 6 yayın. Onay verilmeden hiçbir şey yayınlanmaz.
- **GitHub anahtarında `Contents: Read and write` izni gerekir** (videoyu depoya kaydetmek için). Anahtar yalnızca bu depoya erişir.
- Not: Depo herkese açıksa yüklenen video, yayınlanmadan önce de depoda görünür.

## Canlı ajan durumu
Panel, `/api/ajanlar` uç noktasından her ajanın iş akışının son GitHub çalışmasını okur (60 sn önbellek, şifre gerekmez, yalnızca herkese açık çalışma bilgisi). Yeşil: son 36 saatte (trend için 4 gün) başarılı çalıştı. Mavi: elle tetiklenir ya da uzun süredir çalışmadı. Kırmızı: son çalışma başarısız.

## İçerik zinciri
"İçerik üret" (paneldeki Zincir kartı ya da İçerik ajanı kartı) `zincir.yml` iş akışını çalıştırır:
1. **Trend kontrolü:** trend araştırması 3 günden eskiyse `ajan/trend.py` yeniden çalışır.
2. **İçerik ajanı:** 5 aday fikir, geçmişe benzemeyeni ve en gerçekçisini seçer, senaryoyu yazar, öz eleştiri yapar.
3. **Video paketi:** `ajan/paket.py` senaryoyu video aracına yapıştırmaya hazır pakete çevirir (klip 8 sn'yi aşıyor mu, konuşma sığıyor mu).
4. **Kaydet:** her içerik için `zincir/<kimlik>.json` kaydı (kimlik `c...`; panelden bağımsız yüklenen videolar `y...`).

Panel, çalışma adımlarını `/api/durum` ile GitHub'dan okur ve animasyonu gerçek adımlara göre oynatır. Video yüklerken içerik seçilirse video o kayda bağlanır; yayınlar bağlantı ve medya kimliğiyle deftere (`yayinlar`) yazılır. Aşama sırası: fikir, senaryo, video, yayın, ölçüm, öğrenme (ölçüm ve öğrenme sonraki adım).

## Hikaye ajanı ve bildirimler
- `hikaye/ayar.json` (zamanlama, başlangıçta **duraklatılmış**), `hikaye/kuyruk/*.json`, `hikaye/gorseller/*.jpg`.
- `hikaye-yayinla.yml` yarım saatte bir çalışır, :05 ve :35 (GitHub geciktirebilir); `ajan/hikaye.py` slot hesabını yapar. Çift yayını önlemek için önce "yayınlanıyor" işaretini depoya yazar, yazamazsa yayınlamaz. Ardışık 3 hatada kendini duraklatır.
- Fotoğrafı panelde kuyruğa koymak yayın onayı sayılır. Panel fotoğrafı telefonda 1080x1920 JPEG'e küçültür.
- `nobetci.yml` günlük Instagram, YouTube, OpenAI anahtarlarını ve ofis sunucusunu denetler, sonucu `hikaye/saglik.json`'a yazar, yeni sorunda bildirim gönderir.

### Web push kurulumu (bir kez)
1. VAPID anahtarı üret (kendi bilgisayarında, `C:\AjanOfisi` gibi ayrı bir klasörde): `npx web-push generate-vapid-keys`
2. Bir de uzun rastgele bir `BILDIRIM_SIRRI` düşün (en az 24 karakter).
3. `fly secrets set -a gurtechs-ajan-ofisi VAPID_PUBLIC_KEY=... VAPID_PRIVATE_KEY=... BILDIRIM_SIRRI=...`
4. GitHub > Settings > Secrets > Actions: aynı `BILDIRIM_SIRRI` değerini ekle.
5. Sunucuyu yeniden yükle (fly-yukle.yml). Panelde Hikaye ajanı > Bildirimler > "Bildirimleri aç" (Android Chrome).
Abonelikler `bildirim/abonelikler.enc` dosyasında, `BILDIRIM_SIRRI`'ndan türetilen anahtarla şifrelenmiş saklanır.

### Video hikayeleri
- Panelden MP4 (3-60 sn, en fazla 30 MB) kuyruğa eklenir. Yayından önce `ajan/hikaye.py` videoyu denetler: dikey 9:16, H.264, AAC (ya da sessiz) ise olduğu gibi yayınlanır; değilse 1080x1920 H.264/AAC'ye çevrilir (`<kimlik>_hazir.mp4`).
- 60 sn'den uzun ya da 3 sn'den kısa video "hata" olur (ajan duraklamaz; yalnızca anahtar/servis hataları duraklatma sayacına girer).
- Instagram videoyu işlerken bekler (en fazla ~6 dk). Dosya raw adresinde görünene kadar bekler.
- **Depo büyümesi:** her video depoya girer (ve dönüştürülmüşse bir kopya daha). Sık video hikayesi için depo hızla büyür; ileride medyayı ayrı bir depolamaya taşımak gerekebilir.

### Aynı videoyu birden fazla yere aynı anda yayınlama
"Video yayınla" kartında üç hedef işaretlenebilir: **Instagram Reels**, **YouTube Shorts**, **Instagram Hikaye**. Onaylayınca üçü birlikte başlar.
- Hikaye için kuyruğa aynı video dosyasını işaret eden bir kayıt açılır (dosya kopyalanmaz) ve `hikaye-yayinla.yml` o kimlikle (`kimlik` girdisi) hemen çalıştırılır; sıradaki başka bir hikayeyi yayınlamaz.
- Hikaye en fazla 60 sn olabilir; daha uzun videoda panel hikaye seçeneğini kapatır. Dikey 9:16 H.264 değilse hikaye için otomatik uyarlanır.
- Hikaye yazı almaz; yalnızca Reels ya da Shorts seçiliyse başlık ve açıklama istenir.
- Zincir defterinde her hedef ayrı girdi (`hedef`: instagram, youtube, hikaye) olarak bağlantı ve medya kimliğiyle kaydedilir.

### Yapay zekâ görsel üretimi (Kademe 2)
`ajan/hikaye_uret.py` (iş akışı: `hikaye-uret.yml`, günde bir kez ya da panelden "Şimdi üret"):
- OpenAI web aramasıyla Printables ve MakerWorld'de revaçtaki tasarımları bulur. Bağlantılar aramanın gerçekten döndürdüğü adreslerle doğrulanır.
- **Yalnızca lisansı açıkça CC0 ya da CC BY olanlar** kullanılır; NC, ND, SA, "Standard Digital File License" ve belirsiz lisanslar elenir. Başkasının fotoğrafı indirilmez; yalnızca ad, tasarımcı, lisans ve bağlantı alınır.
- Her tasarım için kendi sahnemizde (atölye tezgâhı) benzer, kopya olmayan temsili görsel üretir (hareketli mekanizma, yazı, logo yok).
- Yapay zekâ kendi çıktısını denetler (yazı, logo, bozuk anatomi, fiziksel olarak makul mü); 3 denemede geçemezse o tasarım atlanır.
- Görsele "Yapay zekâ görseli (temsili)" etiketi ve atıf (tasarım adı, tasarımcı, lisans, kaynak) işlenir.
- Kuyruğa `planli` (otomatik mod) ya da `onay_bekliyor` (onaylı mod) girer; yayını Hikaye ajanı yapar. Bildirim gelir; beğenmediğini panelden silersin.
- **Başlangıçta kapalıdır** (`hikaye/uretim.json`, `aktif: false`). Günlük ve aylık görsel sınırı (`hikaye/harcama.json` sayar) maliyeti üstten kapatır.
- Gerekli sır: `OPENAI_API_KEY` (diğer ajanlarla aynı). Sunucuyu yeniden yüklemek gerekir (panelde yeni bölüm için).

**Referans fotoğraf (Kademe 2.5):** Her tasarım için yalnızca o tasarım sayfasının paylaşım önizleme (og:image) fotoğrafı indirilir
(tek sayfa, tek görsel, açık bir bot adıyla; depoya yazılmaz, yalnızca bellekte tutulur) ve OpenAI görsel düzenleme servisiyle aynı nesne yeni sahnede
yeniden çizilir. Yapay zekâ üretilen görseli referansla karşılaştırıp sadakati denetler. Görselde "Tasarımcının fotoğrafından uyarlandı" ve atıf yazar.
Fotoğraf alınamazsa (site engellerse) "zorunlu" modda o tasarım atlanır; "tercih" modda metinden çizilir (daha az benzer).

### Thingiverse kaynağı ve geliştirilmiş Trend ajanı
- **Thingiverse (resmi servis):** `THINGIVERSE_TOKEN` gizli anahtarı tanımlıysa hikaye üreticisi Thingiverse'in popüler listesinden ve trend terimlerinden CC0/CC BY lisanslı tasarımları da aday yapar (lisans ve fotoğraf adresi sitenin kendi verisinden). Anahtar yoksa kaynak sessizce atlanır.
  Anahtar: thingiverse.com → Apps → Create an App → App Token; GitHub → Settings → Secrets and variables → Actions → New repository secret (`THINGIVERSE_TOKEN`).
- **Trend ajanı:** 10-12 öneri, en az 7 farklı kategori, mevsimsel konular, önceki araştırmayı tekrarlamama, Thingiverse popüler listesinden gerçek veri (anahtar varsa) ve her öneriye Thingiverse'ten 3 gerçek örnek tasarım. İçerik ajanı bu örnekleri esin olarak görür (kopyalamaz).
- Hikaye üreticisi Trend ajanının konularını ve İngilizce arama terimlerini kullanır; adayların yarısı trend konularına uyar.

### Zamanlayıcı (Fly sunucusunda)
GitHub'ın zamanlayıcısı çalışmaları atlayabildiği için sunucu tetikleri kendisi verir (Türkiye saati): 20 dakikada bir (:05, :25, :45) hikaye yayın kontrolü (08:05–22:45), günde üç kez (08:20, 13:20, 17:20) görsel üretimi, pazartesi/perşembe 06:30'da trend ajanı.
Sunucunun sürekli açık olması gerekir (`fly.toml`: `auto_stop_machines = "off"`, `min_machines_running = 1`). Durum: `/api/zamanlayici`. Kapatmak için `ZAMANLAYICI=kapali` ortam değişkeni.
GitHub'ın kendi zamanlayıcısı yedek olarak durur; çift tetik zararsızdır (yayın: ortak kilit + slot mantığı; üretim: turlar arası en az 3 saat).

### Akademi ajanı (V1)
Haftada bir (pazar 18:00 TR; sunucu zamanlayıcısı ve GitHub iş akışı) `ajan/akademi.py` çalışır:
- **Rapor (ücretsiz, yapay zekâsız):** hikaye üretimi, denetim sonuçları ve en sık sorunlar, elenen lisanslar, harcama, içerik zinciri ve trend özeti, iş akışı başarısızlıkları. `akademi/rapor-son.json` ve `akademi/rapor-<hafta>.md`.
- **Ders önerileri:** yapay zekâya yalnızca toplu sayılar gider (tasarım adı, trend konusu gibi internetten gelen metinler gitmez; haftada birkaç sent). En çok 3 öneri, her biri somut bir sayıya dayanmalı; talimat/URL içeren ya da kanıtsız öneriler elenir. `akademi/oneriler.json`.
- **Onay şart:** öneriler "onay bekliyor" olarak panelde (Akademi kartı) görünür. Yalnızca senin ONAYLADIĞIN dersler ajanların istemine eklenir (hikaye, trend, içerik); istediğin zaman "Kaldır"ırsın. Akademi ajanların kodunu ve ayarlarını değiştirmez.
- Hikaye üretici, öğrenebilmesi için `hikaye/olaylar.jsonl` dosyasına kısa olay kayıtları yazar (neden elendi, denetim sorunları).

### Shorts / Reels üretici
`ajan/kisa_video.py` (iş akışı `kisa-video.yml`, salı ve cuma 17:00 TR sunucu zamanlayıcısıyla ya da panelden "Şimdi bir taslak üret"):
- Hikaye ajanının zaten ürettiği, atıflı yapay zekâ görsellerinden 4 sahneli, müzikli (stil dönüşümlü), dikey 9:16 kısa video **taslağı** hazırlar. Yeni görsel üretmez (görsel maliyeti yok). Başlık, ekran kancası ve açıklama için yapay zekâya yalnızca temizlenmiş tasarım adları gider (birkaç sentten az); anahtar yoksa sabit şablon.
- Açıklamaya her tasarımın adı, tasarımcısı, lisansı ve bağlantısı (CC BY atfı) ile "yapay zekâ görseli" notu yazılır.
- **Hiçbir şeyi yayınlamaz.** Video `videolar/yukleme_<tarih>.mp4`, taslak `shorts/<kimlik>.json` (durum `onay_bekliyor`). Panelde (Shorts / Reels üretici kartı) videoyu izler, başlık ve açıklamayı düzenler, "YouTube Shorts + Reels olarak yayınla" dersin; mevcut yayın akışı (`/api/yayinla`) çalışır.
- Aynı anda en çok 3 onay bekleyen taslak tutulur; kullanılmamış hikaye görseli 3'ten azsa üretim beklemeye geçer. YouTube yükleme kotası: yükleme başına 1600 birim (günlük 10.000).

### Viral 3D video üretici (Türkçe, seslendirmeli, ~60 sn)
`ajan/viral_video.py` (iş akışı `viral-video.yml`; pazartesi, çarşamba, cumartesi 14:00 TR sunucu zamanlayıcısıyla ya da panelde Video sekmesi → "Şimdi viral video üret", isteğe bağlı konu yazılabilir). **Tamamen kodla** üretilir, harici video/ses hizmeti yoktur:
- **Senaryo:** önce `video/senaryolar/*.json` (elle yazılmış hazır senaryolar; ilki "Tablaya yapışma sorununa pratik çözümler"), sonra `video/konular.json` listesinden sıradaki konu için yapay zekâ (`OPENAI_API_KEY`) merak uyandıran bilgi senaryosu yazar. Doğruluk kuralları isteme yazılıdır (uydurma rakam/deneyim/marka yok, "genellikle/civarı"); senaryo 70-190 kelime, geçerli sahne tipleri, son sahne CTA olmadan kabul edilmez.
- **Seslendirme:** Google Cloud Text-to-Speech (`GOOGLE_TTS_API_KEY`, varsayılan ses `tr-TR-Wavenet-B`). SSML işaretleriyle kelime zamanları alınır; sahne süreleri konuşmaya göre belirlenir, alt yazı kelime kelime vurgulanır. PLA/PETG/ABS gibi kısaltmalar yalnızca sese uygun okunuşla verilir (alt yazıda özgün hali kalır).
- **3D animasyon:** `video/sahne.js` (three.js) 1080×1920, 30 fps kareleri Chromium ile çizer (`video/render.js`, kareler doğrudan ffmpeg'e akar). Sahne tipleri: `baski`, `temizlik`, `ilk_katman`, `sicaklik`, `hiz`, `yapistirici`, `sayi`, `karsilastir`, `ozet`, `cta`. Sahneler tek bir 3D dünyada yan yana durur; geçişlerde kamera uçar (FOV vurgusu, flaş). Gerçekçilik: 30° ürün çekimi kamerası, katman çizgili (kabartma) parlak PLA malzemesi, benekli PEI tabla, ayrıntılı sıcak uç (kanatlar, silikon çorap, fan kanalı, kablolar), arka planda T-yuvalı profilli yazıcı, motorlar, makara ve canlı LCD, temas gölgeleri, eriyik filament teli, yumuşak gölgeler, ortam yansıması, ACES ton eşleme, bloom, alan derinliği (tilt-shift) ve film greni. `baski` sahnesi vazo hâlinde gerçekçi kahraman sahneyi (`gercekci`) kullanır. Kare başına ~1,1 sn: 60 sn'lik video ~35-45 dk (iş akışı sınırı 120 dk). `render.js --paralel N` ayrı tarayıcılarla çizer ama yazılım çizicisi zaten tüm çekirdekleri kullandığından varsayılan 1'dir.
- **Ses tasarımı:** `ajan/ses_tasarim.py` müziği (Am-F-C-G pad, bas, vuruş, hi-hat, arpej + eko), 3D yazıcı atmosferini (step motor, fan), geçiş "whoosh" + darbe + yükselişi, vurgu "pop", çan, uyarı, tık ve sprey/silme seslerini numpy ile **sentezler**; konuşma varken müzik yan zincirle kısılır; çıktı −14 LUFS'a normalize edilir.
- **Taslak:** `videolar/yukleme_<tarih>.mp4` + `shorts/<kimlik>.json` (durum `onay_bekliyor`, `tur: "viral"`). **Yayınlamaz**; panelden onaylanınca mevcut YouTube/Instagram akışı yayınlar. Açıklamaya "seslendirme yapay zekâ ile üretilmiştir" notu eklenir.
- **İlerleme göstergesi:** Video sekmesindeki "3D animasyonlu viral video" bölümünün altındaki kutu, iş akışının durumunu gösterir (sırada / aşama + yüzde + tahmini kalan süre / hazır / hata) ve sayfa kapanıp açılsa da kalır; çünkü sunucu durumu GitHub'dan okur. İş akışı aşamaları `POST /api/viral-ilerleme` (BILDIRIM_SIRRI ile) bildirir. Çalışırken 15 sn'de bir, bittikten sonra 2 dk'da bir yoklanır; bitince taslak listesi kendiliğinden tazelenir.
- **Hikaye olarak paylaş:** Video sekmesinde her taslakta (yayınlanmış olanlarda da) "Instagram hikayesi olarak paylaş" düğmesi vardır (iki tıklama; video en çok 60 sn). Hikaye kuyruğuna videoyu işaret eden bir kayıt açar (dosya kopyalanmaz) ve hemen yayınlar; taslağa `hikaye_tarihi` yazılır. Yayın gerçekte Instagram'da başarısız olduysa (ör. Meta engeli) "Instagram'a çıkmadı, tekrar dene" düğmesi o platformu taslakta yeniden açar.
- Ayarlar `shorts/viral_ayar.json` (isteğe bağlı: `aktif`, `en_cok_bekleyen`, `ses`, `konusma_hizi`, `perde`). Kullanılan konular `shorts/viral_kullanilan.json`. Üretim runner'da ~35-45 dk sürer.
- **Gerekli anahtar (ikisinden biri):** GitHub Secrets → `GEMINI_API_KEY` (aistudio.google.com/apikey, **kart gerekmez**; Gemini TTS, ses `Orus`, kelime zamanları konuşmadaki duraklamalardan çıkarılır, tüm anlatı TEK istekle seslendirilir ve sahnelere duraklamalardan bölünür; ücretsiz katmanın günlük istek sınırı düşüktür, dakika sınırında otomatik yeniden dener, günlük kota dolduysa beklemeden net bir hata verir) ya da `GOOGLE_TTS_API_KEY` (Google Cloud Console → Text-to-Speech API'yi etkinleştir → Kimlik bilgileri → API anahtarı; anahtarı "Cloud Text-to-Speech API" ile kısıtla). Yoksa üretim açık hata mesajıyla durur.
- Yerel deneme: `node` + Chromium (`CHROME_YOLU`), `python3 ajan/viral_video.py --senaryo video/senaryolar/tablaya-yapisma.json --sessiz --olcek 0.5 --cikti onizleme.mp4`.

### Panel düzeni (sekmeler)
Panel yedi sekmeye ayrıldı; alttaki rozetler o sekmede bekleyen karar/uyarı sayısını gösterir.
- **Ofis** (açılış): 3 boyutlu ofis, ajan seçimi, üstte "yapılacaklar" şeridi. Ofis yalnızca bu sekmede görünür ve çizilir; diğer sekmelerde durur.
- **Özet**: bugünkü yayın/üretim kartları, "Yapılacaklar" listesi (tıklayınca ilgili sekmeye gider), hikaye yayını ve sistem durumu, ajan listesi.
- **Hikaye**: ajan durumu, kuyruk (onayla/reddet/sil), kendi fotoğraf ve videonu ekleme.
- **Video**: Shorts / Reels üretici taslakları ve elle video yayınlama.
- **İçerik**: zincir ("İçerik üret") ve trend fikirleri.
- **Akademi**: haftalık rapor ve ders önerileri.
- **Sistem**: hikaye zamanlaması, yapay zekâ üretim ayarları, bildirimler, servis sağlığı, zamanlayıcı.
Adres sonundaki `#hikaye`, `#video` gibi bağlantılar doğrudan sekmeyi açar. Ofis şifresi gerektiren işlemde üstte tek bir şifre çubuğu açılır.

### Ofiste video üretme ve yayınlama (YouTube ve Instagram)
- **Serbest kamera:** sürükle = sınırsız dönüş (7-86° yükseklik), iki parmak = yakınlaştır ve kaydır, sağ tuş / Shift+sürükle = kaydır, "Tüm ofis" = sıfırla.
- **Tam ekran:** "⤢ Tam ekran" düğmesi; telefonu yatay çevirince ofis otomatik tam ekran olur (✕ Küçült ile çıkılır).
- **YouTube ya da Instagram kişisine dokun:** başının altında menü açılır. "Video üret" (Shorts/Reels taslağı hazırlatır) → taslak hazır olunca önizleme ve **"Onayla ve yayınla"** → duvardaki televizyon açılıp logoyu gösterir, yükleme bitince kişi masasından kalkıp televizyona bakarak alkışlar ("Yayında! 🎉").
- Aynı taslak iki platform için de kullanılabilir (`shorts/<id>.json` içinde `yayinlanan` listesi); yalnızca onayladığın platforma gider. Hiçbir şey onaysız yayınlanmaz.

### Ofiste her ajanın kendi menüsü ve Hikaye ajanının telefonu

Paneldeki düğmelerin hepsi ofiste ilgili ajanın avatarına tıklayınca da çıkar:

| Avatar | Menü |
|---|---|
| Hikaye | Hikaye üret ve sıraya koy · Sıradakini şimdi yayınla · Kuyruğu aç |
| Trend | Trend araştır (`/api/trend-calistir`, saatte en fazla 3) · Trend fikirlerini gör |
| İçerik | Reels senaryosu üret · Carousel üret · Direktifle üret |
| Dr. Filament | Akademiyi çalıştır · Dersleri gör |
| YouTube / Instagram | Short/Reel üret, onayla, yayınla |

Hikaye ajanı hikaye üretirken telefonuna bakar; telefonunun üstünde Instagram benzeri bir balon çıkar:
üretilirken "Hikaye hazırlanıyor…", kuyruğa girince "Hikaye üretildi", yayınlanınca "Instagram'da paylaşıldı".

### İstatistikçi ajan: günde 5 izlenme raporu

Her gün Türkiye saatiyle 09, 12, 15, 18 ve 21'de (sunucu zamanlayıcısı `istatistik-rapor.yml` iş akışını tetikler) İstatistikçi ajan tüm paylaşımların izlenmesini toplar ve telefona kısa bir bildirim gönderir:
`Toplam 905 (+86) · Reels 410 · Short 220 · Hikaye 95 (4 bugün) · Takipçi 420 · En iyi Reels: ...`

- **Kaynaklar:** Instagram Reels/video/gönderiler (izlenme, erişim, beğeni, yorum), yayınlanmış hikayeler (kuyruktaki `medya_kimligi` ile), YouTube Shorts ve videolar (izlenme, beğeni, yorum). Yalnızca okur, hiçbir şey yayınlamaz.
- **Hikaye:** Instagram hikaye değerlerini yalnızca yayındayken (yaklaşık 24 saat) verir; bu yüzden her çalışmada okunur ve en yüksek değer `istatistik/hikayeler.json` içinde saklanır.
- **Çıktılar:** `istatistik/son.json` (panel okur), `istatistik/gecmis.jsonl` (artış ve grafik), `istatistik/ayar.json` (`aktif`, `artis_yoksa_atla`).
- **Panel:** Özet sekmesinde "İzlenme raporu" kartı (toplam, Reels, Short, Hikaye, takipçi, grafik, en çok izlenenler, tüm paylaşımlar; duraklat ve "artış yoksa bildirim atla" düğmeleri). Ofiste İstatistik avatarına dokununca: rapor hazırla, raporları gör, günlük raporları duraklat/aç.
- **İzinler:** Instagram izlenmesi için Meta uygulamasında insights izni, YouTube için okuma izni gerekir. Yoksa ilgili kısım "?" görünür, bildirimin sonunda "izin yok" yazar ve rapor kalan verilerle yine çıkar.
- **Elle:** `POST /api/istatistik-calistir` (saatte en fazla 4); elle başlatma duraklatma ve "artış yoksa atla" kurallarını yok sayar. Bildirim gerçek gönderim için `OFIS_ADRES` ve `BILDIRIM_SIRRI` kullanır.

### Ofis müziği

Ofis tam ekran olunca (düğmeyle ya da telefonu yan çevirince otomatik) hafif bir arka plan müziği çalar; tam ekrandan çıkınca, sayfa arka plana geçince ya da 🎵 düğmesiyle kapatınca durur. Tercih tarayıcıda hatırlanır.
Müzik dosya değil, tarayıcıda WebAudio ile üretilir (yumuşak elektrik piyano akorları, bas, fırça ritmi; 76 BPM, iki akor dizisi dönüşümlü): telif sorunu ve ek yükleme yoktur. Ses seviyesi bilerek düşüktür (yaklaşık −30 dBFS); telefonun kendi ses düğmesiyle ayarlanır.
Telefon yan çevrilince tarayıcı sayfada daha önce hiç dokunuş görmediyse sesi başlatmaz; bu durumda "ekrana bir kez dokun" uyarısı çıkar.

### Günlük hikaye sayısı neden ayarın altında kalabilir? (düzeltildi)
Her kontrol en çok bir hikaye yayınlar. Eskiden kontrol saat başıydı ve iki hikaye arası alt sınır 60 dk'ydı; yayın birkaç dakika gecikmeyle çıktığı için bir sonraki saat başında "60 dk dolmadı" denip atlanıyor, günde 12 ayarında 7-9 hikaye çıkıyordu. Artık kontrol yarım saatte bir yapılır ve alt sınır, slot aralığının %40'ını aşamaz (12 hikaye 10:00-20:00 için 20 dk). Simülasyonda 4, 6, 10 ve 12 ayarlarının hepsi tam sayıya ulaşır.

### YouTube Short olması ve çift paylaşım (düzeltildi)
- **Short:** YouTube bir videoyu yalnızca kare ya da dikey (9:16) ve en çok 3 dk ise Short sayar; açıklamadaki `#Shorts` tek başına yetmez. Panelden dışarıdan yüklenen yatay video (ör. 640x480) normal video olarak çıkıyordu. `youtube_yukle.py` artık yatay videoyu, içindeki siyah şeritleri kırparak, bulanık arka planlı 1080x1920 dikey videoya çevirip öyle yükler. Zaten dikey/kare video olduğu gibi gider; 3 dk'dan uzun video çevrilmez (uyarı yazılır). İş akışı ffmpeg'i gerektiğinde kurar.
- **Çift paylaşım:** Aynı video içerik olarak (dosya adı farklı olsa bile) 24 saat içinde aynı platforma gönderildiyse sunucu "zaten gönderilmiş" der; panel "Yine de tekrar yayınlansın mı?" diye sorar, onaylarsan gönderir. Kayıt sunucu belleğinde tutulur (yeniden başlatınca sıfırlanır).

### Biten hikaye kayıtlarının otomatik temizlenmesi
Yayınlanıp biten (yayında, reddedildi, hata) hikayelerden `saklama_gun` (varsayılan 3, `hikaye/ayar.json`) günden eski olanlar, her yayın kontrolünde eskiden yeniye silinir: kayıt dosyası ve `hikaye/gorseller/` altındaki görsel/video. Depo şişmesin diye (günde 12 hikaye ≈ 18 MB). Planlı, onay bekleyen ve yayınlanan kayıtlara, ayrıca `videolar/` klasöründeki ortak dosyalara dokunulmaz.
Silinen her kaydın kısa özeti `hikaye/arsiv.jsonl` dosyasına yazılır; Akademi'nin haftalık sayıları bunu da okur, yani silme istatistiği bozmaz. İstatistikçi hikaye izlenmelerini `istatistik/hikayeler.json` içinde ayrıca saklar. `saklama_gun` 0 yapılırsa temizleme kapanır. Kullanılmış tasarım listesi (`hikaye/kullanilan.json`) silinmez, aynı tasarım yeniden üretilmez.

### Günde 20 hikaye: 08:00-22:00 programı (üretimden yayına)
- **Yayın:** `hikaye/ayar.json` → günde 20 hikaye, 08:00-22:00, en az 30 dk aralık. Sunucu zamanlayıcısı 08:05-22:45 arası **20 dakikada bir** kontrol eder (her kontrol en çok bir hikaye yayınlar; GitHub cron `5,25,45 5-19 * * *` yedek). Simülasyon (200 gün, rastgele 0-7 dk gecikme, %5 kaçan kontrol): her gün 20 hikaye; yarım saatlik kontrolde günlerin ~%1,5'inde 19 kalıyordu.
- **Üretim:** `hikaye/uretim.json` → tur başına en çok 12 görsel, günde üç tur (08:20, 13:20, 17:20; iki tur arası en az 3 saat, `harcama.json` → `son_tur`), kuyruk hedefi 26, günlük görsel sınırı 40, aylık 1000. Denetimden geçemeyen görseller de sayıldığı için 20 hikaye için günde ~30-35 görsel üretilir.
- Panel sınırları: günlük hikaye 1-24, aylık görsel 1-1200, kuyruk hedefi 1-40.

### Hikaye müzikleri: 12 dinlendirici stil
`ajan/hikaye_muzik.py` müziği artık numpy ile sentezler (telifsiz, örnek dosya yok): keçe piyano, kalimba, Rhodes, müzik kutusu, naylon gitar, marimba, celesta, vibrafon, flüt, arp, yaylılar ve pad tınıları; yağmur, okyanus, rüzgâr, uzak kuş ve plak cızırtısı dokuları; yumuşak lo-fi/fırça ritimleri. Her hikaye sıradaki stili alır ve ayrıca 7 akor dizisi, 12 ton, ±%6 tempo ve melodi tohumu değişir; art arda aynı müzik çıkmaz. Ses −16 LUFS'a normalize edilir. Kullanan iş akışlarına numpy kurulumu eklendi (`hikaye-uret`, `kisa-video`, `printables-teshis`).

### Kopma sonrası kurtarma (panel → Sistem → Servis sağlığı)
- **Nöbetçi** artık günde 4 kez (TR 08, 12, 16, 20; sunucu zamanlayıcısı) çalışır. Meta'nın "API access blocked" (#200 / 5258005) engelini adıyla tanır ("anahtar bozuk değil, genelde birkaç saat içinde kalkar") ve yeni bir **Hikaye ajanı** satırı ajan ardışık hatalar yüzünden durduysa kırmızı gösterir.
- **Kurtarma düğmeleri:** "Şimdi denetle" (Nöbetçi'yi hemen çalıştırır), "Hikaye ajanını devam ettir", "Hatalı hikayeleri sıraya geri al" (altyapı/anahtar hatasıyla `hata` olanları `planli`ya alır, eski hata notlarını temizler; uzun/bozuk video gibi içerik hataları bırakılır), "Engel kalkınca otomatik devam" (açıkken Nöbetçi Instagram'ın yeniden çalıştığını görünce ajanı kendisi başlatır; varsayılan açık). Özet → Yapılacaklar'da ajan hata ile durduysa uyarı çıkar.
- Uç noktalar: `POST /api/nobetci-calistir` (saatte 6), `POST /api/hikaye-kurtar` `{islem: devam | geri_al | otomatik, deger}`.

### Viral video: "geri sayım listesi" biçimi (varsayılan)
Örnek alınan tasarım dili: üstte liste başlığı ve "N … 1" sıra göstergesi (o anki madde altın renkte), her maddede konuya özel **gerçekçi yapay zekâ görseli** üzerinde yavaş kamera hareketi, nesneyi gösteren **iğne + zemin halkası** (konumu görselden yapay zekâ ile bulunur), altta **sayaçlı bilgi kartı** (büyük sıra numarası, ad, kısa açıklama, ölçü adı, 0'dan yükselen değer, en yükseğe göre oran çubuğu), kartın üstünde **kelime kelime aydınlanan alt yazı**, maddeler arası yakınlaşma + bulanıklık geçişi.
- Senaryo: `video/liste_konulari.json` (20 konu) → yapay zekâ `LISTE_ISTEMI` ile 4-8 maddelik liste yazar; tüm maddeler aynı ölçüyü kullanır (ör. ısı dayanımı °C), değerler "tipik" ve "≈" ile, emin değilse değer yok. `liste_dogrula` biçimi denetler.
- Görseller: bölüm başına bir görsel (`hikaye_uret.gorsel_uret`, 1024×1536, kalite `shorts/viral_ayar.json` → `gorsel_kalitesi`, varsayılan medium); video başına ~7 görsel.
- Çizim: `video/liste.html` + `liste.js` (2D tuval) — 3D'den çok daha hızlı (60 sn video birkaç dakika). Müzik her videoda konuya göre farklı akor dizisi, ton ve tempo (`ses_tasarim.muzik_ayarla`).
- Biçim seçimi: `viral_ayar.json` → `bicim` ("liste" varsayılan, "3d" eski 3D sahneler); iş akışı girişi `bicim`; komut satırı `--bicim`. Test: `--gorsel-dizin` ile hazır görseller.

### Ses zamanlaması düzeltmesi (efekt konuşmayı kesmesin)
- Sahne süreleri artık konuşmanın **gerçek bitişine** (sesten ölçülen son kelime sonu) göre belirlenir; sahne sınırı son kelimeden 0,5 sn sonradır (`plan.sahneler[].ses_son`). Geçiş "whoosh" ve "yükseliş" efektleri bu aralıkta (konuşma bittikten sonra) çalar; yükselişin süresi aralığa göre kısalır. Eskiden yükseliş sahne sınırından 1,75 sn önce başlayıp son kelimelerin üstüne biniyordu.
- Konuşma sırasında müzik %50 (eskiden %62) kısılır ve konuşma bitince 0,75 sn'de (eskiden 0,38) geri gelir; pop/tık/çan efektleri de konuşma sırasında yarı derinlikte kısılır. Sahne sonlarındaki ani ses düşüşü ~12 dB'den ~2-4 dB'ye indi. Videonun son kelimesinden sonra müziğe 2,4 sn kuyruk bırakılır (konuşma bitmeden sönmez).

### Ses düzeltmesi 2 ve çift üretim (düzeltildi)
- **"Son söz bölünüyor":** Gemini tüm anlatıyı tek seferde seslendirir ve sahnelere bölünürdü; sahneler arasındaki doğal boşluk kısa olduğunda (0,1-0,3 sn) kesim tahmini kaydığı için 7 sınırdan 2-3'ü kelimenin ortasına düşüyordu. Artık kesim tahmini sınırın çevresindeki **en sessiz noktadan** yapılır (`sessiz_kesim`; sahte sesle ölçüm: eski 3/2/0 hatalı kesim → yeni 0/0/0). Konuşma sonu daha hassas ölçülür (−34 dB eşik + 0,12 sn pay) ve son kelimenin bitişi dilimin sessiz kuyruğu değil gerçek konuşma sonudur.
- **Efektler:** efekt olayları konuşma zamanlarına göre süzülür (`ses_tasarim.olaylar_uret`): konuşma aralığında başlayacak efekt en yakın boşluğa (±0,7 sn) kaydırılır, sayaç tıkları düşer, geçiş efektlerinin başlangıcı da son kelimeden sonradır. Sonraki sahnenin konuşması sınırdan 0,25 sn sonra başlar (geçiş zirvesi konuşmaya binmez).
- **Aynı konudan iki video:** (1) Fly yeniden başlayınca sunucunun bellekteki "bugün tetiklendi" kaydı sıfırlanıp zamanlayıcı aynı gün viral videoyu yeniden tetikliyordu; şimdi önce GitHub'daki son çalışmaya bakılır (çalışıyorsa ya da bugün başladıysa tetiklenmez) ve ajan da zamanlanmış çalışmada "bugün zaten üretildi" ise bekler. (2) Elle düğmeye iki kez/zamanlayıcıyla aynı anda basılırsa ikinci çalışma, tetiklendiği andaki eski kayıtla başlayıp ilkinin seçtiği konuyu görmüyordu; iş akışı artık dalın güncel ucunu çeker (`checkout ref`) ve panel, bir video üretilirken yenisini başlatmaz (409).
- Taslak JSON'una `zamanlama` (sahne başı/sonu ve konuşma sonu) eklenir.


## Başarı hafızası (içerik ajanı izlenmelerden öğrenir)

`ajan/basari.py`, istatistikçinin raporundan (`istatistik/son.json`) Instagram ve YouTube'da **en çok izlenen** içerikleri çıkarır (kanal tanıtımı gibi konu olmayanlar hariç; iki platformda da tutanlar öne geçer).
Viral video üreticisi (`ajan/viral_video.py`) bunu iki yerde kullanır:

- **Örnek başlıklar:** senaryo komutuna "geçmiş performans" bloğu eklenir; yapay zekâ ortak kalıbı (günlük sorun + pratik çözüm, kanca, tempo) örnek alır ama başlıkları/cümleleri kopyalamaz.
- **Konu seçimi:** her 4 videonun **3'ü** en çok izlenenlerin kalıbını izleyen, daha önce yapılmamış *türev konu*dur; her **4.'sü keşif**tir (konu listesinden yeni bir alan, komuta örnek eklenmez) — böylece kanal tek konuya sıkışmaz. Veri ya da yapay zekâ yoksa eski davranış (konu listesi sırası) sürer.
- Taslak JSON'una `secim` alanı yazılır (`turev` / `kesif` / `liste` / `elle`, türevse hangi başlıklardan ilham alındığı).
- Liste senaryosu komutuna iki kural eklendi: yalnızca sıradan masaüstü yazıcıyla basılabilen malzemeler, tüm maddelerde aynı ölçü/birim.

Kaldırılan kullanılmayan iş akışları: `gorsel.yml` (+`ajan/gorsel.py`) ve eski `shorts-uret.yml`. (`ajan/shorts_uret.py` yazı tipi bulma işlevi için duruyor; "Video paketi ajanı" = `zincir.yml`/`paket.py` kullanımda, durmalı.)

## Yorum ajanı (Instagram yorumlarına nazik yanıt, onay modunda)

`ajan/yorum_ajani.py` + `.github/workflows/yorum-ajani.yml` (sunucu 08–22 arası 30 dakikada bir tetikler; panelden "Şimdi tara" ile de çalışır).

- **Akış:** son gönderilerin yeni yorumlarını okur (kendi yorumlarımız ve zaten yanıtlanmışlar atlanır) → yapay zekâ her yorum için `yanit` ya da `atla` kararı verir ve gönderi metnini bağlam alarak 1-2 cümlelik nazik yanıt yazar → **onay modunda** yanıtlar panelde (Yorumlar bölümü) onay bekler; düzenleyip "Onayla ve gönder" dersin, gönderim birkaç dakika içinde yapılır.
- **Atlananlar:** hakaret/küfür, siyaset/din, spam ve bağlantılı yorumlar, sağlık-hukuk-finans, şikâyet/iade/kargo, çok özel sorun giderme soruları. Geçmiş bölümünde görünür.
- **Dürüstlük:** biri bot/yapay zekâ/gerçek kişi mi diye sorarsa yanıt, yapay zekâ asistanı olduğunu açıkça söyler (model söylemese bile kodda zorlanır). Yanıtlara link, @etiket, telefon konmaz; kişisel deneyim uydurulmaz.
- **Sınırlar:** günde en çok 30 (panelden 1-60), turda en çok 6 gönderim, gönderimler arası 20-60 sn rastgele bekleme, turda en çok 15 taslak.
- **Otomatik mod:** panelden (iki tıkla onay) açılır; yanıtlar onaysız gider. Önerilen: ilk hafta onay modu.
- **Anahtar:** sırayla `IG_YORUM_TOKEN`, `IG_ISTATISTIK_TOKEN`, `IG_ACCESS_TOKEN`. Yorum okuma/yanıtlama için anahtarın `instagram_business_manage_comments` izni olmalı (Meta uygulaması → Instagram → izinler; sonra anahtarı yeniden üret). İzin yoksa panelde kırmızı "Gönderilemedi: kod=10" görünür.
- **Veri:** `yorum/kuyruk.json` (son 250 kayıt) ve `yorum/ayar.json` — panel ve ajan aynı dosyaları sha kontrollü yazar.
- **YouTube yorumları:** henüz yok; yanıt yazmak için `youtube.force-ssl` kapsamlı yeni bir yenileme anahtarı gerekir.

**Yeniden yaz:** onay bekleyen ya da gönderilemeyen her yorum kartında "Yeniden yaz" düğmesi vardır; ajan o yanıtı güncel üslup kurallarıyla baştan yazar (birkaç dakika sürer, kart "Yeniden yazılıyor…" der, sonra yeniden onay bekler).


## Panel yeniden düzenlendi (5 bölüm, açık tema)

- **Ana ekran:** 3D ofis + "Onayını bekleyenler" listesi (dokununca ilgili bölüme gider) + hikâye ve sistem durumu.
- **Yayın:** hazır videolar (her biri için ayrı düğmeler: 📸 Instagram Reels, 📱 Instagram Hikâye, ▶️ YouTube Shorts; yayınlanan yeşil olur), yorum ajanı, hikâye kuyruğu, "Dışarıdan video yükle".
- **Üret:** "Video üret" (viral video), "Senaryo hazırla" (eski "Zincir"), trend fikirleri.
- **İstatistik:** izlenme raporu. **Ayarlar:** hikâye/görsel ayarları, bildirimler, Nöbetçi, zamanlayıcı, akademi.
- Panel her zaman açık temadır (telefonun koyu modunu izlemez). Eski bölüm adları (`#video`, `#sistem`…) yeni bölümlere yönlendirilir.
- **Temizlik:** yayınlanan videolar ve hikâye/yorum kayıtları 24 saat sonra panelden kalkar; sunucu her saat yayından 24 saat geçmiş (ve 1 saatten eski reddedilmiş) video taslaklarını ve `videolar/` dosyalarını depodan siler.
- Eski "Shorts üretici" (`kisa-video.yml`, `ajan/kisa_video.py`) kaldırıldı; ofisteki YouTube/Instagram masalarının "video üret" düğmesi artık viral video üretimini başlatır.

## Hikâye ayarları sadeleşti (bütçe tavanı)

Ayarlar → **Hikâye ayarları** tek karttır: açık/kapalı, günde kaç hikâye, saat aralığı, görsel kalitesi (ekonomik = düşük kalite, kaliteli = orta, ~3× pahalı) ve **aylık bütçe tavanı ($)**. Eski "Hikaye zamanlaması" ve "Yapay zekâ görsel üretimi" kartları gizlendi (dosya alanları yerinde, ajan geriye uyumlu).

- Üretim ajanı (`hikaye_uret.py`, `turet_ayar`) `hikaye/uretim.json` içindeki `profil`, `aylik_butce_usd`, `birim_maliyet_usd` ile `hikaye/ayar.json`'daki `gunluk_sayi`'dan günlük/aylık görsel sınırını, tur başına üretimi ve kuyruk hedefini kendisi türetir. Aylık görsel sınırı = (bütçe − 1 $ metin/arama payı) ÷ görsel maliyeti; günlük sınır bütçeyi aya yayar.
- Panel kartı tahmini aylık maliyeti canlı gösterir (günde N hikâye × ~1,5 görsel [denetimden geçmeyenler dahil, gözlenen] × görsel maliyeti × 30 + ~1 $). Bütçe yetmiyorsa "bu bütçeyle günde en çok ~K hikâye" uyarısı çıkar; bütçe dolunca üretim kendiliğinden durur.
- **Görsel maliyeti tahmindir** (varsayılan 0,02 $, düşük kalite). Hesapta daha ucuz "mini" görsel modeli yoktur ve sistem zaten en ucuz kaliteyi (düşük) kullanır. OpenAI → Usage sayfasındaki gerçek harcamaya göre "Gelişmiş" alanından düzeltilir.
- Tek anahtar hem üretimi hem yayını açar/kapatır (`/api/hikaye-plan`). Yayınlanan hikâyeler 1 gün (`saklama_gun: 1`) sonra kuyruktan temizlenir, panel de 24 saatten eskileri göstermez.

## 3D ofis yenilendi

- **Oda büyütüldü** (26 × 18 birim; sağa ve öne genişledi), açılışta tamamı görünür; dar telefon ekranında yakın başlar, kaydırarak gezilir ("Tüm ofis" düğmesi başlangıç görünümüne döner). Görünüm alanı da büyütüldü.
- **Ajan kadrosu gerçeğe uyduruldu:** kurulmamış *Facebook* masası kaldırıldı; çalışan ama ofiste görünmeyen **Video üretici**, **Yorum ajanı** ve **Nöbetçi** masaları eklendi (her birinin ekran animasyonu ve menü düğmeleri var: video üret, yorumlara bak / şimdi tara, şimdi denetle). Kahve köşesi, su sebili ve yeni pencereler/bitkiler eklendi.
- **Avatarlar:** yumuşak gölgelendirme, yuvarlak gövde ve uzuvlar, kulak-burun-göz akı ve bebeği, kaş, gülümseme, yanak; 5 saç stili (kısa, yan, uzun, topuz, kıvırcık) ve ajana özel aksesuarlar.
- **Hareket:** göz kırpma ve nefes alma (herkeste), boşta oturanlar arada kahve yudumlar, ve 35-60 sn'de bir Instagram/YouTube/Yorum/Video üretici ajanlarından biri masadan kalkıp kahve köşesine yürür, bekler, döner (bir sahne/yayın animasyonu başlarsa mola yarıda kesilip masasına döner).

## Viral video: "Anlat" biçimi (varsayılan)

Yeni viral videolar artık **anlat** biçimindedir: konuya özel, sürekli hareketli animasyon sahneleri; fotoğraf ve görsel üretimi yoktur (maliyet yalnızca metin).

- **Hikâye tahtası:** yapay zekâ (`ajan/anlat_senaryo.py`, `ISTEM`) konuyu 5-10 sahneye böler ve her sahne için bir animasyon tipi seçer (basit konuda 5-6, çok adımlı konuda 8-10 sahne). Doğrulama çeşitliliği zorlar: ilk sahne `kanca`, son sahne `kapanis`, aynı tip art arda gelmez, bir tip en çok 2 kez kullanılır, en az 5 farklı tip bulunur; kural bozulursa yapay zekâya hatayı söyleyip yeniden yazdırır (3 deneme).
- **Sahne kütüphanesi** (`video/anlat_sahneler.js`, 17 tip): kanca, ekstruder, sicak_uc, katman, tikanma, ilk_katman, sogutma, nem, stringing, warping, karsilastir (iki değer sütunu), sayi (halka sayaç), kontrol_listesi, dolgu, hiz, destek, kapanis. Yeni sahne eklemek: `ANLAT.sahneler[ad]` işlevi yaz, `anlat_senaryo.TIPLER` ve `ISTEM`'e ekle.
- **Motor** (`video/anlat.js`): sahneler arası 5 geçiş efekti (kayma, yakınlaşma, daire, dikey itme, parlama; videoya göre dönüşümlü), bölüm etiketi (numaralı hap), renk vurgulu alt yazı (anlatıda `*turuncu*`, `~mavi~`), büyük başlık kartı ("ERİR!") ve sahneye bağlı bilgi etiketleri.
- **Zamanlama:** sahne süreleri Türkçe anlatıcı sesine (Gemini/Google TTS) göre; her sahne animasyonu bitsin diye en az tipine özgü süre kadar sürer. Ses efektleri (geçiş, vurgu, darbe) plan'la birlikte gelir (`plan.olaylar`) ve konuşmaya binmez.
- Konu seçimi: yine 3'te 3 "başarılı içeriklerden türetilmiş", 4.'sü keşif. Hâlâ `--bicim liste` / `--bicim 3d` ile eski biçimler çalıştırılabilir; ayar dosyasında (`shorts/viral_ayar.json`) `bicim` ile varsayılan değişir.

**Reddetme güvenliği:** Hazır videolarda "Reddet ya da sil" ayrı, kapalı bir bölümdedir ve iki tıkla onay ister. Reddedilen video silinmez: "Reddedilenler" altında **24 saat boyunca "Geri al"** ile kurtarılır; temizlik yalnızca 24 saati geçmiş reddedilenleri siler (`karar: kurtar`).

**Öncelikli seri:** `shorts/viral_ayar.json` içindeki `oncelikli` listesi (konu, ipucu, isteğe bağlı `not`) başarı hafızasından ve konu listesinden **önce**, sırayla ve her biri bir kez üretilir; `not` açıklamaya eklenir. Şu an içinde 6 videoluk "Bambu Lab A1 / A1 Combo" serisi var (açıklamada "Bambu Lab ile bağlantısı yoktur" notu). Yeni seri için aynı listeye konu eklenir; liste bitince normal akış sürer.

## Anlat biçimi: her videoya özel görüntü ve içerik tekrarını önleme

- **Özel sahne (`ozel`):** Yapay zekâ hazır şablon seçmek yerine bazı sahneleri (videoda 1-3) kendisi tasarlar: şekiller, oklar, yazılar, ikonlar (nozul, termometre, alev, duman…), parçacıklar ve zamanlı hareketler (`video/anlat_sahneler.js`, `S.ozel`). Tarif `ajan/anlat_senaryo.py` içinde güvenli biçime indirgenir (eleman sayısı/sınırları, renk ve ikon listesi, metin temizliği; en az 5 eleman, en az bir yazı/ikon).
- **Kalite kontrolü:** Özel sahnelerden 3'er kare çizilip görsel modele gösterilir (`ozel_kontrol`); boş/okunmaz/taşan sahne hazır `yedek` tiple değiştirilir. Anahtar yoksa sahne korunur.
- **Her videoya farklı görünüm:** renk tonu (`plan.ton`, art arda iki videoda aynı olmaz) ve tema kayması (`plan.tema_kaydir`) konudan türetilir; aynı sahne şablonu farklı renkte çıkar.
- **İçerik tekrarı önlemi:** her sahne tek bir somut bilgi (`nokta`) taşır. Önceki videoların noktaları `shorts/viral_noktalar.json`'da saklanır ve komuta "bunları tekrar etme" diye eklenir; yeni noktaların ≥2'si önceki videolarda varsa (kelime benzerliği ≥0,6) ya da bir video kendi içinde aynı noktayı iki sahnede anlatıyorsa doğrulama reddeder ve yapay zekâ yeniden yazar. Aynı konuda seri (ör. Bambu A1) videoları da birbirinin noktalarını tekrarlamaz.

## Yönetici ajan (admin)

`ajan/yonetici.py` + `.github/workflows/yonetici.yml`; panelde **Yönetici** bölümü ve ofiste taçlı "Yönetici" avatarı.

- **Ne yapar:** sahibinin amacını ve tarzını **yönergeden** (`yonetici/ayar.json` → `yonerge`, panelden düzenlenir) ve geçmiş kararlarından taklit eder; hikâye/bütçe durumu, Nöbetçi sağlığı, istatistik, video taslakları, yorum kuyruğu ve son 24 saatin başarısız iş akışlarını okur; günde 2 rapor yazar (sunucu 08:30 ve 18:30'dan sonra tetikler) ve açıldığı anda ilk değerlendirmesini yapar. Panelden **Aç/Kapat**; sen kapatana kadar açık kalır.
- **Kademeler (panelden sen seçersin):** 1 = yalnızca öneri (hiçbir şey yürütülmez); 2 = güvenli işler (Nöbetçi/İstatistik/Yorum taramasını tetikler, günlük hikâye sayısını ±2 ayarlar [3-12], öncelikli video konusu ekler, onay bekleyen taslağa "yönetici önerisi" notu düşer); 3 = onay yetkisi (2 + risksiz yorum yanıtlarını onaylar, turda en çok 5; kategori şikâyet/hakaret/hata olanlar ve 220 karakterden uzunlar asla onaylanmaz). Kademe 3'e geçiş iki tıkla onay ister.
- **Sert sınırlar (her kademede, kodda zorlanır; model ne yazarsa yazsın):** bütçe tavanı/anahtar/sır değiştirmez, kalıcı silmez, video yayınlamaz, yorum modunu otomatiğe almaz; izinli iş akışları sabit liste; günde en çok 15 işlem. Reddedilen kararlar bile deftere yazılır.
- **Kayıt:** `yonetici/rapor.json` → son 30 rapor + son 200 karar ("yapıldı / önerildi / reddedildi / hata").
- **Model:** `ANTHROPIC_API_KEY` GitHub secret'ı tanımlıysa **Claude** (`YONETICI_MODEL`, varsayılan `claude-sonnet-5-5`), yoksa OpenAI. Maliyet: günde 2-3 çağrı, birkaç sent.

**Yönetici ajan notları:** video içeriğini göremediği için taslağa "onayla" önerisi vermez; yalnızca "incele" ya da "reddet" notu düşer (aynı not tekrar yazılmaz). Modele taslakların sahne tipleri ve son 3 videonun noktaları da verilir (tekrar/çeşitlilik değerlendirmesi için). **Anlat biçiminde en az bir `ozel` sahne zorunludur**; yoksa hikâye tahtası reddedilip yeniden yazdırılır.

## Otomatik üretim ve yayın hattı (kademe 3)

`ajan/otomatik_yayin.py` + `.github/workflows/otomatik-yayin.yml`; panelde **Yönetici → Otomatik üretim ve yayın**.

- **Ne zaman çalışır:** yalnızca yönetici ajan **AÇIK** ve **Kademe 3** iken. Sunucu zamanlayıcısı günde 3 kez tetikler (TR 10:05, 15:05, 20:05; anahtarlar `oy<gün>-a/b/c`). Günde en çok 3 video (`GUNLUK_VIDEO`); iki çalışma arası en az 100 dk (çift tetik koruması).
- **Modlar (panelden):** **Kapalı** (hiçbir şey yapmaz) · **Deneme** (varsayılan: üretir, yönetici izler, **yayınlamaz**; video taslak olarak ve "Otomatik hat" kartında önizlenir) · **Açık** (iki tıkla onay; onaylanan video 4 yere yayınlanır). Önce Deneme'de çıktılara bakıp sonra Açık'a geç.
- **Akış:** `viral_video.py --otomatik` videoyu üretir (taslak `durum: otomatik`) → **yönetici videoyu izler** (`ajan/video_inceleme.py`: kareler + anlatı metni + `yonetici/bilgi.md` alan bilgisi; sıcaklık/malzeme/Bambu A1 bilgisi yanlışsa, sahne boş/okunmaz/saçmaysa, anlatı ile görüntü uyuşmuyorsa reddeder) → kabul ise yayın, red ise başka konuyla yeniden dener (en çok 2 deneme/çalışma).
- **Kesin red kuralları (kodda):** puan < 7 ya da teknik sorun (süre, ses yok, bozuk kare) varsa model "yayınla" dese bile reddedilir. Yönetici sesi **duyamaz**; anlatı metnini ve kareleri değerlendirir.
- **Yayın hedefleri:** 📸 Instagram Reels · 📱 Instagram Hikâye · ▶️ YouTube Shorts · ▶️ YouTube normal video (16:9, bulanık arka planlı; `youtube_yukle.py --normal`). Instagram videoyu bir URL'den çektiği için video geçici yetim dala (`yayin-gecici`) yüklenir ve yayından sonra silinir (depo şişmez; Deneme'de önizleme için kalır).
- **Limitler:** YouTube yükleme kotası (≤6/gün; her yükleme 1.600 birim, günlük 10.000); saatlik yayın bilerek yapılmadı (spam riski, kota, konu tükenmesi).
- **Kayıt:** `yonetici/otomatik.json` (son çalışmalar: konu, puan, karar, platform adımları).
- **Alan bilgisi:** `yonetici/bilgi.md` düzenlenerek yöneticinin 3D baskı bilgisi/kriterleri genişletilir. Bekleyen elle-onay taslakları da yönetici raporunda izlenir ve `admin_inceleme`/`admin_oneri` notu düşülür.
- **Not:** Yayın adımları gerçek Instagram/YouTube API'sine karşı henüz canlıda denenmedi (sahte sunucuyla test edildi); ilk canlı yayını Açık moda geçince izle.

## OpenAI zekâ seviyesi (panelden)

Panel → Yönetici → **Yapay zekâ seviyesi**: üç iş için ayrı OpenAI modeli seçilir; kayıt `yapay_zeka/ayar.json` (`roller`). Seçim bir sonraki çalışmada geçerlidir.

- **yonetici:** yönetici ajan ve video izleme · **video:** viral video senaryosu · **genel:** hikâye metni, yorum yanıtları, trend, akademi, başarı, günlük taslak.
- Seçenekler: Varsayılan (`gpt-5.4-mini`), `gpt-5.4-mini`, `gpt-5.4` ya da elle yazılan model adı (harf, rakam, nokta, tire). Öncelik: panel seçimi > `OPENAI_MODEL` GitHub variable > koddaki varsayılan (`ajan/yz_model.py`).
- Yanlış yazılan model adı 404 verir: hikâye/taslak üreticileri `gpt-4o-mini`'ye düşer, diğerleri o çalışmada hata verir (yönetici güvenli tarafta "yayınlama" der). Görsel (resim) modeli bu ayarın dışındadır.

## Serbest konu (3D baskı dışı videolar)

Panel → Üret → "Şimdi viral video üret" satırında konu yazarken **tür** seçilir: *Otomatik tür* (varsayılan), *3D baskı*, *Serbest konu*.

- **Otomatik tür:** konuda 3D baskı sözcüğü (yazıcı, filament, nozul, baskı, PLA/PETG, Bambu…) varsa 3D baskı kalıbı; yoksa serbest konu. Yanlış tahmin olursa türü elle seç.
- **Serbest konuda ne değişir:** komut `ISTEM_SERBEST` (`ajan/anlat_senaryo.py`) olur: konuyu 3D baskıya bağlamaz; hazır yazıcı sahneleri (ekstruder, nozul, katman…) kullanılmaz. Kalan genel tipler: `kanca`, `sayi`, `karsilastir`, `kontrol_listesi`, `kapanis` + en az 2, en çok 5 yapay zekâ tasarımlı `ozel` sahne. `kanca`/`kapanis` merkezde konuya uygun ikon gösterir (`params.ikon`); ikon kütüphanesine yumurta, tavuk, kalp, ampul, dünya, kitap, ev, yaprak, para, güneş, bulut, insan eklendi (`video/anlat_sahneler.js`).
- **Etiketler:** `#3dprinting #3dbaski` eklenmez; konuya uygun etiketler yazılır.
- **Güvenlik:** model konuyu uygunsuz bulursa (nefret/hakaret, siyaset, kişi hedefleme, sağlık-hukuk-yatırım tavsiyesi, şiddet, yetişkin içerik) video üretilmez, panelde nedeni yazar. Doğruluk kuralı: uydurma istatistik/kişisel deneyim yok, emin olunmayan sayı verilmez.
- **Yönetici incelemesi:** taslak `serbest: true` ise yönetici konu dışılığı sorun saymaz, 3D baskı değer aralıklarını uygulamaz; genel bilgiyle doğruluğu denetler. Otomatik hat yalnızca kendi konu havuzundan (3D baskı) üretir; serbest konu sadece panelden elle yazılan konuda çalışır ve taslak onayını bekler.
- Özel sahne kalite kontrolü serbest konuda başarısız olursa sahne, anlatıdan çıkarılan 3 maddelik genel bir listeyle değişir (3D yazıcı sahnesi asla gelmez).

### Serbest konuda detaylı sahne tasarımı ("ressam" aşaması)

- **İki aşamalı yazım:** hikâye tahtası (`ISTEM_SERBEST`) yalnızca her özel sahne için *tasarım notu* yazar; çizimi her özel sahne için ayrı bir "ressam" çağrısı (`ISTEM_TASARIM`, `viral_video.ozel_tasarla`) yapar: katmanlı arka plan, 6-14 parçalı gruplanmış nesneler, gradyan ve gölge, anlatıyla aynı sırada ilerleyen hareket, 24-48 eleman (en az 16 değilse reddedilir ve yeniden yazdırılır).
- **Yeni çizim araçları** (`video/anlat_sahneler.js`, `ozel_eleman` doğrulaması): `yol` (serbest çokgen/eğri), `elips`, `yay`, `grup` (parçalar birlikte hareket eder), `renk2`+`gradyan`, `golge`. 3D baskı videolarının özel sahneleri de bunları kullanabilir.
- **Uzunluk:** serbest videolar ~70-90 sn, 7-11 sahne, en az 3 (en çok 6) özel sahne; anlatı 150-270 kelime.
- **Görsel eleştiri döngüsü:** çizilen her özel sahneden 3 kare görsel modele gösterilir; *detay puanı* 6'nın altındaysa ya da sorun varsa ressam eleştiriyle bir kez yeniden çizer; yine geçemezse sahne anlatıdan çıkarılan genel listeyle değişir.
- **Renk:** serbest videolarda renk tonu kayması kapalıdır (çim yeşil, gökyüzü mavi kalsın).
- Maliyet/süre: video başına ek ~4-10 model çağrısı ve birkaç dakika (üretim zaten 15-40 dk). Modeli panelde *Yapay zekâ seviyesi → Viral video senaryosu* ile güçlendirebilirsin (`gpt-5.4` çizim ayrıntısını belirgin artırır).

## Resimli anlatım (yapay zekâ resimleri + sinematik hareket; her konu)

Panel → Üret → konu yaz → tür: **Resimli anlatım**. Yeni içerik türleri için sahne kodlamak gerekmez: hikâye tahtası (`ISTEM_RESIMLI`) tek bir görsel stil ve her sahne için İngilizce görsel tarifi yazar; resimleri `gpt-image` üretir; geri kalanı ortak hat yapar.

- **Sahneler:** 5-9 `resim` sahnesi (tam ekran görsel, 6 kamera hareketi: yakın/uzak/sol/sağ/yukarı/aşağı, odak noktası, sinematik alt karartma, köşe karartma, ışık süpürmesi, taneli doku) + isteğe bağlı `sayi`, `karsilastir`, `kontrol_listesi` ve `kapanis`.
- **Ortak finiş:** anlatıcı sesi (Gemini/Google TTS), renk vurgulu alt yazı, bölüm etiketi, 5 geçiş efekti, ses efektleri + kodla sentezlenen müzik, −14 LUFS, marka, 9:16 çıkış.
- **Görsel güvenliği:** tarifte yazı/logo/tanınmış kişi istenmez; üretilen görseller tek çağrıda görsel modele gösterilip yazı/logo/bozuk anatomi/konuya uymama için denetlenir, sorunlular bir kez yeniden üretilir; moderasyonla reddedilen görsel sade tarifle yeniden denenir, olmazsa önceki görsel başka kamera hareketiyle kullanılır.
- **Maliyet:** video başına ~6-9 görsel (`shorts/viral_ayar.json` → `gorsel_kalitesi`, varsayılan `medium`); taslakta `gorsel_maliyeti` (adet, kalite) kayıtlıdır.
- **Doğruluk:** güvenlik/acil durum ve haber konularında yalnızca genel kabul gören resmî tavsiyeler (ör. 112, güvenli kapalı alana çekil, uzak dur), olay gerçekmiş gibi anlatılmaz ("diyelim ki / eğer karşılaşırsan"), esprili ton isteniyorsa kimseyle alay etmeyen espriler.
- Yönetici incelemesi `serbest` taslak gibi davranır (3D baskı aralıkları uygulanmaz).

## Uzun videolar Instagram hikâyesinde (60 sn üstü)

Instagram hikâye videosu en çok 60 sn olabildiği için (resimli/serbest videolar 70-90 sn sürer) hikâye ajanı `>60 sn` videoyu **parçalara** böler (`ajan/hikaye.py` → `video_parcala`): kesimler taslaktaki sahne sınırlarına (`zamanlama`) göre seçilir (konuşma ortasında kesilmez; yoksa eşit bölünür), her parça ≤58,5 sn ve 1080x1920 H.264/AAC'dir, en çok 4 parça. Parçalar geçici yetim dala (`hikaye-gecici`, `ajan/gecici_dal.py`) yüklenir, **sırayla** art arda hikâye olarak yayınlanır ve dal silinir (depo şişmez). Panelde buton "(2 parça)" gibi yazar. Otomatik hat 60 sn üstü videoda hikâyeyi hâlâ atlar.

## 60 sn sınırı (tüm videolar)

Instagram hikâye/Reels ve Shorts için videolar **en çok 58-59,5 sn** üretilir. Önlemler: (1) hikâye tahtası komutları "en çok 58 sn, 95-120 kelime" ister; `anlat_senaryo.dogrula` anlatıyı sayar (serbest/resimli 85-125, 3D baskı 90-135 kelime; ≈0,44 sn/kelime + kuyruk) ve uzunsa yapay zekâya "kısalt" diyerek yeniden yazdırır; (2) seslendirmeden sonra süre ölçülür (`viral_video.MAKS_SURE = 59,5`): 59,5-64 sn arası görüntü ve ses aynı oranda hafifçe hızlandırılır (senkron korunur), daha uzunsa video üretilmez ve nedeni panelde yazar. Böylece hikâye parçalama yalnızca elle yüklenen uzun videolar içindir.

### Resimli videoda hareket ve senkron (aslan videosu geri bildirimi)

- **Senkron:** Gemini TTS kelime zamanı vermediği için eskiden zamanlar tahmin ediliyordu (anlatı uzadıkça kayma). Artık konuşma OpenAI ses tanımaya (`whisper-1`, kelime zamanları) gönderilir, betikle hizalanır (`viral_video.whisper_kelimeleri` + `hizala`; "PLA" gibi özel okunuşlar dahil) ve sahne kesimleri de bu gerçek zamanlara göre yapılır. Eşleşme %60'ın altındaysa ya da ses tanıma yoksa eski tahmini yöntem kullanılır (log: "Kelime zamanları ses tanımadan alındı"). Maliyet: video başına ~0,01 $.
- **Hareket:** her `resim` sahnesi ikiye bölünür: geniş plan (yakınlaşma/kayma) → ortada kesme (sarsıntı + parlama) → yakın çekim; hafif el kamerası, uçuşan toz/ışık parçacıkları, ışık süpürmesi. Sahneler kısaldı (7-9 sahne, tek kısa cümle).
- **Animasyon katmanı:** her resim sahnesi için ayrı bir "katman ressamı" çağrısı, görselin üstüne **görsele yapışık** animasyonlu oklar, nabız atan halkalar, kısa etiketler, simgeler yazar; öğeler anlatıdaki kelime zamanlarına bağlıdır. Görsel analizi (tek vision çağrısı) her görsel için gerçek odak noktalarını ve nesne konumlarını verir; böylece zoom ve işaretler doğru yere gelir (eskiden odak tahmindi, etiket boş gökyüzünü gösteriyordu).
- Yazılar kamera kırpmasında kesilmesin diye güvenli alana sıkıştırılır (görsel koordinatı x 230-800, boyut ≤ 64).
- Sınır: görseller hâlâ durağan resimlerdir; gerçek hareket (görüntü üreten video modelleri) pahalıdır (saniyede ~0,1-0,4 $) ve aylık 7 $ bütçeye sığmaz.

## Hikâye üretim sınırı (maliyet kontrolü)

Panel → Hikâye ayarları → **"Günde kaç hikâye üretilsin ve yayınlansın?"** tek sayıdır ve hem üretimin hem yayının **kesin günlük üst sınırıdır**: `hikaye_uret.py` her gün üretilen hikâyeleri `hikaye/harcama.json` → `gunler.<gün>.hikaye` olarak sayar; sınıra ulaşınca elle "Şimdi üret" bile üretmez ("Karar: bekle (günlük üretim sınırı…)"), son turda yalnızca kalan kadar üretir. Kuyruk hedefi = günlük sayı + 3. Panel "Bugün üretilen: x / N hikâye" gösterir. Aylık bütçe (örn. 4 $) ayrıca görsel sınırını belirler: düşük kalite görsel ≈ 0,02 $, hikâye başına ~1,5 görsel → günde 6 hikâye ≈ 9 görsel ≈ 0,18 $/gün; 30 gün ≈ 5,4 $ + ~1 $ metin = ~6,5 $. Bütçe bundan düşükse günlük görsel sınırı hikâye sayısını kendiliğinden düşürür.

## Oturum (şifre bir kez, 30 gün)

Ofis şifresi doğrulanınca sunucu **30 günlük, imzalı, HttpOnly, SameSite=Strict `ofis_oturum` çerezi** verir (şifre değişirse çerez geçersiz olur; HTTPS'te `Secure`). Çerez geçerliyken `/api/ping` `oturum: true` döner ve panel şifre sormaz; tarayıcı depolaması (localStorage) silinse, iOS/PWA 7 günlük temizlik yapsa bile giriş sürer. Şifre alanları yalnızca **görünür** olduklarında okunur (gizli alanlara tarayıcının eski şifre doldurması kayıtlı şifreyi bozmasın). Yanlış şifre 8 denemeden sonra 15 dk kilitler (değişmedi).

## Konuşma ve efekt çakışması (cümle sonları)

`ajan/ses_tasarim.py`: efektler önce yalnızca tahmini kelime zamanlarına göre konuşmadan kaçınıyordu; zamanlar kayınca (ya da efekt kuyruğu uzayınca) cümle sonlarında konuşmaya biniyordu. Şimdi: (1) **konuşma sesinden** etkinlik maskesi çıkarılır (`konusma_etkinligi`: 10 ms bloklar, göreli eşik, 120 ms tutma) ve efekt yerleştirme bu gerçek aralıkları da dikkate alır; (2) efekt katmanına **kapı** uygulanır: konuşma başlayınca 25 ms'de kapanır, bitince 90 ms'de açılır, yani efektler yalnızca konuşma boşluklarında duyulur. Sentetik testte konuşma içindeki efekt enerjisi yaklaşık 5 kat (−14 dB) düştü, boşluklardaki efektler değişmedi. Yalnızca YENİ üretilen videolar etkilenir.

## İçerik ajanının senaryosundan animasyonlu video

Panel → Senaryo hazırla → bir Reels senaryosunu aç → **"🎬 Bu senaryodan animasyonlu video yap (3D baskı, ucuz)"**. `viral_video.py --zincir <kimlik>` (iş akışı girdisi `zincir`; kimlik `c<tarih>-<saat>`): içerik ajanının `zincir/<kimlik>_taslak.json` senaryosundaki **seslendirme metinleri aynen anlatı olur** (yapay zekâ metni değiştirmez, yalnızca en çok 2 kelimeyi renkle vurgular), tek bir yönetmen çağrısı (`ISTEM_BAGLI`) her sahne için 3D baskı animasyon tipini ve parametrelerini seçer (gerekirse en çok 2 `ozel` sahne, ressam çağrısıyla çizilir). Başlık/açıklama/etiketler senaryonun YouTube başlığı, Instagram metni ve hashtag'lerinden gelir. Ses, ses tasarımı, kelime senkronu, 60 sn sınırı ve taslak onayı normal viral video ile aynıdır; maliyet ≈ 0,01-0,03 $ (görsel üretimi yok). Viral video üreticisinin kendi konu kaynakları (konu kutusu, öncelikli liste, başarı hafızası, konu listesi) ayrıdır; bu düğme onlardan bağımsız çalışır.

## Ürün vitrini (kendi 3D baskı modelini döndüren video) — `vitrin` sahnesi

- **Model yükleme:** Panel → Senaryo hazırla → "3D baskı modelleri (STL)": ikili ya da ASCII STL (en çok 25 MB) yüklenir, depoda `modeller/<ad>.stl` olarak saklanır (`/api/model-yukle`, `/api/modeller`). GitHub Actions bilgisayarındaki C: sürücüsünü göremez; dosyalar depoda olmalıdır. `modeller/ornek_kup.stl` örnek bir bulmaca küpüdür.
- **Kullanım:** Senaryo kartında model seçip "🎬 Bu senaryodan animasyonlu video yap" → `viral_video.py --zincir <kimlik> --model modeller/<ad>.stl`. Yönetmen çağrısı senaryodaki sahnelerde `vitrin` tipini (2-4 sahne, her birinde farklı kamera: `don` yavaş tur, `yaklas`, `detay` yakın çekim, `ust`) ürün tanıtımı anlatılan yerlere koyar; seslendirme yine senaryodan aynen alınır.
- **Motor:** `video/anlat_vitrin.js` (three.js r128, yazılım WebGL): STL okuyucu (açıya göre yumuşatılmış normaller, keskin kenarlar korunur), model ortalanır/tabana oturtulur, 4 ışık (anahtar, dolgu, arka kontur, gökyüzü), yumuşak gölge, ACES ton eşleme. Renk `params.renk` (varsayılan `#ff3d8f`); video renk tonu kayması bu modda kapalıdır.
- **Maliyet:** ek maliyet yok (yalnızca metin çağrısı; render GitHub'da ücretsiz). 30 sn'lik videoda render ~3-5 dk.
- Sınırlar: tek renkli model (STL renk taşımaz), ortam yansıması yok (Picsart'a göre daha sade bir görünüm), çok yüksek üçgenli (>400k) modellerde düz gölgelendirme.

## Video biçimi seçici (panel)

Üret → "Şimdi viral video üret" satırında **Biçim** seçici: *çeşitli animasyon sahneleri* (varsayılan, `anlat`), *3D sahneler (ilk dönem)* (`3d`), *geri sayım + gerçekçi görseller* (`liste`). Seçim `/api/viral-calistir` → iş akışı girdisi `bicim` → `viral_video.py --bicim`. Serbest konu ve Resimli anlatım türlerinde seçici yok sayılır (her zaman anlat motoru); "senaryodan video" düğmesi de her zaman anlat motorunu kullanır. Not: `liste` biçimi yapay zekâ görseli üretir (video başına yaklaşık 0,2-0,5 $), `3d` ve `anlat` yalnızca metin harcar.

## Genel harcama anahtarı (OpenAI parası bitince)

Panelin en üstündeki **"🛑 TÜM harcamayı durdur"** düğmesi `yapay_zeka/ayar.json` içinde `durdur: true` yazar. Etkisi: (1) OpenAI kullanan her ajan (`yz_model` içe aktaran: hikâye üretimi, viral video, içerik/günlük taslak, yönetici ve video izleme, otomatik hat, yorum ajanı, trend, akademi, başarı hafızası) **hiç API çağrısı yapmadan** çıkar; sunucu zamanlayıcısı, GitHub cron'u ve elle çalıştırma dahil; (2) sunucu bu işleri hiç başlatmaz (zamanlayıcı atlar, elle düğmeler "423 Harcama durduruldu" der). Çalışmaya devam edenler (ücretsiz): hikâye ve video yayını/kuyruk yayını, istatistik, nöbetçi, yorum ajanının "onaylıları gönder" turu. Yeniden açmak iki dokunuşludur. Anahtar durumu `/api/ping` → `durdur` ile herkese görünür (sır değildir). Not: çalışmakta olan bir iş bitene kadar harcayabilir; kesin ve anında durdurma için GitHub Secrets'tan `OPENAI_API_KEY` silinebilir.
