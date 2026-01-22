"""
NEXUS ML Pipeline - Kafka Producer Module
Handles real-time data streaming to Kafka topics
"""

import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import time
from kafka import KafkaProducer
from kafka.errors import KafkaError
import numpy as np

logger = logging.getLogger(__name__)

class DataStreamProducer:
    """Produces real-time data streams to Kafka"""
    
    def __init__(
        self,
        bootstrap_servers: str = "localhost:9092",
        topic: str = "raw-data",
        batch_size: int = 100
    ):
        """
        Initialize Kafka producer
        
        Args:
            bootstrap_servers: Kafka broker addresses
            topic: Target topic
            batch_size: Batch size for sending
        """
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic
        self.batch_size = batch_size
        
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers.split(','),
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=3,
                compression_type='gzip'
            )
            logger.info(f"Kafka producer initialized: {bootstrap_servers}")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            raise
    
    def send_record(self, data: Dict[str, Any], key: Optional[str] = None) -> bool:
        """
        Send single record to Kafka
        
        Args:
            data: Data record
            key: Optional partition key
        
        Returns:
            Success status
        """
        try:
            future = self.producer.send(
                self.topic,
                value=data,
                key=key.encode('utf-8') if key else None
            )
            
            # Wait for confirmation
            record_metadata = future.get(timeout=10)
            
            logger.debug(f"Sent record to {record_metadata.topic} "
                        f"partition {record_metadata.partition} "
                        f"offset {record_metadata.offset}")
            return True
        
        except KafkaError as e:
            logger.error(f"Failed to send record: {e}")
            return False
    
    def send_batch(self, records: List[Dict[str, Any]]) -> int:
        """
        Send batch of records
        
        Args:
            records: List of data records
        
        Returns:
            Number of successfully sent records
        """
        sent_count = 0
        
        for record in records:
            if self.send_record(record):
                sent_count += 1
        
        self.producer.flush()
        logger.info(f"Sent {sent_count}/{len(records)} records")
        return sent_count
    
    def stream_data(
        self,
        data_generator,
        duration_seconds: Optional[int] = None,
        interval: float = 1.0
    ):
        """
        Stream data continuously
        
        Args:
            data_generator: Generator yielding data records
            duration_seconds: Optional duration limit
            interval: Interval between sends (seconds)
        """
        start_time = time.time()
        record_count = 0
        
        try:
            for data in data_generator:
                # Check duration limit
                if duration_seconds:
                    elapsed = time.time() - start_time
                    if elapsed > duration_seconds:
                        break
                
                # Send record
                if self.send_record(data):
                    record_count += 1
                
                # Wait interval
                time.sleep(interval)
        
        except KeyboardInterrupt:
            logger.info("Stream interrupted by user")
        finally:
            self.producer.flush()
            self.producer.close()
            logger.info(f"Stream closed. Total records sent: {record_count}")
    
    def close(self):
        """Close producer connection"""
        self.producer.flush()
        self.producer.close()
        logger.info("Kafka producer closed")


class SyntheticDataGenerator:
    """Generate synthetic data for testing"""
    
    @staticmethod
    def generate_sensor_data(num_records: int = 1000) -> List[Dict]:
        """Generate synthetic sensor data"""
        data = []
        
        for i in range(num_records):
            record = {
                'timestamp': datetime.now().isoformat(),
                'sensor_id': f'sensor_{i % 10}',
                'temperature': float(np.random.normal(25, 5)),
                'humidity': float(np.random.normal(60, 15)),
                'pressure': float(np.random.normal(1013, 10)),
                'co2_level': float(np.random.normal(400, 50)),
                'record_id': i
            }
            data.append(record)
        
        return data
    
    @staticmethod
    def generate_transaction_data(num_records: int = 1000) -> List[Dict]:
        """Generate synthetic transaction data"""
        data = []
        
        for i in range(num_records):
            record = {
                'timestamp': datetime.now().isoformat(),
                'transaction_id': f'txn_{i}',
                'user_id': f'user_{i % 100}',
                'amount': float(np.random.exponential(100)),
                'merchant_id': f'merchant_{i % 50}',
                'category': np.random.choice(['food', 'retail', 'gas', 'online']),
                'is_fraud': bool(np.random.binomial(1, 0.01)),
                'location': np.random.choice(['US', 'EU', 'ASIA']),
                'device_type': np.random.choice(['mobile', 'web', 'atm'])
            }
            data.append(record)
        
        return data
    
    @staticmethod
    def generate_time_series_data(num_records: int = 1000) -> List[Dict]:
        """Generate synthetic time series data"""
        data = []
        value = 100.0
        
        for i in range(num_records):
            # Random walk
            change = np.random.normal(0, 2)
            value += change
            
            record = {
                'timestamp': datetime.now().isoformat(),
                'metric_id': f'metric_{i % 5}',
                'value': float(value),
                'moving_avg_5': float(np.mean([value] * 5)),
                'volatility': float(np.std([value] * 10)),
                'sequence_id': i
            }
            data.append(record)
        
        return data


def stream_example():
    """Example streaming usage"""
    
    # Initialize producer
    producer = DataStreamProducer(
        bootstrap_servers="localhost:9092",
        topic="raw-data"
    )
    
    # Generate and stream data
    def data_gen():
        for record in SyntheticDataGenerator.generate_sensor_data(1000):
            yield record
    
    # Stream for 60 seconds
    producer.stream_data(data_gen(), duration_seconds=60, interval=0.1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    stream_example()

