import time
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import GBTClassifier, RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator

def egit(df, model_tipi="gbt", seed=42):
    """
    Öğrenci 5'in ham, temiz ve anonim Spark DataFrame'leri ile farklı ölçeklerde (1x-8x)
    doğrudan çağırabileceği parametrik PySpark MLlib risk sınıflandırma fonksiyonu.
    
    Parametreler:
        df         : PySpark DataFrame (ham, temiz veya anonim veri)
        model_tipi : 'gbt' (Gradient Boosted Trees) veya 'rf' (Random Forest)
        seed       : Sabit rastgelelik tohumu (varsayılan: 42)
        
    Dönüş:
        (egitilmis_model, metrikler_sozlugu)
    """
    t0 = time.time()
    
    # Kimlik, tarih ve hedef dışındaki özellik sütunlarını belirle
    haric_sutunlar = ["Patient_ID", "Record_Date", "Diabetes_binary", "Region"]
    sayisal_sutunlar = [c for c in df.columns if c not in haric_sutunlar]
    
    # Kategorik 'Region' sütununu sayısallaştır (anonim veride maskelenmiş olsa bile çalışır)
    indexer = StringIndexer(inputCol="Region", outputCol="Region_Index", handleInvalid="keep")
    encoder = OneHotEncoder(inputCols=["Region_Index"], outputCols=["Region_Vec"])
    
    assembler = VectorAssembler(
        inputCols=sayisal_sutunlar + ["Region_Vec"],
        outputCol="features",
        handleInvalid="skip"  # Ham (kirli) verideki NaN satırları otomatik yönetir
    )
    
    if model_tipi == "rf":
        clf = RandomForestClassifier(labelCol="Diabetes_binary", featuresCol="features", numTrees=50, seed=seed)
    else:
        clf = GBTClassifier(labelCol="Diabetes_binary", featuresCol="features", maxIter=30, seed=seed)
        
    pipeline = Pipeline(stages=[indexer, encoder, assembler, clf])
    
    # %80 Eğitim, %20 Test bölünmesi (Sabit tohum: 42)
    train_df, test_df = df.randomSplit([0.8, 0.2], seed=seed)
    
    model = pipeline.fit(train_df)
    tahminler = model.transform(test_df)
    
    # Metrik hesaplamaları (Accuracy, F1, ROC-AUC)
    acc_eval = MulticlassClassificationEvaluator(labelCol="Diabetes_binary", predictionCol="prediction", metricName="accuracy")
    f1_eval = MulticlassClassificationEvaluator(labelCol="Diabetes_binary", predictionCol="prediction", metricName="f1")
    auc_eval = BinaryClassificationEvaluator(labelCol="Diabetes_binary", rawPredictionCol="rawPrediction", metricName="areaUnderROC")
    
    gecen_sure = round(time.time() - t0, 2)
    
    metrikler = {
        "model": model_tipi,
        "egitim_suresi_sn": gecen_sure,
        "accuracy": round(acc_eval.evaluate(tahminler), 4),
        "f1_score": round(f1_eval.evaluate(tahminler), 4),
        "roc_auc": round(auc_eval.evaluate(tahminler), 4)
    }
    
    return model, metrikler