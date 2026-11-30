"""OpenAI metin modeli seçimi (panelden ayarlanır: yapay_zeka/ayar.json).

Öncelik: panelde seçilen rol modeli > OPENAI_MODEL ortam değişkeni (GitHub variable) > çağıran kodun varsayılanı.
Roller: yonetici (yönetici ajan + video izleme), video (viral video senaryosu), genel (hikâye metni, yorum, trend, akademi, başarı, taslak).
Boş bırakılan rol ortam değişkenine/varsayılana düşer.
"""
import json
import os
import pathlib
import re
import sys

KOK = pathlib.Path(__file__).resolve().parent.parent
DOSYA = KOK / "yapay_zeka" / "ayar.json"
GECERLI = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,47}$")


def ayar_oku():
    try:
        return json.loads(DOSYA.read_text(encoding="utf-8")).get("roller") or {}
    except Exception:
        return {}


def durdurulmus():
    """Panelden 'Tüm harcamayı durdur' açıksa True (yapay_zeka/ayar.json → durdur)."""
    try:
        return bool(json.loads(DOSYA.read_text(encoding="utf-8")).get("durdur"))
    except Exception:
        return False


# GENEL ANAHTAR: OpenAI kullanan her ajan bu modülü içe aktarır; durdur=true ise hiçbiri API çağrısı yapmadan çıkar (cron, sunucu zamanlayıcısı ve elle çalıştırma dahil).
# İstisna: yorum ajanının "yalnızca onaylıları gönder" turu OpenAI kullanmaz.
if durdurulmus() and "--sadece-gonder" not in sys.argv and not os.environ.get("YZ_DURDUR_YOKSAY"):
    print("🛑 Yapay zekâ harcaması panelden DURDURULDU (yapay_zeka/ayar.json: durdur=true). Bu çalışma OpenAI'yi çağırmadan çıkıyor; yeniden açmak için panelde Harcama anahtarını kullan.")
    sys.exit(0)


def model(rol="genel", varsayilan="gpt-5.4-mini"):
    secilen = str(ayar_oku().get(rol) or "").strip()
    if secilen and GECERLI.match(secilen):
        return secilen
    return os.environ.get("OPENAI_MODEL") or varsayilan
