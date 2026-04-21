# Local configuration - for testing without full Spark cluster
import os

class LocalConfig:
    """Configuration for running locally with minimal dependencies"""
    
    # Kafka settings (mock for testing)
    KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
    KAFKA_TOPIC = "data-pipeline"
    
    # Local storage
    STORAGE_PATH = "./clean_data"
    
    # For local testing - use SparkSession in local mode
    SPARK_MASTER_URL = "local[*]"  # Use all available cores
    
    @staticmethod
    def get_spark_session_local():
        """Get a local Spark session for testing"""
        try:
            from pyspark.sql import SparkSession
            
            spark = SparkSession.builder \
                .master(LocalConfig.SPARK_MASTER_URL) \
                .appName('DataPipeline-Local') \
                .config('spark.streaming.stopGracefullyOnShutdown', 'true') \
                .config('spark.driver.memory', '2g') \
                .config('spark.executor.memory', '2g') \
                .getOrCreate()
            
            return spark
        except ImportError:
            print("PySpark not installed. Use: pip install pyspark")
            return None
