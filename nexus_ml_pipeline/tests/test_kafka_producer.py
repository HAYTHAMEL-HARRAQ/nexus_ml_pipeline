"""
Tests for Kafka producer module
"""
import pytest
import json
from unittest.mock import Mock, patch
import numpy as np
from datetime import datetime

from src.data.kafka_producer import DataStreamProducer, SyntheticDataGenerator


class TestSyntheticDataGenerator:
    """Test synthetic data generation"""
    
    def test_generate_sensor_data(self):
        """Test sensor data generation"""
        data = SyntheticDataGenerator.generate_sensor_data(5)
        
        assert len(data) == 5
        assert all(isinstance(record, dict) for record in data)
        assert all('timestamp' in record for record in data)
        assert all('sensor_id' in record for record in data)
        assert all('temperature' in record for record in data)
        
        # Check data types
        record = data[0]
        assert isinstance(record['temperature'], float)
        assert isinstance(record['humidity'], float)
        assert isinstance(record['record_id'], int)
    
    def test_generate_transaction_data(self):
        """Test transaction data generation"""
        data = SyntheticDataGenerator.generate_transaction_data(3)
        
        assert len(data) == 3
        record = data[0]
        
        assert 'transaction_id' in record
        assert 'amount' in record
        assert 'is_fraud' in record
        assert isinstance(record['amount'], float)
        assert isinstance(record['is_fraud'], bool)
    
    def test_generate_time_series_data(self):
        """Test time series data generation"""
        data = SyntheticDataGenerator.generate_time_series_data(4)
        
        assert len(data) == 4
        record = data[0]
        
        assert 'metric_id' in record
        assert 'value' in record
        assert 'sequence_id' in record
        assert isinstance(record['value'], float)


class TestDataStreamProducer:
    """Test Kafka producer functionality"""
    
    @patch('src.data.kafka_producer.KafkaProducer')
    def test_init_success(self, mock_kafka_producer):
        """Test successful initialization"""
        mock_producer_instance = Mock()
        mock_kafka_producer.return_value = mock_producer_instance
        
        producer = DataStreamProducer(
            bootstrap_servers="localhost:9092",
            topic="test-topic"
        )
        
        assert producer.bootstrap_servers == "localhost:9092"
        assert producer.topic == "test-topic"
        assert producer.producer == mock_producer_instance
    
    @patch('src.data.kafka_producer.KafkaProducer')
    def test_send_record_success(self, mock_kafka_producer):
        """Test successful record sending"""
        mock_future = Mock()
        mock_future.get.return_value = Mock(
            topic="test-topic",
            partition=0,
            offset=100
        )
        
        mock_producer_instance = Mock()
        mock_producer_instance.send.return_value = mock_future
        mock_kafka_producer.return_value = mock_producer_instance
        
        producer = DataStreamProducer()
        result = producer.send_record({"test": "data"})
        
        assert result is True
        mock_producer_instance.send.assert_called_once()
    
    @patch('src.data.kafka_producer.KafkaProducer')
    def test_send_record_failure(self, mock_kafka_producer):
        """Test record sending failure"""
        mock_producer_instance = Mock()
        mock_producer_instance.send.side_effect = Exception("Connection failed")
        mock_kafka_producer.return_value = mock_producer_instance
        
        producer = DataStreamProducer()
        result = producer.send_record({"test": "data"})
        
        assert result is False
    
    @patch('src.data.kafka_producer.KafkaProducer')
    def test_send_batch(self, mock_kafka_producer):
        """Test batch sending"""
        mock_future = Mock()
        mock_future.get.return_value = Mock(topic="test", partition=0, offset=0)
        
        mock_producer_instance = Mock()
        mock_producer_instance.send.return_value = mock_future
        mock_kafka_producer.return_value = mock_producer_instance
        
        producer = DataStreamProducer()
        records = [{"id": i, "data": f"value_{i}"} for i in range(3)]
        
        result = producer.send_batch(records)
        
        assert result == 3
        assert mock_producer_instance.send.call_count == 3
        mock_producer_instance.flush.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])