# Proje 10: Büyük Ölçekli Sağlık Verisi Analitiği (Öğrenci 1 Modülü)

Bu depo, **Büyük Ölçekli Sağlık Verisi Analitiği** projesi kapsamında **Öğrenci 1** tarafından hazırlanan veri ölçeklendirme, format kıyaslama (CSV vs. Parquet) ve veri sözlüğü çalışmalarını içerir.

## Yapılan İşlemler
- **Veri Kaynağı:** CDC Diabetes Health Indicators (BRFSS 2015) veri seti 100.000, 1.000.000 ve 5.000.000 kayıtlık 3 ölçeğe genişletildi.
- **Veracity Enjeksiyonu:** Veri kalitesi deneyleri için %5 eksik (`NaN`), %2 aykırı (`-99.0`) ve %1 mükerrer kayıt eklendi.
- **Performans Karşılaştırması:** 5M kayıtta Apache Parquet (Snappy), CSV formatına göre **%89.5** daha az disk alanı (62.13 MB vs 590.45 MB) ve **21 kat** daha hızlı okuma süresi (0.93 sn vs 19.63 sn) sağladı.

## Dosya Yapısı
- `01_veri_hazirlama.ipynb`: Veri üretimi, format karşılaştırması ve görselleştirme kodları.
- `data_dictionary.md`: Tüm değişkenlerin tip, aralık ve gizlilik (PII) tanımları.
- `csv_vs_parquet_benchmark.png` & `dataset_eda_summary.png`: Performans ve veri profili grafikleri.
- `requirements.txt`: Gerekli Python kütüphaneleri.