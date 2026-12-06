import math
import time

from graf import KOMSULAR, h, yol_maliyeti

SONSUZ = math.inf


class Iz:

    def __init__(self):
        self.adimlar = []

    def ekle(self, aciklama, fringe_metni="", secilen=None, ardillar=(),
             ziyaret=(), fringe_dugumleri=(), yol=()):
        self.adimlar.append({
            "aciklama": aciklama,
            "fringe": fringe_metni,
            "secilen": secilen,
            "ardillar": list(ardillar),
            "ziyaret": list(ziyaret),
            "fringe_dugumleri": list(fringe_dugumleri),
            "yol": list(yol),
        })


def ok(yol):
    return " → ".join(yol)


def sayi(x):
    return "∞" if x == SONSUZ else str(x)


def _ucs_fringe(fringe):
    sirali = sorted(fringe.items(), key=lambda x: (x[1][0], x[0]))
    satirlar = ["FRINGE (g'ye göre küçükten büyüğe):"]
    for i, (dugum, (g, yol)) in enumerate(sirali, 1):
        satirlar.append(f"  {i}) {dugum}   g={g:<4}  yol: {ok(yol)}")
    if not sirali:
        satirlar.append("  (boş)")
    return "\n".join(satirlar)


def ucs(baslangic, hedef, iz=None):
    fringe = {baslangic: (0, [baslangic])}
    kapali = []

    if iz:
        iz.ekle(f"Başlangıç düğümü {baslangic} fringe'e eklendi (g=0).",
                _ucs_fringe(fringe), fringe_dugumleri=fringe)

    while fringe:
        dugum = min(fringe, key=lambda n: (fringe[n][0], n))
        g, yol = fringe.pop(dugum)

        if dugum == hedef:
            if iz:
                iz.ekle(f"{dugum} seçildi (g={g}). HEDEFE ULAŞILDI!\nYol: {ok(yol)}  Maliyet: {g}",
                        _ucs_fringe(fringe), secilen=dugum, ziyaret=kapali,
                        fringe_dugumleri=fringe, yol=yol)
            return yol, g

        kapali.append(dugum)
        notlar = []
        ardillar = []
        for komsu, c in KOMSULAR[dugum]:
            if komsu in kapali:
                if iz:
                    notlar.append(f"  {komsu}: zaten genişletildi, atlandı")
                continue
            ardillar.append(komsu)
            yeni_g = g + c
            if komsu not in fringe:
                fringe[komsu] = (yeni_g, yol + [komsu])
                if iz:
                    notlar.append(f"  {komsu}: g = {g}+{c} = {yeni_g}  -> fringe'e eklendi")
            elif yeni_g < fringe[komsu][0]:
                eski = fringe[komsu][0]
                fringe[komsu] = (yeni_g, yol + [komsu])
                if iz:
                    notlar.append(f"  {komsu}: g = {yeni_g} < {eski}  -> daha ucuz yol, güncellendi")
            else:
                if iz:
                    notlar.append(f"  {komsu}: g = {yeni_g} >= {fringe[komsu][0]}  -> değişmedi")

        if iz:
            iz.ekle(f"{dugum} seçildi (g={g}) ve genişletildi.\nİncelenen ardıllar:\n" + "\n".join(notlar or ["  (ardıl yok)"]),
                    _ucs_fringe(fringe), secilen=dugum, ardillar=ardillar,
                    ziyaret=kapali, fringe_dugumleri=fringe, yol=yol)

    if iz:
        iz.ekle("Fringe boşaldı ve hedefe ulaşılamadı: ÇÖZÜM YOK.", _ucs_fringe(fringe), ziyaret=kapali)
    return None, None


def _ids_fringe(yigin, limit):
    satirlar = [f"FRINGE = YIĞIN (derinlik sınırı = {limit}), en üstteki ilk seçilir:"]
    for i, (dugum, yol) in enumerate(reversed(yigin), 1):
        etiket = "  <- üst" if i == 1 else ""
        satirlar.append(f"  {i}) {dugum}   derinlik={len(yol) - 1}   yol: {ok(yol)}{etiket}")
    if not yigin:
        satirlar.append("  (boş)")
    return "\n".join(satirlar)


