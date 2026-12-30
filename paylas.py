"""Sıradaki gönderiyi Instagram'da paylaşır. --deneme: hiçbir şey paylaşmadan sıradakini denetler."""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

DENEME = "--deneme" in sys.argv
API = "https://graph.instagram.com"
TABAN = os.environ["SITE"].rstrip("/")
DURUM = Path("durum.json")


def api(yol, veri=None):
    istek = urllib.request.Request(f"{API}/{yol}", headers={"Authorization": "Bearer " + os.environ["IG_TOKEN"]},
                                   data=urllib.parse.urlencode(veri).encode() if veri is not None else None)
    try:
        with urllib.request.urlopen(istek, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram hatası {e.code}: {e.read().decode(errors='replace')}")


def kaydet(durum, ad, **bilgi):
    durum[ad] = {**durum.get(ad, {}), **bilgi, "zaman": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    DURUM.write_text(json.dumps(durum, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k in (["git", "add", "durum.json"], ["git", "commit", "-qm", f"{ad}: {bilgi['durum']}"], ["git", "push", "-q"]):
        subprocess.run(k, check=True)


def adres(dosya, tur):
    u = f"{TABAN}/{urllib.parse.quote(dosya.as_posix())}"
    with urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=60) as r:
        gelen, boy = r.headers.get_content_type(), int(r.headers["Content-Length"])
    if gelen != tur or boy != dosya.stat().st_size:
        sys.exit(f"Dosya yayında hazır değil: {u} ({gelen}, {boy} bayt)")
    print("yayında:", u, gelen, boy)
    return u


durum = json.loads(DURUM.read_text(encoding="utf-8"))
sira = [k for k in sorted(Path("gonderiler").iterdir()) if k.is_dir() and k.name not in durum]
if not sira:
    print("Sırada gönderi yok.")
    sys.exit(0)
k = sira[0]
aciklama = (k / "aciklama.txt").read_text(encoding="utf-8").strip()
if len(aciklama) > 2200 or aciklama.count("#") > 30:
    sys.exit("Açıklama Instagram sınırını aşıyor.")
veri = {"caption": aciklama}
if (k / "video.mp4").exists():
    veri |= {"media_type": "REELS", "video_url": adres(k / "video.mp4", "video/mp4")}
    if (k / "kapak.jpg").exists():
        veri["cover_url"] = adres(k / "kapak.jpg", "image/jpeg")
else:
    veri["image_url"] = adres(k / "gorsel.jpg", "image/jpeg")
print(f"Sıradaki: {k.name} ({len(sira)} gönderi bekliyor)")
if DENEME:
    print("Deneme: hiçbir şey paylaşılmadı.")
    sys.exit(0)

hesap = os.environ["IG_USER_ID"]
kap = api(f"{hesap}/media", veri)["id"]
for _ in range(60):
    s = api(f"{kap}?fields=status_code,status")
    if s["status_code"] == "FINISHED":
        break
    if s["status_code"] in ("ERROR", "EXPIRED"):
        sys.exit(f"Instagram dosyayı işleyemedi: {s}")
    time.sleep(10)
else:
    sys.exit("Instagram dosyayı zamanında işleyemedi.")
# Önce işaretle, sonra paylaş: yarıda kalırsa aynı gönderi iki kez paylaşılmasın
kaydet(durum, k.name, durum="basladi")
kaydet(durum, k.name, durum="paylasildi", id=api(f"{hesap}/media_publish", {"creation_id": kap})["id"])
print("Paylaşıldı:", k.name)
