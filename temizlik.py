from pyspark.sql import functions as F

KIMLIK_SUTUNLARI = ["Patient_ID", "Record_Date", "Region"]
BMI_UST_SINIR = 80
GIZLI_EKSIK_KODU = -99


def temizle(df, bmi_ust_sinir=BMI_UST_SINIR, raporla=False):
    """Ham sağlık verisini temizler. Dosya yolu değil, Spark DataFrame alır.

    Adımlar:
      1. Birebir tekrar eden satırları siler.
      2. BMI'daki -99 kodunu ve bmi_ust_sinir üstündeki değerleri null yapar.
      3. BMI'sı null olan satırları siler.
      4. Kodlu sütunları int'e çevirir; BMI double kalır.

    raporla=True ise (df, adim_raporu) döner; değilse sadece df döner.
    """
    rapor = {}
    if raporla:
        rapor["0_baslangic"] = df.count()

    df = df.dropDuplicates()
    if raporla:
        rapor["1_tekrar_sonrasi"] = df.count()

    df = df.withColumn(
        "BMI",
        F.when((F.col("BMI") == GIZLI_EKSIK_KODU) | (F.col("BMI") > bmi_ust_sinir), None)
         .otherwise(F.col("BMI"))
    )
    df = df.dropna(subset=["BMI"])
    if raporla:
        rapor["2_bmi_sonrasi"] = df.count()

    for c in df.columns:
        if c not in KIMLIK_SUTUNLARI + ["BMI"]:
            df = df.withColumn(c, F.col(c).cast("int"))
    df = df.withColumn("BMI", F.col("BMI").cast("double"))

    return (df, rapor) if raporla else df