def _dls(baslangic, hedef, limit, iz):
    yigin = [(baslangic, [baslangic])]
    kesildi = False
    genisletilen = []

    while yigin:
        dugum, yol = yigin.pop()
        derinlik = len(yol) - 1
        fr_dugum = [d for d, _ in yigin]

        if dugum == hedef:
            if iz:
                iz.ekle(f"{dugum} seçildi (derinlik={derinlik}). HEDEFE ULAŞILDI!\n"
                        f"Yol: {ok(yol)}  Maliyet: {yol_maliyeti(yol)}",
                        _ids_fringe(yigin, limit), secilen=dugum, ziyaret=genisletilen,
                        fringe_dugumleri=fr_dugum, yol=yol)
            return yol, kesildi

        ardillar = [k for k, _ in KOMSULAR[dugum] if k not in yol]

        if derinlik == limit:
            if ardillar:
                kesildi = True
            if iz:
                iz.ekle(f"{dugum} seçildi (derinlik={derinlik}). Derinlik sınırına ({limit}) ulaşıldı, "
                        f"genişletilmedi.",
                        _ids_fringe(yigin, limit), secilen=dugum, ziyaret=genisletilen,
                        fringe_dugumleri=fr_dugum, yol=yol)
            continue

        genisletilen.append(dugum)
        for k in reversed(ardillar):
            yigin.append((k, yol + [k]))

        if iz:
            iz.ekle(f"{dugum} seçildi (derinlik={derinlik}) ve genişletildi.\n"
                    f"İncelenen ardıllar (yol üzerindekiler hariç): {', '.join(ardillar) or '(yok)'}\n"
                    f"Ardıllar derinlik={derinlik + 1} ile yığına eklendi.",
                    _ids_fringe(yigin, limit), secilen=dugum, ardillar=ardillar,
                    ziyaret=genisletilen, fringe_dugumleri=[d for d, _ in yigin], yol=yol)

    return None, kesildi


def ids(baslangic, hedef, iz=None, en_fazla_limit=50):
    for limit in range(en_fazla_limit + 1):
        if iz:
            iz.ekle(f"=== Yeni tur: derinlik sınırı = {limit} ===\nYığın sadece başlangıç düğümü ile başlıyor.",
                    _ids_fringe([(baslangic, [baslangic])], limit), fringe_dugumleri=[baslangic])
        yol, kesildi = _dls(baslangic, hedef, limit, iz)
        if yol:
            return yol, yol_maliyeti(yol)
        if not kesildi:
            break
        if iz:
            iz.ekle(f"Derinlik sınırı {limit} ile hedef bulunamadı, sınır {limit + 1} yapılıyor.",
                    _ids_fringe([], limit))

    if iz:
        iz.ekle("Tüm erişilebilir düğümler tarandı, hedef bulunamadı: ÇÖZÜM YOK.", "")
    return None, None


def _bds_fringe(ileri, geri):
    satirlar = []
    for baslik, fr in (("İLERİ FRINGE (başlangıçtan, g'ye göre):", ileri),
                       ("GERİ FRINGE (hedeften, g'ye göre):", geri)):
        satirlar.append(baslik)
        sirali = sorted(fr.items(), key=lambda x: (x[1], x[0]))
        for i, (d, g) in enumerate(sirali, 1):
            satirlar.append(f"  {i}) {d}   g={g}")
        if not sirali:
            satirlar.append("  (boş)")
        satirlar.append("")
    return "\n".join(satirlar)


def _yol_kur(ebeveyn, dugum):
    yol = []
    while dugum is not None:
        yol.append(dugum)
        dugum = ebeveyn[dugum]
    return yol[::-1]


