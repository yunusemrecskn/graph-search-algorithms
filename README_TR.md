# Yapay Zekaya Giriş - 3. Proje (Arama Algoritmaları)

Yunus Emre Coşkun - 2021221055

Bu projede UCS, IDS, BDS, A*, SMA* ve RBFS algoritmalarını kodladım. Hepsi aynı graf üzerinde, aynı başlangıç ve hedef düğümüyle, aynı kenar maliyetleriyle çalışıyor. Dil olarak Python kullandım, arayüzü de Tkinter ile yaptım.

## Nasıl çalıştırılır

Proje klasöründe terminale şunu yazmak yeterli:

```
python main.py
```

Ekstra bir kütüphane kurmaya gerek yok, Python ile gelen kütüphaneleri kullandım. Arayüzü açmadan sadece sonuçları görmek isterseniz `python main.py --test` yazabilirsiniz.

## Dosyalar

- `main.py` : programı başlatıyor
- `graf.py` : graf burada; düğümler, kenarlar, maliyetler ve sezgisel fonksiyon
- `algoritmalar.py` : 6 algoritmanın kodları
- `arayuz.py` : arayüz ve karşılaştırma tablosu

## Graf hakkında

Grafta 11 düğüm var. Varsayılan olarak başlangıç S, hedef G. İsterseniz arayüzden başka bir başlangıç ya da hedef de seçebilirsiniz.

Sezgisel fonksiyon olarak düğümün hedefe kuş uçuşu mesafesini kullandım. Kenar maliyetlerini bu mesafeden küçük olmayacak şekilde verdim, böylece h hiçbir zaman gerçek maliyeti geçmiyor. A*, SMA* ve RBFS'de aynı h fonksiyonu kullanılıyor.

J düğümünü bilerek hiçbir yere bağlamadım. Hedef olarak J seçilince çözüm olmadığı durumu görülebiliyor.

## Kullanım

1. Yukarıdan algoritmayı, başlangıcı ve hedefi seçip "Çalıştır"a basıyoruz.
2. "İleri" / "Geri" butonlarıyla adım adım gidebiliyoruz, "Otomatik oynat" ile de adımlar kendiliğinden ilerliyor.
3. Renkler şöyle:
   - Turuncu: o adımda seçilen düğüm
   - Mavi: incelenen ardıllar
   - Sarı: fringe'de bekleyenler
   - Gri: daha önce genişletilenler
   - Yeşil çerçeve başlangıcı, kırmızı çerçeve hedefi gösteriyor.
4. Sağdaki kutuda her adımda fringe yazıyor. Her algoritmada fringe kendi mantığına göre gösteriliyor:
   - UCS: g değerleri
   - IDS: yığın ve derinlikler
   - A* ve SMA*: g, h ve f değerleri
   - RBFS: arama yığını ve bekleyen alternatifler
   - BDS: ileri ve geri fringe ayrı ayrı
5. Son adımda bulunan yol, toplam maliyet ve çalışma süresi alttaki kutuya yazılıyor. Çözüm yoksa "ÇÖZÜM YOK" çıkıyor.
6. "Hepsini Çalıştır" butonuna basınca BDS hariç 5 algoritmanın sonuçları bir tabloda gösteriliyor.

## Çalışma süresi

Süreyi ölçerken algoritmayı görselleştirmeden ayrı çalıştırdım. Algoritma ekrana hiçbir şey kaydetmeden 200 kere çalışıyor ve ortalama süre alınıyor. Bu yüzden adımlar arasında beklenen süre ölçüme karışmıyor.

## Sonuçlar (S'den G'ye)

| Algoritma | Bulunan yol | Toplam maliyet |
|---|---|---|
| UCS | S → B → D → F → G | 132 |
| IDS | S → C → F → G | 143 |
| A* | S → B → D → F → G | 132 |
| SMA* | S → B → D → F → G | 132 |
| RBFS | S → B → D → F → G | 132 |

IDS maliyete bakmadan en az kenarlı yolu bulduğu için 143 maliyetli yolu buldu. Diğer algoritmalar en ucuz yol olan 132'yi buldu. BDS de 132 buluyor ama ödevde istendiği için tabloya koymadım.
