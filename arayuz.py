import tkinter as tk
from tkinter import ttk

from graf import (DUGUMLER, KENARLAR, VARSAYILAN_BASLANGIC, VARSAYILAN_HEDEF, h)
from algoritmalar import ALGORITMA_ADLARI, calistir, ok

RENK_NORMAL = "#ffffff"
RENK_ZIYARET = "#c9c9c9"
RENK_FRINGE = "#fff3b0"
RENK_ARDIL = "#8ecae6"
RENK_SECILEN = "#fb8500"
RENK_BASLANGIC = "#2a9d34"
RENK_HEDEF = "#d62828"
RENK_KENAR = "#9a9a9a"
RENK_AKTIF_YOL = "#fb8500"
RENK_COZUM = "#2a9d34"

TABLO_ALGORITMALARI = ["UCS", "IDS", "A*", "SMA*", "RBFS"]

CANVAS_G, CANVAS_Y = 720, 560
YARICAP = 22


def piksel(dugum):
    x, y = DUGUMLER[dugum]
    return 60 + x * 6.0, 50 + (100 - y) * 4.6


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Arama Algoritmaları - Yapay Zekâya Giriş 3. Proje")
        kok.geometry("1380x800")
        kok.minsize(1200, 720)

        self.sonuc = None
        self.adimlar = []
        self.adim_no = 0
        self.oynuyor = False
        self.tablo_sonuclari = {}
        self.tablo_penceresi = None

        self._arayuzu_kur()
        self._grafi_ciz()
        self._ekrani_temizle()

    def _arayuzu_kur(self):
        sol = tk.Frame(self.kok)
        sol.pack(side="left", fill="both", padx=8, pady=8)
        sag = tk.Frame(self.kok)
        sag.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(sol, width=CANVAS_G, height=CANVAS_Y, bg="white",
                                highlightthickness=1, highlightbackground="#bbbbbb")
        self.canvas.pack()
        self._lejant(sol)

        ust = tk.LabelFrame(sag, text="Ayarlar", padx=6, pady=6)
        ust.pack(fill="x")

        tk.Label(ust, text="Algoritma:").grid(row=0, column=0, sticky="w")
        self.algoritma = tk.StringVar(value="UCS")
        ttk.Combobox(ust, textvariable=self.algoritma, values=ALGORITMA_ADLARI,
                     state="readonly", width=8).grid(row=0, column=1, padx=4)

        dugumler = sorted(DUGUMLER)
        tk.Label(ust, text="Başlangıç:").grid(row=0, column=2, sticky="w")
        self.baslangic = tk.StringVar(value=VARSAYILAN_BASLANGIC)
        cb1 = ttk.Combobox(ust, textvariable=self.baslangic, values=dugumler, state="readonly", width=4)
        cb1.grid(row=0, column=3, padx=4)

        tk.Label(ust, text="Hedef:").grid(row=0, column=4, sticky="w")
        self.hedef = tk.StringVar(value=VARSAYILAN_HEDEF)
        cb2 = ttk.Combobox(ust, textvariable=self.hedef, values=dugumler, state="readonly", width=4)
        cb2.grid(row=0, column=5, padx=4)
        cb1.bind("<<ComboboxSelected>>", lambda e: self._problem_degisti())
        cb2.bind("<<ComboboxSelected>>", lambda e: self._problem_degisti())

        tk.Label(ust, text="SMA* bellek:").grid(row=0, column=6, sticky="w")
        self.bellek = tk.IntVar(value=6)
        tk.Spinbox(ust, from_=3, to=15, textvariable=self.bellek, width=4,
                   command=self._problem_degisti).grid(row=0, column=7, padx=4)

        tk.Button(ust, text="Çalıştır", bg="#219ebc", fg="white", width=10,
                  command=self.calistir).grid(row=0, column=8, padx=6)

        adim = tk.LabelFrame(sag, text="Adım adım görselleştirme", padx=6, pady=6)
        adim.pack(fill="x", pady=(6, 0))
        tk.Button(adim, text="|◀ Başa", width=8, command=lambda: self.adima_git(0)).pack(side="left", padx=2)
        tk.Button(adim, text="◀ Geri", width=8, command=lambda: self.adima_git(self.adim_no - 1)).pack(side="left", padx=2)
        tk.Button(adim, text="İleri ▶", width=8, command=lambda: self.adima_git(self.adim_no + 1)).pack(side="left", padx=2)
        tk.Button(adim, text="Sona ▶|", width=8, command=lambda: self.adima_git(len(self.adimlar) - 1)).pack(side="left", padx=2)
        self.oynat_btn = tk.Button(adim, text="▶ Otomatik oynat", width=15, command=self.oynat_durdur)
        self.oynat_btn.pack(side="left", padx=6)
        tk.Label(adim, text="Hız (ms):").pack(side="left")
        self.hiz = tk.IntVar(value=800)
        tk.Scale(adim, from_=150, to=2000, orient="horizontal", variable=self.hiz,
                 length=130, showvalue=True).pack(side="left")
        self.adim_etiket = tk.Label(sag, text="", font=("Segoe UI", 11, "bold"), anchor="w")
        self.adim_etiket.pack(fill="x", pady=(6, 0))

        metin_cerceve = tk.Frame(sag)
        metin_cerceve.pack(fill="both", expand=True)
        self.metin = tk.Text(metin_cerceve, font=("Consolas", 10), wrap="word", height=20)
        kaydirma = tk.Scrollbar(metin_cerceve, command=self.metin.yview)
        self.metin.configure(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")
        self.metin.pack(side="left", fill="both", expand=True)
        self.metin.tag_configure("baslik", font=("Consolas", 10, "bold"), foreground="#023047")
        self.metin.tag_configure("fringe", foreground="#6a040f")

        sonuc = tk.LabelFrame(sag, text="Sonuç (algoritma tamamlandığında)", padx=6, pady=6)
        sonuc.pack(fill="x", pady=(6, 0))
        self.yol_etiket = tk.Label(sonuc, text="", anchor="w", font=("Segoe UI", 11))
        self.yol_etiket.pack(fill="x")
        self.maliyet_etiket = tk.Label(sonuc, text="", anchor="w", font=("Segoe UI", 11))
        self.maliyet_etiket.pack(fill="x")
        self.sure_etiket = tk.Label(sonuc, text="", anchor="w", font=("Segoe UI", 11))
        self.sure_etiket.pack(fill="x")

        alt = tk.Frame(sag)
        alt.pack(fill="x", pady=(6, 0))
        tk.Button(alt, text="Hepsini Çalıştır", bg="#023047", fg="white", width=16,
                  command=self.hepsini_calistir).pack(side="left", padx=2)
        tk.Button(alt, text="Karşılaştırma Tablosu", width=20,
                  command=self.tabloyu_ac).pack(side="left", padx=2)

    def _lejant(self, ust):
        lej = tk.Frame(ust)
        lej.pack(fill="x", pady=(6, 0))
        ogeler = [(RENK_SECILEN, "Seçilen düğüm"), (RENK_ARDIL, "İncelenen ardıllar"),
                  (RENK_FRINGE, "Fringe'de bekleyen"), (RENK_ZIYARET, "Genişletilmiş")]
        for renk, yazi in ogeler:
            c = tk.Canvas(lej, width=18, height=18, highlightthickness=0)
            c.create_oval(2, 2, 16, 16, fill=renk, outline="black")
            c.pack(side="left")
            tk.Label(lej, text=yazi).pack(side="left", padx=(2, 10))
        lej2 = tk.Frame(ust)
        lej2.pack(fill="x")
        for renk, yazi in [(RENK_BASLANGIC, "Başlangıç (yeşil çerçeve)"), (RENK_HEDEF, "Hedef (kırmızı çerçeve)")]:
            c = tk.Canvas(lej2, width=18, height=18, highlightthickness=0)
            c.create_oval(2, 2, 16, 16, fill="white", outline=renk, width=3)
            c.pack(side="left")
            tk.Label(lej2, text=yazi).pack(side="left", padx=(2, 10))
        tk.Label(lej2, text="Turuncu çizgi: seçilen düğüme giden yol   Yeşil kalın çizgi: bulunan çözüm",
                 fg="#555555").pack(side="left")

    def _grafi_ciz(self):
        c = self.canvas
        c.delete("all")
        self.kenar_id = {}
        self.daire_id = {}
        self.h_id = {}

        for a, b, maliyet in KENARLAR:
            x1, y1 = piksel(a)
            x2, y2 = piksel(b)
            self.kenar_id[frozenset((a, b))] = c.create_line(x1, y1, x2, y2, fill=RENK_KENAR, width=2)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            c.create_rectangle(mx - 13, my - 9, mx + 13, my + 9, fill="white", outline="")
            c.create_text(mx, my, text=str(maliyet), font=("Segoe UI", 10, "bold"), fill="#333333")

        for d in DUGUMLER:
            x, y = piksel(d)
            self.daire_id[d] = c.create_oval(x - YARICAP, y - YARICAP, x + YARICAP, y + YARICAP,
                                             fill=RENK_NORMAL, outline="black", width=2)
            c.create_text(x, y, text=d, font=("Segoe UI", 13, "bold"))
            self.h_id[d] = c.create_text(x, y + YARICAP + 10, text="", font=("Segoe UI", 9), fill="#7b2cbf")

        c.create_text(10, CANVAS_Y - 12, anchor="w", fill="#7b2cbf", font=("Segoe UI", 9),
                      text="Mor: h(n) = hedefe kuş uçuşu mesafe (A*, SMA*, RBFS aynı h'yi kullanır)   "
                           "J düğümü bağlantısızdır (çözüm yok örneği)")
        self._h_guncelle()

    def _h_guncelle(self):
        hedef = self.hedef.get()
        for d in DUGUMLER:
            self.canvas.itemconfigure(self.h_id[d], text=f"h={h(d, hedef)}")

    def _renkleri_sifirla(self):
        for d in DUGUMLER:
            self.canvas.itemconfigure(self.daire_id[d], fill=RENK_NORMAL, outline="black", width=2)
        for k in self.kenar_id.values():
            self.canvas.itemconfigure(k, fill=RENK_KENAR, width=2)

    def _yolu_boya(self, yol, renk, kalinlik):
        for i in range(len(yol) - 1):
            k = self.kenar_id.get(frozenset((yol[i], yol[i + 1])))
            if k:
                self.canvas.itemconfigure(k, fill=renk, width=kalinlik)

    def _cerceveleri_ciz(self):
        self.canvas.itemconfigure(self.daire_id[self.baslangic.get()], outline=RENK_BASLANGIC, width=5)
        self.canvas.itemconfigure(self.daire_id[self.hedef.get()], outline=RENK_HEDEF, width=5)

    def _ekrani_temizle(self):
        self.durdur()
        self.adimlar = []
        self.adim_no = 0
        self.sonuc = None
        self._renkleri_sifirla()
        self._cerceveleri_ciz()
        self.metin.config(state="normal")
        self.metin.delete("1.0", "end")
        self.metin.insert("end", "Bir algoritma seçip 'Çalıştır' butonuna basın.\n\n"
                                 "Sonra 'İleri ▶' ile adım adım ilerleyebilir veya 'Otomatik oynat' "
                                 "ile adımları sırayla izleyebilirsiniz.")
        self.metin.config(state="disabled")
        self.adim_etiket.config(text="")
        self.yol_etiket.config(text="Bulunan yol: -", fg="black")
        self.maliyet_etiket.config(text="Toplam yol maliyeti: -")
        self.sure_etiket.config(text="Çalışma süresi: -")

    def _problem_degisti(self):
        self._h_guncelle()
        self.tablo_sonuclari = {}
        self._tabloyu_yenile()
        self._ekrani_temizle()

    def calistir(self, ad=None):
        ad = ad or self.algoritma.get()
        self._ekrani_temizle()
        self.sonuc = calistir(ad, self.baslangic.get(), self.hedef.get(), bellek=self.bellek.get())
        self.adimlar = self.sonuc["adimlar"]
        if ad in TABLO_ALGORITMALARI:
            self.tablo_sonuclari[ad] = self.sonuc
            self._tabloyu_yenile()
        self.adima_git(0)

    def adima_git(self, no):
        if not self.adimlar:
            return
        no = max(0, min(no, len(self.adimlar) - 1))
        self.adim_no = no
        adim = self.adimlar[no]
        son_adim = (no == len(self.adimlar) - 1)

        self._renkleri_sifirla()
        for d in adim["ziyaret"]:
            self.canvas.itemconfigure(self.daire_id[d], fill=RENK_ZIYARET)
        for d in adim["fringe_dugumleri"]:
            self.canvas.itemconfigure(self.daire_id[d], fill=RENK_FRINGE)
        for d in adim["ardillar"]:
            self.canvas.itemconfigure(self.daire_id[d], fill=RENK_ARDIL)
        if adim["secilen"]:
            self.canvas.itemconfigure(self.daire_id[adim["secilen"]], fill=RENK_SECILEN)
        self._yolu_boya(adim["yol"], RENK_AKTIF_YOL, 4)
        if son_adim and self.sonuc["yol"]:
            self._yolu_boya(self.sonuc["yol"], RENK_COZUM, 7)
        self._cerceveleri_ciz()

        self.adim_etiket.config(text=f"{self.sonuc['ad']}  |  {self.sonuc['baslangic']} → {self.sonuc['hedef']}"
                                     f"  |  Adım {no + 1} / {len(self.adimlar)}")
        self.metin.config(state="normal")
        self.metin.delete("1.0", "end")
        self.metin.insert("end", f"ADIM {no + 1}\n", "baslik")
        self.metin.insert("end", adim["aciklama"] + "\n\n")
        if adim["fringe"]:
            self.metin.insert("end", adim["fringe"] + "\n", "fringe")
        self.metin.config(state="disabled")

        if son_adim:
            self._sonucu_yaz()
        else:
            self.yol_etiket.config(text="Bulunan yol: (arama devam ediyor...)", fg="black")
            self.maliyet_etiket.config(text="Toplam yol maliyeti: -")
            self.sure_etiket.config(text="Çalışma süresi: -")

    def _sonucu_yaz(self):
        s = self.sonuc
        if s["yol"]:
            self.yol_etiket.config(text=f"Bulunan yol: {ok(s['yol'])}", fg="#1b5e20")
            self.maliyet_etiket.config(text=f"Toplam yol maliyeti: {s['maliyet']}")
        else:
            self.yol_etiket.config(text=f"ÇÖZÜM YOK: {s['baslangic']} düğümünden {s['hedef']} düğümüne yol bulunamadı.",
                                   fg="#d62828")
            self.maliyet_etiket.config(text="Toplam yol maliyeti: -")
        self.sure_etiket.config(text=f"Çalışma süresi: {s['sure']:.6f} s   "
                                     f"(görselleştirme ve bekleme süreleri dahil değil)")

    def oynat_durdur(self):
        if self.oynuyor:
            self.durdur()
        else:
            if not self.adimlar:
                self.calistir()
            if self.adim_no >= len(self.adimlar) - 1:
                self.adima_git(0)
            self.oynuyor = True
            self.oynat_btn.config(text="❚❚ Durdur")
            self._oynat_adim()

    def _oynat_adim(self):
        if not self.oynuyor:
            return
        if self.adim_no >= len(self.adimlar) - 1:
            self.durdur()
            return
        self.adima_git(self.adim_no + 1)
        self.kok.after(self.hiz.get(), self._oynat_adim)

    def durdur(self):
        self.oynuyor = False
        if hasattr(self, "oynat_btn"):
            self.oynat_btn.config(text="▶ Otomatik oynat")

    def hepsini_calistir(self):
        for ad in ALGORITMA_ADLARI:
            self.calistir(ad)
        self.adima_git(len(self.adimlar) - 1)
        self.tabloyu_ac()

    def tabloyu_ac(self):
        if self.tablo_penceresi is not None and self.tablo_penceresi.winfo_exists():
            self.tablo_penceresi.lift()
            self._tabloyu_yenile()
            return
        p = tk.Toplevel(self.kok)
        p.title("Toplu Karşılaştırma (BDS hariç)")
        p.geometry("860x280")
        self.tablo_penceresi = p
        self.tablo_baslik = tk.Label(p, font=("Segoe UI", 11, "bold"))
        self.tablo_baslik.pack(pady=6)
        stil = ttk.Style(p)
        stil.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        stil.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        kolonlar = ("alg", "yol", "maliyet", "sure")
        self.tablo = ttk.Treeview(p, columns=kolonlar, show="headings", height=5)
        for k, baslik, gen in [("alg", "Algoritma", 100), ("yol", "Bulunan yol", 360),
                               ("maliyet", "Toplam yol maliyeti", 160), ("sure", "Çalışma süresi (s)", 160)]:
            self.tablo.heading(k, text=baslik)
            self.tablo.column(k, width=gen, anchor="w" if k == "yol" else "center")
        self.tablo.pack(fill="both", expand=True, padx=10)
        tk.Label(p, text="Henüz çalıştırılmayan algoritmalar '-' olarak görünür. "
                         "'Hepsini Çalıştır' tüm tabloyu doldurur.", fg="#555555").pack(pady=4)
        self._tabloyu_yenile()

    def _tabloyu_yenile(self):
        if self.tablo_penceresi is None or not self.tablo_penceresi.winfo_exists():
            return
        self.tablo_baslik.config(text=f"Problem: {self.baslangic.get()} → {self.hedef.get()}   "
                                      f"(SMA* bellek = {self.bellek.get()})")
        self.tablo.delete(*self.tablo.get_children())
        for ad in TABLO_ALGORITMALARI:
            s = self.tablo_sonuclari.get(ad)
            if s is None:
                satir = (ad, "-", "-", "-")
            elif s["yol"] is None:
                satir = (ad, "Çözüm yok", "-", f"{s['sure']:.6f}")
            else:
                satir = (ad, ok(s["yol"]), s["maliyet"], f"{s['sure']:.6f}")
            self.tablo.insert("", "end", values=satir)


def baslat():
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()