def bds(baslangic, hedef, iz=None):
    if baslangic == hedef:
        if iz:
            iz.ekle("Başlangıç ve hedef aynı düğüm.", "", secilen=baslangic, yol=[baslangic])
        return [baslangic], 0

    fringe = {"ileri": {baslangic: 0}, "geri": {hedef: 0}}
    g_deg = {"ileri": {baslangic: 0}, "geri": {hedef: 0}}
    ebeveyn = {"ileri": {baslangic: None}, "geri": {hedef: None}}
    kapali = {"ileri": [], "geri": []}
    en_iyi = SONSUZ
    bulusma = None

    if iz:
        iz.ekle(f"İleri arama {baslangic}'den, geri arama {hedef}'den başlıyor.",
                _bds_fringe(fringe["ileri"], fringe["geri"]),
                fringe_dugumleri=[baslangic, hedef])

    while True:
        min_i = min(fringe["ileri"].values(), default=SONSUZ)
        min_g = min(fringe["geri"].values(), default=SONSUZ)

        if en_iyi <= min_i + min_g or (min_i == SONSUZ or min_g == SONSUZ):
            break

        yon = "ileri" if min_i <= min_g else "geri"
        diger = "geri" if yon == "ileri" else "ileri"
        fr = fringe[yon]
        dugum = min(fr, key=lambda n: (fr[n], n))
        g = fr.pop(dugum)
        kapali[yon].append(dugum)

        notlar = []
        ardillar = []
        for komsu, c in KOMSULAR[dugum]:
            if komsu in kapali[yon]:
                continue
            ardillar.append(komsu)
            yeni_g = g + c
            if yeni_g < g_deg[yon].get(komsu, SONSUZ):
                g_deg[yon][komsu] = yeni_g
                ebeveyn[yon][komsu] = dugum
                fr[komsu] = yeni_g
                if iz:
                    notlar.append(f"  {komsu}: g={yeni_g} -> {yon} fringe'e eklendi/güncellendi")
            elif iz:
                notlar.append(f"  {komsu}: g={yeni_g} daha iyi değil, değişmedi")
            if komsu in g_deg[diger]:
                aday = g + c + g_deg[diger][komsu]
                if aday < en_iyi:
                    en_iyi = aday
                    bulusma = (dugum, komsu) if yon == "ileri" else (komsu, dugum)
                    if iz:
                        notlar.append(f"  ** {komsu} diğer yönde de var: aday yol maliyeti = {aday} (en iyi aday)")

        if iz:
            ad_yon = "İLERİ" if yon == "ileri" else "GERİ"
            yol_bu = _yol_kur(ebeveyn[yon], dugum)
            if yon == "geri":
                yol_bu = yol_bu[::-1]
            iz.ekle(f"[{ad_yon} yön] {dugum} seçildi (g={g}) ve genişletildi.\n"
                    f"İncelenen ardıllar:\n" + "\n".join(notlar or ["  (ardıl yok)"]) +
                    f"\nEn iyi aday yol maliyeti: {sayi(en_iyi)}",
                    _bds_fringe(fringe["ileri"], fringe["geri"]), secilen=dugum, ardillar=ardillar,
                    ziyaret=kapali["ileri"] + kapali["geri"],
                    fringe_dugumleri=list(fringe["ileri"]) + list(fringe["geri"]), yol=yol_bu)

    if bulusma is None:
        if iz:
            iz.ekle("Fringe'lerden biri boşaldı ve iki arama buluşmadı: ÇÖZÜM YOK.",
                    _bds_fringe(fringe["ileri"], fringe["geri"]),
                    ziyaret=kapali["ileri"] + kapali["geri"])
        return None, None

    u, v = bulusma
    yol = _yol_kur(ebeveyn["ileri"], u) + _yol_kur(ebeveyn["geri"], v)[::-1]
    if iz:
        iz.ekle(f"Durma koşulu sağlandı: en iyi aday ({en_iyi}) <= ileri min g + geri min g.\n"
                f"İki arama {u}-{v} kenarında buluştu. HEDEFE ULAŞILDI!\n"
                f"Yol: {ok(yol)}  Maliyet: {en_iyi}",
                _bds_fringe(fringe["ileri"], fringe["geri"]),
                ziyaret=kapali["ileri"] + kapali["geri"], yol=yol)
    return yol, en_iyi


def _astar_fringe(fringe, hedef):
    sirali = sorted(fringe.items(), key=lambda x: (x[1][0] + h(x[0], hedef), h(x[0], hedef), x[0]))
    satirlar = ["FRINGE (f = g + h değerine göre küçükten büyüğe):"]
    for i, (d, (g, yol)) in enumerate(sirali, 1):
        hd = h(d, hedef)
        satirlar.append(f"  {i}) {d}   g={g:<4} h={hd:<4} f={g + hd:<4} yol: {ok(yol)}")
    if not sirali:
        satirlar.append("  (boş)")
    return "\n".join(satirlar)


