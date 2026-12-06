import sys

from algoritmalar import ALGORITMA_ADLARI, calistir, ok
from graf import VARSAYILAN_BASLANGIC, VARSAYILAN_HEDEF


def test(baslangic=VARSAYILAN_BASLANGIC, hedef=VARSAYILAN_HEDEF):
    print(f"Problem: {baslangic} -> {hedef}")
    print(f"{'Algoritma':<10}{'Bulunan yol':<28}{'Toplam yol maliyeti':<22}{'Çalışma süresi (s)'}")
    print("-" * 80)
    for ad in ALGORITMA_ADLARI:
        s = calistir(ad, baslangic, hedef)
        yol = ok(s["yol"]) if s["yol"] else "Çözüm yok"
        maliyet = s["maliyet"] if s["yol"] else "-"
        print(f"{ad:<10}{yol:<28}{str(maliyet):<22}{s['sure']:.6f}")
    print()


if __name__ == "__main__":
    if "--test" in sys.argv:
        test()
        test("S", "J")
    else:
        from arayuz import baslat
        baslat()
