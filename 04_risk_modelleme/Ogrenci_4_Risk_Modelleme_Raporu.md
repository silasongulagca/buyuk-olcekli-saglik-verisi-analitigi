# Proje 10 · Öğrenci 4 · Diyabet Risk Tahmini ve Ölçeklenebilirlik Analizi

Bu modül, CDC BRFSS 2015 sağlık göstergeleri veri seti üzerinde diyabet riskini tahmin eden makine öğrenmesi modellerini, veri kalitesinin (veracity) model başarısına etkisini ve büyük ölçekli (235K → 1M → 5M) verilerde eğitim performansını inceler.

---

## 1. Yöntem ve Algoritma Seçimi

- **Algoritmalar:** Deneysel analiz ve ölçeklenebilirlik testlerinde hızı, düşük bellek tüketimi ve eksik (`NaN`) değerleri doğrudan işleyebilme yeteneği nedeniyle **LightGBM (`LGBMClassifier`)** kullanılmıştır. Ayrıca Öğrenci 5'in kendi deney hattında doğrudan çağırabilmesi için **PySpark MLlib (`GBTClassifier` ve `RandomForestClassifier`)** tabanlı parametrik `egit()` fonksiyonu yazılmıştır.
- **Sınıf Dengesizliği Yönetimi:** Veri setinde diyabet oranı **%13,9** olduğu için modelin hasta sınıfını gözden kaçırmasını önlemek amacıyla `class_weight="balanced"` parametresi ve katmanlı örnekleme (`stratify=y`, %80 Eğitim / %20 Test, `seed=42`) uygulanmıştır.
- **Özellik Hazırlığı:** Kimlik ve rastgele tarih bilgisi içeren `Patient_ID` ile `Record_Date` sütunları modelden çıkarılmış; kategorik `Region` sütunu One-Hot Encoding ile sayısallaştırılmıştır.

---

## 2. Deney Sonuçları

### A. Veracity (Veri Kalitesi) Etkisi: Kirli vs. Temiz Veri

Öğrenci 1'in ham/kirli çıktısı (`256.217` satır) ile Öğrenci 2'nin temizlik modülünden (`temiz_veri.parquet`) geçen temiz veri (`235.869` satır) aynı parametrelerle eğitilmiştir:

| Senaryo | Satır Sayısı | Eğitim Süresi (sn) | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Kirli Veri (256K Ham)** | 256.217 | 0,64 | 0,7183 | 0,3048 | 0,7976 | 0,4411 | 0,8273 |
| **2. Temiz Veri (235K Ö2)** | 235.869 | 0,63 | 0,7211 | 0,3071 | 0,7984 | 0,4436 | **0,8345** |

- **Bulgu:** Veri kalitesi problemi çözüldüğünde **ROC-AUC skoru `0,8273`'ten `0,8345`'e (+0,0072 artış)** yükselmiş, gereksiz/mükerrer satırlar temizlendiği için eğitim süresi de düşmüştür.

### B. Ölçeklenebilirlik Analizi (235K → 1M → 5M Temiz Veri)

Temizleme kuralları (`dropDuplicates`, `BMI == -99` ve `BMI > 80` filtrelemesi) büyük ölçekli sentetik veri setlerine uygulanarak model performansı ölçülmüştür:

| Ölçek | Temiz Satır Sayısı | Eğitim Süresi (sn) | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1x (Orijinal Temiz)** | 235.869 | 0,63 | 0,7211 | 0,3071 | 0,7984 | 0,4436 | 0,8345 |
| **~4x (1M Sentetik Temiz)** | 930.088 | 2,68 | 0,7216 | 0,3086 | 0,8052 | 0,4462 | 0,8368 |
| **~20x (5M Sentetik Temiz)** | 4.649.846 | 11,92 | 0,7224 | 0,3097 | **0,8083** | 0,4478 | **0,8378** |

---

## 3. Temel Bulgular ve Araştırma Sorusuna Katkı

1. **Veracity vs. Hacim:** Veri kalitesini düzeltmek ROC-AUC skorunu **+0,0072** artırırken, temizlenmiş veriyi 20 kat büyütmek (`235K` → `5M`) ek olarak **+0,0033** artış sağlamıştır. Bu sonuç, *"Sağlık verisinin büyüklüğünden önce veracity problemi çözülmelidir"* tezini doğrudan desteklemektedir.
2. **En Kritik Risk Faktörleri:** Özellik önemi (Feature Importance) analizine göre diyabet riskini belirleyen ilk 3 değişken **BMI (Vücut Kitle İndeksi)**, **Age (Yaş)** ve **GenHlth (Genel Sağlık Skoru)** olmuştur. Kirliliğin yoğunlaştığı tek sütunun `BMI` olması, veri temizliğinin neden doğrudan modelin karar mekanizmasını iyileştirdiğini açıklar.
3. **Yüksek Duyarlılık (Recall):** Model, gerçek diyabet hastalarının **%80,8'ini** başarıyla tespit edebilmiştir.

---

## 4. Klasör İçeriği ve Öğrenci 5 İçin Kullanım

- `04_risk_modelleme.ipynb`: Tüm deneylerin çalıştırıldığı Jupyter Notebook dosyası.
- `model.py`: Öğrenci 5'in ham, temiz ve anonim Spark DataFrame'leri üzerinde doğrudan çağırabileceği parametrik PySpark MLlib modülü.
- `veracity_ve_risk_analizi.png`: Kirli vs. temiz veri metrik karşılaştırması ve en kritik 10 risk faktörü grafiği.
- `olceklenebilirlik_model_analizi.png`: 235K, 1M ve 5M ölçeklerinde eğitim süresi ve ROC-AUC değişim grafiği.

### Öğrenci 5 Kullanım Örneği

```python
from ogrenci4_risk_modeli.model import egit  # Klasör adına göre içe aktarılır

# ham_df, temiz_df veya anonim_df doğrudan parametre olarak verilir:
model, metrikler = egit(temiz_df, model_tipi="gbt", seed=42)
print(metrikler)