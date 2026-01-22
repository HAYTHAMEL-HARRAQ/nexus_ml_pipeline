"""
NEXUS ML Pipeline - Spark Data Processing Module
Handles distributed data processing with Apache Spark
"""

import logging
from typing import Dict, List, Optional, Tuple
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import (
    col, when, lit, concat_ws, lower, trim,
    from_json, schema_of_json, window, avg, stddev,
    row_number, lag, lead, dense_rank
)\nfrom pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType, IntegerType
from pyspark.ml.feature import StandardScaler, VectorAssembler, MinMaxScaler
from pyspark.ml import Pipeline
import json

logger = logging.getLogger(__name__)

class SparkDataProcessor:
    """Process data at scale using Apache Spark"""
    
    def __init__(self, app_name: str = "NEXUS-ML-Pipeline"):
        """
        Initialize Spark session
        
        Args:
            app_name: Spark application name
        """
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .config("spark.sql.adaptive.skewJoin.enabled", "true") \
            .getOrCreate()
        
        self.spark.sparkContext.setLogLevel("WARN")
        logger.info(f"Spark session initialized: {app_name}")
    
    def load_csv(self, path: str, header: bool = True) -> DataFrame:
        """Load CSV file"""
        df = self.spark.read.option("header", header).csv(path)
        logger.info(f"Loaded CSV from {path}: {df.count()} rows")
        return df
    
    def load_json(self, path: str) -> DataFrame:
        """Load JSON file"""
        df = self.spark.read.json(path)
        logger.info(f"Loaded JSON from {path}: {df.count()} rows")
        return df
    
    def load_parquet(self, path: str) -> DataFrame:
        """Load Parquet file"""
        df = self.spark.read.parquet(path)
        logger.info(f"Loaded Parquet from {path}: {df.count()} rows")
        return df
    
    def load_kafka_stream(
        self,
        bootstrap_servers: str,
        topic: str,
        schema: Optional[StructType] = None
    ) -> DataFrame:
        """
        Load streaming data from Kafka
        
        Args:
            bootstrap_servers: Kafka broker addresses
            topic: Topic name
            schema: Optional schema for JSON parsing
        
        Returns:
            Streaming DataFrame
        """
        df = self.spark.readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", bootstrap_servers) \
            .option("subscribe", topic) \
            .option("startingOffsets", "latest") \
            .load()
        
        # Parse JSON value
        if schema:
            df = df.select(
                from_json(col("value").cast("string"), schema).alias("data")
            ).select("data.*")
        
        logger.info(f"Kafka stream initialized: {topic}")
        return df
    
    def clean_data(self, df: DataFrame) -> DataFrame:
        """
        Clean data: remove nulls, duplicates, invalid values
        
        Args:
            df: Input DataFrame
        
        Returns:
            Cleaned DataFrame
        """
        logger.info(f"Cleaning data: {df.count()} rows before")
        
        # Remove duplicates
        df = df.dropDuplicates()
        
        # Remove rows with null values
        df = df.dropna(how='any')
        
        # Trim whitespace from string columns
        for col_name in df.schema.names:
            if df.schema[col_name].dataType == StringType():
                df = df.withColumn(col_name, trim(col(col_name)))
        
        logger.info(f"Cleaned data: {df.count()} rows after")
        return df
    
    def feature_engineering(self, df: DataFrame, numeric_cols: List[str]) -> DataFrame:
        """
        Perform feature engineering
        
        Args:
            df: Input DataFrame
            numeric_cols: List of numeric column names
        
        Returns:
            DataFrame with engineered features
        """
        logger.info("Performing feature engineering")
        
        # Statistical features
        for col_name in numeric_cols:
            df = df.withColumn(
                f"{col_name}_squared",
                col(col_name) ** 2
            )
            df = df.withColumn(
                f"{col_name}_log",
                when(col(col_name) > 0, __import__('pyspark.sql.functions', fromlist=['log']).log(col(col_name)))
            )
        
        # Interaction features
        if len(numeric_cols) >= 2:
            df = df.withColumn(
                f"{numeric_cols[0]}_x_{numeric_cols[1]}",
                col(numeric_cols[0]) * col(numeric_cols[1])
            )
        
        logger.info(f"Feature engineering complete: {len(df.columns)} columns")
        return df
    
    def normalize_features(
        self,
        df: DataFrame,
        numeric_cols: List[str]
    ) -> Tuple[DataFrame, Pipeline]:
        """
        Normalize numeric features
        
        Args:
            df: Input DataFrame
            numeric_cols: List of numeric column names
        
        Returns:
            Normalized DataFrame and pipeline
        """
        logger.info("Normalizing features")
        
        # Assemble features
        assembler = VectorAssembler(
            inputCols=numeric_cols,
            outputCol="features"
        )
        
        # Scale features
        scaler = StandardScaler(
            inputCol="features",
            outputCol="scaled_features",
            withMean=True,
            withStd=True
        )
        
        # Create pipeline
        pipeline = Pipeline(stages=[assembler, scaler])
        model = pipeline.fit(df)
        df = model.transform(df)
        
        logger.info("Features normalized")
        return df, model
    
    def aggregate_data(
        self,
        df: DataFrame,
        group_by_cols: List[str],
        agg_cols: Dict[str, str]
    ) -> DataFrame:
        """
        Aggregate data
        
        Args:
            df: Input DataFrame
            group_by_cols: Columns to group by
            agg_cols: Dictionary of column -> aggregation function
        
        Returns:
            Aggregated DataFrame
        """
        logger.info(f"Aggregating data by {group_by_cols}")
        
        agg_exprs = {col_name: func for col_name, func in agg_cols.items()}
        df = df.groupBy(*group_by_cols).agg(agg_exprs)
        
        logger.info(f"Aggregation complete: {df.count()} rows")
        return df
    
    def window_functions(
        self,
        df: DataFrame,
        partition_col: str,
        order_col: str,
        window_size: int = 7
    ) -> DataFrame:
        """
        Apply window functions for time series analysis
        
        Args:
            df: Input DataFrame
            partition_col: Column to partition by
            order_col: Column to order by
            window_size: Window size
        
        Returns:
            DataFrame with window functions
        """
        logger.info(f"Applying window functions (size={window_size})")
        
        from pyspark.sql.window import Window
        
        window_spec = Window.partitionBy(partition_col) \
            .orderBy(order_col) \
            .rowsBetween(-window_size + 1, 0)
        
        df = df.withColumn(
            f"avg_{window_size}",
            avg(col("value")).over(window_spec)
        )
        
        df = df.withColumn(
            f"std_{window_size}",
            stddev(col("value")).over(window_spec)
        )
        
        return df
    
    def save_parquet(self, df: DataFrame, path: str, mode: str = "overwrite"):
        """Save DataFrame as Parquet"""
        df.write.mode(mode).parquet(path)
        logger.info(f"Saved Parquet to {path}")
    
    def save_csv(self, df: DataFrame, path: str, mode: str = "overwrite"):
        """Save DataFrame as CSV"""
        df.write.mode(mode).option("header", "true").csv(path)
        logger.info(f"Saved CSV to {path}")
    
    def get_stats(self, df: DataFrame) -> Dict:
        """Get DataFrame statistics"""
        stats = {
            'row_count': df.count(),
            'column_count': len(df.columns),
            'columns': df.columns,
            'schema': str(df.schema),
            'memory_usage': df.memory_usage()
        }
        return stats
    
    def stop(self):
        """Stop Spark session"""
        self.spark.stop()
        logger.info("Spark session stopped")


def example_pipeline():
    """Example data processing pipeline"""
    
    processor = SparkDataProcessor()
    
    # Load data
    df = processor.load_csv("data/raw/sample.csv")
    
    # Clean data
    df = processor.clean_data(df)
    
    # Feature engineering
    numeric_cols = ['age', 'income', 'score']
    df = processor.feature_engineering(df, numeric_cols)
    
    # Normalize features
    df, model = processor.normalize_features(df, numeric_cols)
    
    # Save processed data
    processor.save_parquet(df, "data/processed/output.parquet")
    
    # Get statistics
    stats = processor.get_stats(df)
    print(f"Processed data: {stats['row_count']} rows, {stats['column_count']} columns")
    
    processor.stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    example_pipeline()

