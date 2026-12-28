#!/usr/bin/env python3
"""uyari.json'u yazan tek araç. Dosya elle düzenlenmez.
  pano.py ekle --no 690 --bolge "Kuzey Ege" --bas "2026-12-29 09:00" --bit "2026-12-30 18:00" [--yer "Doğu Akdeniz'in batısı"]
  pano.py sil --no 690          (Meteoroloji uyarıyı geri çektiyse)
  pano.py kontrol               (bakıldı: son kontrol saatini yazar, biteli bir gün geçenleri atar (uygulama ölü dalga için kullanır))
  pano.py liste
Saatler Türkiye saatidir."""
import argparse, json, os, sys
from datetime import datetime, timedelta, timezone
TR = timezone(timedelta(hours=3)); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uyari.json")
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
# Meteoroloji'nin deniz bölgesi -> (başlıktaki ad, deniz süzgeci, uygulamadaki yer adları)
B = {
 "Batı Karadeniz": ("Batı Karadeniz'de", "Karadeniz", "İstanbul Kırklareli Tekirdağ Kocaeli Sakarya Düzce Zonguldak Bartın Kastamonu Sinop"),
 "Doğu Karadeniz": ("Doğu Karadeniz'de", "Karadeniz", "Sinop Samsun Ordu Giresun Trabzon Rize Artvin"),
 "Karadeniz": ("Karadeniz'de", "Karadeniz", "İstanbul Kırklareli Tekirdağ Kocaeli Sakarya Düzce Zonguldak Bartın Kastamonu Sinop Samsun Ordu Giresun Trabzon Rize Artvin"),
 "Marmara": ("Marmara'da", "Marmara", "İstanbul Tekirdağ Kocaeli İzmit Yalova Bursa Mudanya Balıkesir Erdek Çanakkale"),
 "Kuzey Ege": ("Kuzey Ege'de", "Ege", "Çanakkale Balıkesir Edirne İzmir Saroz Ayvalık Çeşme"),
 "Güney Ege": ("Güney Ege'de", "Ege", "İzmir Aydın Muğla Çeşme Kuşadası Bodrum Datça"),
 "Ege": ("Ege'de", "Ege", "Çanakkale Balıkesir Edirne İzmir Aydın Muğla Saroz Ayvalık Çeşme Kuşadası Bodrum Datça"),
 "Marmaris-Kaş": ("Marmaris-Kaş arasında", None, "Muğla Marmaris Fethiye Kaş"),
 "Batı Akdeniz": ("Batı Akdeniz'de", "Akdeniz", "Antalya Alanya Kaş Anamur"),
 "Doğu Akdeniz": ("Doğu Akdeniz'de", "Akdeniz", "Mersin Adana Hatay İskenderun"),
 "Doğu Akdeniz batısı": ("Akdeniz'de", "Akdeniz", "Mersin"),
 "Doğu Akdeniz doğusu": ("Akdeniz'de", "Akdeniz", "Mersin Adana Hatay İskenderun"),
 "Akdeniz": ("Akdeniz'de", "Akdeniz", "Antalya Alanya Kaş Mersin Adana Hatay İskenderun"),
}
dur = lambda m: sys.exit("YAZILMADI: " + m)
def saat(s):
    try: return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=TR)
    except ValueError: dur(f"saat 'YYYY-AA-GG SS:DD' olmalı: {s}")
def yaz(d):
    with open(D + ".y", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=2); f.write("\n")
    os.replace(D + ".y", D)
p = argparse.ArgumentParser(); p.add_argument("is_", choices=["ekle", "sil", "kontrol", "liste"])
for a in ("bolge", "bas", "bit", "yer"): p.add_argument("--" + a)
p.add_argument("--no", type=int); a = p.parse_args()
d = json.load(open(D, encoding="utf-8")); simdi = datetime.now(TR).replace(microsecond=0)
if a.is_ == "ekle":
    if not a.no or a.bolge not in B or not a.bas or not a.bit: dur("no, bolge, bas, bit gerekli. Bölgeler: " + ", ".join(B))
    s, e = saat(a.bas), saat(a.bit)
    if not s < e: dur("bitiş başlangıçtan sonra olmalı")
    if e <= simdi: dur("bu uyarının süresi dolmuş")
    if e - s > timedelta(days=5) or s - simdi > timedelta(days=4): dur("tarih mantıksız uzak, kaynağa yeniden bak")
    if a.yer and len(a.yer) > 60: dur("--yer en çok 60 harf")
    ad, deniz, iller = B[a.bolge]; g = lambda t: f"{t.day} {AY[t.month-1]} {t:%H.%M}"
    u = {"no": a.no, "bolge": a.bolge, "iller": iller.split(), **({"deniz": deniz} if deniz else {}), "bas": s.isoformat(), "bit": e.isoformat(),
         "baslik": f"Meteoroloji: {ad} fırtına", "alt": f"{g(s)} - {f'{e:%H.%M}' if s.date() == e.date() else g(e)}. {a.yer or a.bolge}."}
    d["uyarilar"] = [x for x in d["uyarilar"] if (x["no"], x.get("bolge")) != (a.no, a.bolge)] + [u]
elif a.is_ == "sil": d["uyarilar"] = [x for x in d["uyarilar"] if x["no"] != a.no]
elif a.is_ == "kontrol": d["kontrol"] = simdi.isoformat()
if a.is_ != "liste": d["uyarilar"] = sorted((x for x in d["uyarilar"] if datetime.fromisoformat(x["bit"]) > simdi - timedelta(hours=24)), key=lambda x: x["bas"]); yaz(d)
print("son kontrol", d["kontrol"]); [print(x["no"], "|", x["baslik"], "|", x["alt"], "|", " ".join(x["iller"])) for x in d["uyarilar"]]
