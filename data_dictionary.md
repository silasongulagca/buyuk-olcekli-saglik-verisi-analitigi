# Proje 10: Büyük Ölçekli Sağlık Verisi Analitiği — Veri Sözlüğü (Data Dictionary)

**Kaynak Veri Seti:** CDC Behavioral Risk Factor Surveillance System (BRFSS 2015) — Diabetes Health Indicators  
**Ölçeklendirilen Boyutlar:** 253.680 | 1.000.000 | 5.000.000 kayıt (+%1 mükerrer kayıt ile 5.050.000 satır)  
**Depolama Formatları:** CSV vs. Apache Parquet (Snappy sıkıştırma)

| Sütun Adı | Veri Tipi | Açıklama | Geçerli Değer Aralığı / Kodlama | Veri Kalitesi & Gizlilik Notu (Veracity / PII) |
| :--- | :--- | :--- | :--- | :--- |
| `Patient_ID` | `String` | Sentetik tekil hasta kimlik numarası | `PAT_0000001` – `PAT_5000000` | **PII (Yarı-Tanımlayıcı):** Öğrenci 5 anonimleştirecek. %1 mükerrer (duplicate) kayıt içerir. |
| `Diabetes_binary` | `Float64` | Hedef değişken (Diyabet durumu) | `0.0`: Sağlıklı, `1.0`: Prediyabet veya Diyabet | Öğrenci 4'ün sınıflandırma modelindeki hedef (target) değişkendir. |
| `HighBP` | `Float64` | Yüksek tansiyon tanısı | `0.0`: Yok, `1.0`: Var | İkili (binary) klinik risk faktörü. |
| `HighChol` | `Float64` | Yüksek kolesterol tanısı | `0.0`: Yok, `1.0`: Var | İkili (binary) klinik risk faktörü. |
| `CholCheck` | `Float64` | Son 5 yılda kolesterol kontrolü | `0.0`: Hayır, `1.0`: Evet | Koruyucu sağlık hizmeti erişim göstergesi. |
| `BMI` | `Float64` | Vücut Kitle İndeksi ($kg/m^2$) | Normal aralık: `12.0` – `65.0` | **Veracity Test Alanı:** %5 `NaN` (eksik) ve %2 `-99.0` (hatalı sensör/giriş) içerir. |
| `Smoker` | `Float64` | Hayatında en az 100 sigara içme durumu | `0.0`: Hayır, `1.0`: Evet | Davranışsal risk faktörü. |
| `Stroke` | `Float64` | İnme (felç) geçmişi | `0.0`: Hayır, `1.0`: Evet | Kardiyovasküler komorbidite göstergesi. |
| `HeartDiseaseorAttack` | `Float64` | Koroner kalp hastalığı veya kalp krizi | `0.0`: Hayır, `1.0`: Evet | Kardiyovasküler komorbidite göstergesi. |
| `PhysActivity` | `Float64` | Son 30 günde fiziksel aktivite | `0.0`: Hayır, `1.0`: Evet | Yaşam tarzı değişkeni. |
| `Fruits` | `Float64` | Günde en az 1 kez meyve tüketimi | `0.0`: Hayır, `1.0`: Evet | Beslenme alışkanlığı göstergesi. |
| `Veggies` | `Float64` | Günde en az 1 kez sebze tüketimi | `0.0`: Hayır, `1.0`: Evet | Beslenme alışkanlığı göstergesi. |
| `HvyAlcoholConsump` | `Float64` | Ağır alkol tüketimi | `0.0`: Hayır, `1.0`: Evet | Davranışsal risk faktörü. |
| `AnyHealthcare` | `Float64` | Herhangi bir sağlık güvencesi varlığı | `0.0`: Yok, `1.0`: Var | Sosyoekonomik sağlık erişimi. |
| `NoDocbcCost` | `Float64` | Maddi sebeple doktora gidememe durumu | `0.0`: Hayır, `1.0`: Evet | Sosyoekonomik engel göstergesi. |
| `GenHlth` | `Float64` | Öznel genel sağlık değerlendirmesi | `1.0` (Mükemmel) – `5.0` (Kötü) | Sıralı (ordinal) sağlık skoru. |
| `MentHlth` | `Float64` | Son 30 günde ruh sağlığının kötü olduğu gün sayısı | `0.0` – `30.0` gün | Sayısal süre değişkeni. |
| `PhysHlth` | `Float64` | Son 30 günde fiziksel sağlığın kötü olduğu gün sayısı | `0.0` – `30.0` gün | Sayısal süre değişkeni. |
| `DiffWalk` | `Float64` | Yürüme veya merdiven çıkmada ciddi zorluk | `0.0`: Hayır, `1.0`: Evet | Fiziksel kısıtlılık göstergesi. |
| `Sex` | `Float64` | Biyolojik cinsiyet | `0.0`: Kadın, `1.0`: Erkek | Demografik değişken (Quasi-identifier). |
| `Age` | `Float64` | 13 seviyeli yaş grubu kategorisi | `1.0` (18-24) – `13.0` (80+) | **Quasi-Identifier:** Öğrenci 5 k-anonimlik için genelleştirme yapabilir. |
| `Education` | `Float64` | Eğitim seviyesi kodu | `1.0` (Okul yok) – `6.0` (Üniversite mezunu) | Sosyoekonomik gösterge. |
| `Income` | `Float64` | Gelir seviyesi kodu | `1.0` (<$10k) – `8.0` (>$75k) | Sosyoekonomik gösterge. |
| `Record_Date` | `Date` | Sentetik muayene / kayıt tarihi | `2020-01-01` – `2025-12-31` | Öğrenci 3'ün zaman serisi/pencere (window) sorguları için eklendi. |
| `Region` | `String` | Hastanın kayıtlı olduğu coğrafi bölge | `Marmara`, `Ic_Anadolu`, `Ege`, vb. | Öğrenci 3'ün grup bazlı Spark agregasyonları için eklendi. |