def a_star(baslangic, hedef, iz=None):
    fringe = {baslangic: (0, [baslangic])}
    kapali = []

    if iz:
        iz.ekle(f"Başlangıç düğümü {baslangic} fringe'e eklendi (g=0, h={h(baslangic, hedef)}).",
                _astar_fringe(fringe, hedef), fringe_dugumleri=fringe)

    while fringe:
        dugum = min(fringe, key=lambda n: (fringe[n][0] + h(n, hedef), h(n, hedef), n))
        g, yol = fringe.pop(dugum)
        f = g + h(dugum, hedef)

        if dugum == hedef:
            if iz:
                iz.ekle(f"{dugum} seçildi (f={f}). HEDEFE ULAŞILDI!\nYol: {ok(yol)}  Maliyet: {g}",
                        _astar_fringe(fringe, hedef), secilen=dugum, ziyaret=kapali,
                        fringe_dugumleri=fringe, yol=yol)
            return yol, g

        kapali.append(dugum)
        notlar = []
        ardillar = []
        for komsu, c in KOMSULAR[dugum]:
            if komsu in kapali:
                if iz:
                    notlar.append(f"  {komsu}: zaten genişletildi, atlandı")
                continue
            ardillar.append(komsu)
            yeni_g = g + c
            hk = h(komsu, hedef)
            if komsu not in fringe or yeni_g < fringe[komsu][0]:
                fringe[komsu] = (yeni_g, yol + [komsu])
                if iz:
                    notlar.append(f"  {komsu}: g={yeni_g}, h={hk}, f={yeni_g + hk}  -> fringe'e eklendi/güncellendi")
            elif iz:
                notlar.append(f"  {komsu}: g={yeni_g} >= {fringe[komsu][0]}  -> değişmedi")

        if iz:
            iz.ekle(f"{dugum} seçildi (g={g}, h={h(dugum, hedef)}, f={f}) ve genişletildi.\n"
                    f"İncelenen ardıllar:\n" + "\n".join(notlar or ["  (ardıl yok)"]),
                    _astar_fringe(fringe, hedef), secilen=dugum, ardillar=ardillar,
                    ziyaret=kapali, fringe_dugumleri=fringe, yol=yol)

    if iz:
        iz.ekle("Fringe boşaldı ve hedefe ulaşılamadı: ÇÖZÜM YOK.", _astar_fringe(fringe, hedef), ziyaret=kapali)
    return None, None


class _SmaDugum:
    sayac = 0

    def __init__(self, ad, g, f, ebeveyn):
        self.ad = ad
        self.g = g
        self.f = f
        self.ebeveyn = ebeveyn
        self.derinlik = 0 if ebeveyn is None else ebeveyn.derinlik + 1
        self.cocuklar = []
        self.unutulan = SONSUZ
        _SmaDugum.sayac += 1
        self.sira = _SmaDugum.sayac

    def yol(self):
        yol, d = [], self
        while d is not None:
            yol.append(d.ad)
            d = d.ebeveyn
        return yol[::-1]


def _bellekteki_sayi(yapraklar):
    goruldu = set()
    for d in yapraklar:
        while d is not None and id(d) not in goruldu:
            goruldu.add(id(d))
            d = d.ebeveyn
    return len(goruldu)


def _sma_fringe(yapraklar, hedef, bellek):
    sirali = sorted(yapraklar, key=lambda n: (n.f, -n.derinlik, n.sira))
    satirlar = [f"BELLEK: {_bellekteki_sayi(yapraklar)} / {bellek} düğüm",
                "FRINGE (yapraklar, f'ye göre küçükten büyüğe):"]
    for i, d in enumerate(sirali, 1):
        satirlar.append(f"  {i}) {d.ad}   g={d.g:<4} h={h(d.ad, hedef):<4} f={sayi(d.f):<4} "
                        f"derinlik={d.derinlik}  yol: {ok(d.yol())}")
    if not sirali:
        satirlar.append("  (boş)")
    return "\n".join(satirlar)


