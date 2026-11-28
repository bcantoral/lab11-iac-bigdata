from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("validate-gold-iceberg")
    .config("spark.sql.catalog.local", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.local.type", "hadoop")
    .config(
        "spark.sql.catalog.local.warehouse",
        "s3a://ucv-data-platform/products/gold"
    )
    .config("spark.hadoop.fs.s3a.endpoint", "http://floci:4566")
    .config("spark.hadoop.fs.s3a.access.key", "test")
    .config("spark.hadoop.fs.s3a.secret.key", "test")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate()
)

try:
    df = spark.read.format("iceberg").load(
        "s3a://ucv-data-platform/products/gold/product_category_summary"
    )

    print("ESQUEMA DE GOLD:")
    df.printSchema()

    print("REGISTROS DE GOLD:")
    df.show(30, truncate=False)

    print("TOTAL DE REGISTROS:")
    print(df.count())

finally:
    spark.stop()