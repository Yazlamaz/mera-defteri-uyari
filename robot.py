#!/usr/bin/env python3
"""Claude'dan bağımsız çalışan uyarı robotu (GitHub zamanlayıcısı çalıştırır).
Meteoroloji'nin deniz uyarılarını saatleriyle aktaran haberleri okur, pano.py ile yazar.
Kalıba uymayan habere dokunmaz ve hata verir: tahmin etmez."""
import html, json, re, subprocess, sys, urllib.request
from datetime import datetime, timedelta, timezone
TR = timezone(timedelta(hours=3)); KOK = "https://www.mersinhaber.com"
AY = {a: i + 1 for i, a in enumerate("Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split())}
A = "|".join(AY); GUN = r"(?:\s+(?:Pazartesi|Salı|Çarşamba|Perşembe|Cuma|Cumartesi|Pazar))?"; S = r"(\d{1,2})[.:](\d{2})"
# Uzun ad önce aranır, bulunan parça metinden düşülür
YER = [("Marmaris-Kaş", r"(?:Güney Ege['’]nin güney\w*\s*\(?)?Marmaris\s*[-–]\s*Kaş"), ("Doğu Akdeniz batısı", r"Doğu Akdeniz['’]in batısı"), ("Doğu Akdeniz doğusu", r"Doğu Akdeniz['’]in doğusu"),
       ("Batı Karadeniz", "Batı Karadeniz"), ("Doğu Karadeniz", "Doğu Karadeniz"), ("Kuzey Ege", "Kuzey Ege"), ("Güney Ege", "Güney Ege"), ("Batı Akdeniz", "Batı Akdeniz"), ("Doğu Akdeniz", "Doğu Akdeniz"),
       ("Karadeniz", "Karadeniz"), ("Marmara", "Marmara"), ("Ege", r"\bEge\b"), ("Akdeniz", "Akdeniz")]

def al(u):
    r = urllib.request.Request(u, headers={"User-Agent": "mera-defteri-uyari (+https://github.com/Yazlamaz/mera-defteri-uyari)"})
    with urllib.request.urlopen(r, timeout=30) as y: return y.read(3_000_000).decode("utf-8", "replace")

def duz(h):
    h = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def bolgeler(m):
    b = []
    for ad, k in YER:
        m, n = re.subn(k, " ", m, flags=re.I)
        if n: b.append(ad)
    # Başlıktaki genel ad, metinde parçası yazıyorsa atılır: "Akdeniz" + "Batı Akdeniz" -> "Batı Akdeniz"
    ozel = lambda x: any(y != x and (y.endswith(x) or y.startswith(x + " ")) for y in b) or (x == "Ege" and "Marmaris-Kaş" in b)
    return [x for x in b if not ozel(x)]

def oku(h):
    """Haber sayfası -> (no, bölgeler, başlangıç, bitiş); deniz fırtınası uyarısı değilse None; kalıp bozuksa ValueError"""
    t = duz(h)
    if not re.search(r"Denizlerimizde\s*\(.{3,80}?\)\s*Fırtına Bekleniyor", t): return None
    yayin = re.search(r'"datePublished"\s*:\s*"(\d{4})-(\d\d)-(\d\d)', h) or None
    if not yayin: raise ValueError("yayın tarihi yok")
    yayin = datetime(*map(int, yayin.groups()), tzinfo=TR)
    no = re.search(r"Uyarı (?:numarası|no)\s*:?\s*(\d{1,5})\b", t, re.I)
    g = re.search(rf"Geçerlilik\s*:?\s*(\d{{1,2}})\s+({A}){GUN}\s+{S}\s*(?:[-–—]|ile)\s*(?:(\d{{1,2}})\s+({A}){GUN}\s+)?{S}", t)
    if not no or not g: raise ValueError("numara ya da geçerlilik satırı okunamadı")
    def zaman(gun, ay, sa, dk):
        z = datetime(yayin.year, AY[ay], int(gun), 0, 0, tzinfo=TR) + timedelta(hours=int(sa), minutes=int(dk))
        return z.replace(year=z.year + 1) if z < yayin - timedelta(days=60) else z  # yılbaşı
    bas = zaman(g[1], g[2], g[3], g[4]); bit = zaman(g[5] or g[1], g[6] or g[2], g[7], g[8])
    if not yayin - timedelta(days=1) <= bas <= yayin + timedelta(days=4) or not bas < bit <= bas + timedelta(days=5): raise ValueError("saatler tutarsız")
    baslik = re.search(r"Denizlerimizde\s*(\(.{3,80}?\))\s*Fırtına Bekleniyor", t)[1]
    alinti = " ".join(duz(x) for x in re.findall(r"(?is)<blockquote\b.*?</blockquote>", h))
    b = bolgeler(baslik + " ") if not alinti else bolgeler(baslik + " " + alinti)
    if not b: raise ValueError("bölge tanınmadı: " + baslik)
    return int(no[1]), b, bas, bit

def pano(*a): return subprocess.run([sys.executable, "pano.py", *a], capture_output=True, text=True)

def main():
    simdi = datetime.now(TR); harita = al(KOK + "/sitemap/news")
    hepsi = re.findall(r"<loc>\s*(?:<!\[CDATA\[)?\s*(https://www\.mersinhaber\.com/[^\s<\]]+)", harita)
    if len(hepsi) < 5: sys.exit(f"haber listesi okunamadı ({len(hepsi)} adres)")
    aday = [u for u in dict.fromkeys(hepsi) if "firtina" in u and "uyari" in u and "meteoroloji" in u][:15]
    var = {x["no"] for x in json.load(open("uyari.json", encoding="utf-8"))["uyarilar"]}; hata = 0
    print(len(hepsi), "haber,", len(aday), "aday")
    for u in aday:
        try:
            r = oku(al(u))
            if not r: print("deniz uyarısı değil:", u); continue
            no, b, bas, bit = r; print(no, b, bas, bit, u)
            if bit <= simdi or no in var: continue
            for x in b:
                s = pano("ekle", "--no", str(no), "--bolge", x, "--bas", f"{bas:%Y-%m-%d %H:%M}", "--bit", f"{bit:%Y-%m-%d %H:%M}")
                if s.returncode: raise ValueError(s.stderr.strip())
                print("  yazıldı:", x)
        except Exception as e: hata += 1; print("OKUNAMADI:", u, "|", e)
    if hata: sys.exit("okunamayan uyarı var, kontrol saati yazılmadı")
    s = pano("kontrol"); print(s.stdout or s.stderr); sys.exit(s.returncode)

if __name__ == "__main__": main()
