# Proje 10 · Öğrenci 2 · Veri Kalitesi Raporu

Dec 1, 2026 · @Muhmmed

Ham veride kirlilik tek bir sütunda (BMI) ve kopyalanmış satırlarda yoğunlaşıyor; temizlik sonrası 235.869 satır (%92,1) kaldı ve verinin dağılımı korundu.

## 1. Veri seti

Veri, CDC BRFSS 2015 anketinden türetilen "Diabetes Health Indicators" veri setidir (orijinali 253.680 satır). Öğrenci 1'in teslim ettiği ham dosya `health_data_253680.parquet`, 256.217 satır ve 25 sütundan oluşur.

Hedef değişken `Diabetes_binary` (0/1). Sağlık göstergelerinin çoğu 0/1 kodludur; `GenHlth` (1–5), `Age` (1–13), `Education` (1–6) ve `Income` (1–8) sıralı kodlardır. `BMI` sayısal, `MentHlth` ve `PhysHlth` son 30 günde kaç günün kötü geçtiğini gösterir (0–30).

`Patient_ID`, `Record_Date` (2020–2025) ve `Region` (Türkiye'nin 7 bölgesi) sütunları orijinal veride yoktur; Öğrenci 1 tarafından eklenmiştir.

## 2. Yöntem

Analiz Google Colab üzerinde PySpark ile yapıldı; rastgelelik içeren işlemlerde tohum 42 kullanıldı. Veri profili, temizlikten önce şu kontrollerle çıkarıldı:

- **Eksik değerler:** açık eksikler (`null`) ve gizli eksik kodları (negatif değerler, ör. `-99`) ayrı ayrı sayıldı.
- **Değer aralıkları:** her sütunun en küçük, en büyük ve farklı değer sayısı kontrol edildi.
- **Tekrar eden kayıtlar:** üç tanımla sayıldı: tüm sütunlarda birebir tekrar, tekrar eden `Patient_ID` ve sadece sağlık sütunlarında tekrar.
- **Uç değerler:** BMI'ın çeyrekleri ve %99'luk dilimi hesaplandı.
- **Mantık tutarsızlıkları:** `CholCheck` ile `HighChol` arasındaki çelişki kontrol edildi.
- **Eksiklerin rastgeleliği:** BMI'ı eksik olan ve olmayan gruplar diyabet oranı, yaş ve genel sağlık açısından karşılaştırıldı.

## 3. Bulgular

BMI dışındaki 21 sağlık sütununda eksik veya aralık dışı değer yoktur; tüm sorunlar aşağıdaki tabloda toplanmıştır.

| Sorun | Sütun | Satır | Oran |
| --- | --- | --- | --- |
| Açık eksik (`null`) | BMI | 12.545 | %4,90 |
| Gizli eksik (`-99`) | BMI | 5.178 | %2,02 |
| Birebir tekrar eden satır | Tümü | 2.537 | %0,99 |
| Geçersiz uç değer (> 80) | BMI | 255 | %0,10 |
| Mantık tutarsızlığı (`CholCheck = 0`, `HighChol = 1`) | İki sütun | 1.996 | %0,78 |

**Eksikler.** BMI'da toplam 17.723 satır (%6,92) eksiktir. Eksikler iki farklı biçimde kodlanmıştır; `-99` negatif olamayacak bir ölçüde kullanılan gizli eksik kodudur.

**Tekrarlar.** Birebir tekrar sayısı ile tekrar eden `Patient_ID` sayısı aynıdır (2.537). Bu, satırların ID'leriyle birlikte kopyalandığını gösterir. Sadece sağlık sütunlarına bakıldığında 25.585 tekrar görünür; ancak sütunların çoğu 0/1 olduğundan farklı kişilerin aynı cevapları vermesi doğaldır ve bu satırlar hata sayılmamıştır.

**Uç değerler.** Geçerli BMI değerlerinin çeyrekleri 24 / 27 / 31, %99'luk dilimi 49'dur. En büyük değer 98'dir. 80 üstündeki 255 değer dağılımın geri kalanından çok uzaktır ve tıbben gerçekçi değildir; bu değerler orijinal BRFSS verisinde de bulunur.

**Eksiklerin rastgeleliği.** BMI'ı eksik olan ve olmayan gruplar neredeyse aynıdır. Bu, eksiklerin tamamen rastgele (MCAR) olduğunu ve silinmelerinin sonuçları yanlı hale getirmeyeceğini gösterir.

| Grup | Satır | Diyabet oranı | Ort. yaş kodu | Ort. genel sağlık |
| --- | --- | --- | --- | --- |
| BMI eksik | 17.723 | 0,141 | 8,06 | 2,51 |
| BMI mevcut | 238.494 | 0,139 | 8,03 | 2,51 |

**Diğer gözlemler.** `Region` her bölgede yaklaşık 36.500 satırla, `Record_Date` her yılda benzer sayıda kayıtla eşit dağılmıştır. Diyabet oranı bölgeler arasında değişmez; bu sütunlar teknik olarak temizdir ancak rastgele atanmış görünmektedir.

## 4. Kararlar ve gerekçeler

BMI'ı eksik veya geçersiz olan satırlar ile kopyalanmış satırlar silindi; diğer bulgulara dokunulmadı.

| Sorun | Karar | Gerekçe |
| --- | --- | --- |
| Birebir tekrar eden 2.537 satır | Sil | Tüm sütunlar ve ID aynı; açık bir kopyalama hatası |
| BMI = `-99` | `null`'a çevir | Gizli eksik kodu; önce tüm eksikler tek biçime getirildi |
| BMI > 80 | `null`'a çevir | Tıbben gerçekçi değil; %99'luk dilim 49 |
| BMI `null` (toplam 17.811) | Satırı sil | Eksikler rastgele; silmek yanlılık yaratmaz ve veri yeterince büyük |
| Sağlık sütunlarında 25.585 tekrar | Dokunma | Farklı kişiler; 0/1 sütunlarda aynı cevaplar doğal |
| 1.996 kolesterol tutarsızlığı | Dokunma, raporla | Kesin hata değil; kişi 5 yıldan önce ölçtürmüş olabilir |
| `double` tipler | `int`'e çevir (BMI hariç) | Değerler tamsayı; BMI sentetik veride ondalıklı |
| `Region`, `Record_Date` | Dokunma, raporla | Temiz; ancak gerçek örüntü taşımıyor |

BMI eksiklerini medyanla doldurmak da değerlendirildi. Bu seçenek satırları korur, ama 27 değerinde yapay bir yığılma yaratır ve BMI'ın diyabetle ilişkisini zayıflatır. Eksikler rastgele olduğu için silme tercih edildi.

Temizlik, `ogrenci2_veri_kalitesi/temizlik.py` dosyasındaki `temizle(df, bmi_ust_sinir=80, raporla=False)` fonksiyonuyla yapılır. Fonksiyon dosya yolu değil Spark DataFrame alır; böylece ham, sentetik ve anonim veriye aynı şekilde uygulanabilir.

## 5. Sonuç ve doğrulama

Temiz veri 235.869 satırdır ve `temiz_veri.parquet` olarak Drive'daki ortak veri klasörüne kaydedildi. Satırlar 256.217'den önce tekrarların silinmesiyle 253.680'e, sonra geçersiz BMI'ların silinmesiyle 235.869'a indi; ham verinin %92,1'i korundu.

Temiz veride hiçbir sütunda `null`, negatif BMI, 80 üstü BMI, birebir tekrar veya tekrar eden `Patient_ID` kalmadı. Dosya diskten geri okunduğunda satır sayısı ve şema aynı çıktı.

Temizlik verinin dağılımını bozmadı:

| Veri | BMI ortalama | BMI medyan | BMI std. sapma | Diyabet oranı |
| --- | --- | --- | --- | --- |
| Ham (geçerli BMI'lar) | 28,38 | 27,0 | 6,59 | 0,1392 |
| Temiz | 28,32 | 27,0 | 6,32 | 0,1392 |

Ortalama, medyan ve diyabet oranı değişmedi. Standart sapmadaki küçük düşüş, 80 üstü uç değerlerin çıkarılmasından kaynaklanır.

Temiz veride `BMI` `double`, `Patient_ID` ve `Region` metin, `Record_Date` tarih, diğer 21 sütun `int` tipindedir.

## 6. Diğer öğrencilere notlar

- **Öğrenci 3 (Spark sorguları):** `Region` ve `Record_Date` eşit ve rastgele dağılmış görünüyor. Bölge ve zaman bazlı sorgular teknik olarak çalışır ama gerçek bir örüntü göstermeyecektir; yorum yaparken bunu belirtmek gerekir.
- **Öğrenci 4 (risk modeli):** Hedef değişken dengesizdir (diyabet oranı %13,9); doğruluk yerine F1 ve ROC-AUC daha anlamlıdır. BMI `double`, diğer özellikler `int` tipindedir.
- **Öğrenci 5 (gizlilik ve ölçek):** Temiz veri üretmek için fonksiyon içe aktarılır: `from temizlik import temizle` ve `temiz_df = temizle(df)`. Süre ölçerken `raporla=False` (varsayılan) kalmalıdır; `True` her adımda satır sayar ve süreyi şişirir. Fonksiyon 1 milyon satırlık sentetik veride test edildi ve doğru çalıştı.

## 7. Sınırlılıklar ve ek gözlem

**Sınırlılıklar.** BMI için 80 üst sınırı bir yargı kararıdır; sınır parametre olarak değiştirilebilir. Kolesterol tutarsızlığı bu veriyle doğrulanamaz. Orijinal BRFSS verisindeki "bilmiyorum / cevap yok" kodları veri seti hazırlanırken zaten çıkarıldığı için bu raporda görünmez.

**Ek gözlem: sentetik verilerde kirlilik.** Öğrenci 1'in sentetik dosyaları da aynı profille incelendi. Kirlilik oranı veri büyüdükçe sabit kalıyor: hatalı satır sayısı büyüyor, ama oranı değişmiyor. Bu, araştırma sorusundaki "kirli veri büyüdükçe hatalar da büyüyor mu?" sorusuna doğrudan katkıdır.

| Veri | Satır | Büyüklük | Birebir tekrar | BMI toplam eksik | BMI > 80 |
| --- | --- | --- | --- | --- | --- |
| Ham | 256.217 | 1x | %1,0 | %6,9 | 255 |
| Sentetik 1 | 1.010.000 | \~4x | %1,0 | %6,9 | 1.029 |
| Sentetik 2 | 5.050.000 | \~20x | %1,0 | %6,9 | 5.129 |

Sentetik verilerde değişkenler arası ilişkiler korunmuştur (ör. diyabet–BMI korelasyonu 0,216 / 0,218 / 0,217). İki fark not edilmelidir: sentetik veride BMI ondalıklıdır (ham veride tamsayı), ve büyüklükler plandaki 2x / 4x / 8x ile uyuşmaz.