def sma_star(baslangic, hedef, iz=None, bellek=6, en_fazla_adim=5000):
    kok = _SmaDugum(baslangic, 0, h(baslangic, hedef), None)
    yapraklar = [kok]
    genisletilen = []

    if iz:
        iz.ekle(f"Başlangıç düğümü {baslangic} belleğe eklendi (f={kok.f}). Bellek sınırı = {bellek}.",
                _sma_fringe(yapraklar, hedef, bellek), fringe_dugumleri=[baslangic])

    for _ in range(en_fazla_adim):
        if not yapraklar:
            break
        en_iyi = min(yapraklar, key=lambda n: (n.f, -n.derinlik, n.sira))
        if en_iyi.f == SONSUZ:
            break

        if en_iyi.ad == hedef:
            yol = en_iyi.yol()
            if iz:
                iz.ekle(f"{en_iyi.ad} seçildi (f={en_iyi.f}). HEDEFE ULAŞILDI!\n"
                        f"Yol: {ok(yol)}  Maliyet: {en_iyi.g}",
                        _sma_fringe(yapraklar, hedef, bellek), secilen=en_iyi.ad,
                        ziyaret=genisletilen, fringe_dugumleri=[d.ad for d in yapraklar], yol=yol)
            return yol, en_iyi.g

        yapraklar.remove(en_iyi)
        genisletilen.append(en_iyi.ad)
        yol = en_iyi.yol()
        notlar = []
        ardillar = []
        for komsu, c in KOMSULAR[en_iyi.ad]:
            if komsu in yol:
                continue
            g2 = en_iyi.g + c
            if komsu != hedef and en_iyi.derinlik + 1 >= bellek - 1:
                f2 = SONSUZ
            else:
                f2 = max(en_iyi.f, g2 + h(komsu, hedef))
            cocuk = _SmaDugum(komsu, g2, f2, en_iyi)
            en_iyi.cocuklar.append(cocuk)
            yapraklar.append(cocuk)
            ardillar.append(komsu)
            if iz:
                notlar.append(f"  {komsu}: g={g2}, h={h(komsu, hedef)}, f={sayi(f2)}")

        if not en_iyi.cocuklar:
            en_iyi.f = SONSUZ
            yapraklar.append(en_iyi)
            if iz:
                notlar.append("  (ardıl yok -> f = ∞)")

        while _bellekteki_sayi(yapraklar) > bellek and len(yapraklar) > 1:
            kotu = max(yapraklar, key=lambda n: (n.f, -n.derinlik, n.sira))
            yapraklar.remove(kotu)
            e = kotu.ebeveyn
            if e is None:
                break
            e.cocuklar.remove(kotu)
            e.unutulan = min(e.unutulan, kotu.f)
            if iz:
                notlar.append(f"  BELLEK DOLU: en kötü yaprak {kotu.ad} (f={sayi(kotu.f)}) silindi, "
                              f"{e.ad} düğümü unutulan f={sayi(e.unutulan)} olarak hatırlıyor")
            if not e.cocuklar:
                e.f = e.unutulan
                e.unutulan = SONSUZ
                yapraklar.append(e)
                if iz:
                    notlar.append(f"  {e.ad} düğümünün bellekte çocuğu kalmadı -> f={sayi(e.f)} ile tekrar fringe'e döndü")

        if iz:
            iz.ekle(f"{en_iyi.ad} seçildi (g={en_iyi.g}, f={sayi(en_iyi.f)}) ve genişletildi.\n"
                    f"İncelenen ardıllar:\n" + "\n".join(notlar or ["  (ardıl yok)"]),
                    _sma_fringe(yapraklar, hedef, bellek), secilen=en_iyi.ad, ardillar=ardillar,
                    ziyaret=genisletilen, fringe_dugumleri=[d.ad for d in yapraklar], yol=yol)

    if iz:
        iz.ekle("Tüm yapraklar ∞ oldu (ya da fringe boşaldı): bu bellek sınırıyla ÇÖZÜM YOK.",
                _sma_fringe(yapraklar, hedef, bellek), ziyaret=genisletilen)
    return None, None


def _rbfs_fringe(yigin):
    satirlar = ["ARAMA YIĞINI (özyineleme seviyeleri) ve BEKLEYEN ALTERNATİFLER:"]
    for seviye, cerceve in enumerate(yigin):
        sirali = sorted(cerceve["ardillar"], key=lambda a: (a[0], a[1]))
        alt = ", ".join(f"{a[1]}(f={sayi(a[0])})" for a in sirali) or "(yok)"
        satirlar.append(f"  Seviye {seviye}: {cerceve['dugum']}   f_limit={sayi(cerceve['f_limit'])}")
        satirlar.append(f"      ardıllar/alternatifler: {alt}")
    if not yigin:
        satirlar.append("  (boş)")
    return "\n".join(satirlar)


def rbfs(baslangic, hedef, iz=None):
    yigin = []
    genisletilen = []

    def ara(dugum, yol, g, f, f_limit):
        if dugum == hedef:
            if iz:
                iz.ekle(f"{dugum} seçildi (f={f}). HEDEFE ULAŞILDI!\nYol: {ok(yol)}  Maliyet: {g}",
                        _rbfs_fringe(yigin), secilen=dugum, ziyaret=genisletilen, yol=yol)
            return yol, f

        ardillar = []
        for komsu, c in KOMSULAR[dugum]:
            if komsu in yol:
                continue
            g2 = g + c
            ardillar.append([max(g2 + h(komsu, hedef), f), komsu, g2])

        if not ardillar:
            if iz:
                iz.ekle(f"{dugum} genişletildi ama ardılı yok (çıkmaz) -> f = ∞ ile geri dönülüyor.",
                        _rbfs_fringe(yigin), secilen=dugum, ziyaret=genisletilen, yol=yol)
            return None, SONSUZ

        cerceve = {"dugum": dugum, "f_limit": f_limit, "ardillar": ardillar}
        yigin.append(cerceve)
        genisletilen.append(dugum)
        if iz:
            iz.ekle(f"{dugum} genişletildi (g={g}, f={f}, f_limit={sayi(f_limit)}).\n"
                    f"Ardıllar: " + ", ".join(f"{a[1]}(g={a[2]}, f={a[0]})" for a in ardillar),
                    _rbfs_fringe(yigin), secilen=dugum, ardillar=[a[1] for a in ardillar],
                    ziyaret=genisletilen, fringe_dugumleri=[a[1] for a in ardillar], yol=yol)

        while True:
            ardillar.sort(key=lambda a: (a[0], a[1]))
            en_iyi = ardillar[0]
            if en_iyi[0] > f_limit or en_iyi[0] == SONSUZ:
                if iz:
                    iz.ekle(f"{dugum} altında en iyi ardıl {en_iyi[1]} (f={sayi(en_iyi[0])}) > f_limit={sayi(f_limit)}.\n"
                            f"Bu daldan geri dönülüyor, {dugum} düğümünün yeni f değeri = {sayi(en_iyi[0])}.",
                            _rbfs_fringe(yigin), secilen=dugum, ziyaret=genisletilen,
                            fringe_dugumleri=[a[1] for a in ardillar], yol=yol)
                yigin.pop()
                return None, en_iyi[0]

            alternatif = ardillar[1][0] if len(ardillar) > 1 else SONSUZ
            yeni_limit = min(f_limit, alternatif)
            if iz:
                iz.ekle(f"{dugum} altında en iyi ardıl {en_iyi[1]} seçildi (f={en_iyi[0]}).\n"
                        f"En iyi alternatif f={sayi(alternatif)}, yeni f_limit = min({sayi(f_limit)}, {sayi(alternatif)}) "
                        f"= {sayi(yeni_limit)}",
                        _rbfs_fringe(yigin), secilen=en_iyi[1], ziyaret=genisletilen,
                        fringe_dugumleri=[a[1] for a in ardillar], yol=yol + [en_iyi[1]])

            sonuc, en_iyi[0] = ara(en_iyi[1], yol + [en_iyi[1]], en_iyi[2], en_iyi[0], yeni_limit)
            if sonuc is not None:
                yigin.pop()
                return sonuc, en_iyi[0]

    yol, _ = ara(baslangic, [baslangic], 0, h(baslangic, hedef), SONSUZ)
    if yol is None:
        if iz:
            iz.ekle("Tüm dallar ∞ değerine ulaştı: ÇÖZÜM YOK.", _rbfs_fringe(yigin), ziyaret=genisletilen)
        return None, None
    return yol, yol_maliyeti(yol)


ALGORITMA_ADLARI = ["UCS", "IDS", "BDS", "A*", "SMA*", "RBFS"]


def _fonksiyon(ad, bellek):
    if ad == "UCS":
        return ucs
    if ad == "IDS":
        return ids
    if ad == "BDS":
        return bds
    if ad == "A*":
        return a_star
    if ad == "SMA*":
        return lambda b, hd, iz=None: sma_star(b, hd, iz, bellek=bellek)
    if ad == "RBFS":
        return rbfs
    raise ValueError(ad)


def calistir(ad, baslangic, hedef, bellek=6, tekrar=200):
    fonk = _fonksiyon(ad, bellek)

    baslangic_zamani = time.perf_counter()
    for _ in range(tekrar):
        yol, maliyet = fonk(baslangic, hedef, None)
    sure = (time.perf_counter() - baslangic_zamani) / tekrar

    iz = Iz()
    fonk(baslangic, hedef, iz)

    return {"ad": ad, "yol": yol, "maliyet": maliyet, "sure": sure, "adimlar": iz.adimlar,
            "baslangic": baslangic, "hedef": hedef}
