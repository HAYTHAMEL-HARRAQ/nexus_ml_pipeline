"""
Tests for model factory module
"""
import pytest
import numpy as np
from unittest.mock import Mock, patch
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import tensorflow as tf
from tensorflow import keras

from src.models.model_factory import (
    SklearnModelFactory, 
    TensorFlowModelFactory, 
    PyTorchModelFactory,
    ModelEvaluator,
    ModelPersistence
)


class TestSklearnModelFactory:
    """Test scikit-learn model creation"""
    
    def test_create_random_forest(self):
        """Test Random Forest creation"""
        model = SklearnModelFactory.create_random_forest(
            n_estimators=50,
            max_depth=5
        )
        
        assert isinstance(model, RandomForestClassifier)
        assert model.n_estimators == 50
        assert model.max_depth == 5
    
    def test_create_logistic_regression(self):
        """Test Logistic Regression creation"""
        model = SklearnModelFactory.create_logistic_regression(max_iter=500)
        
        assert isinstance(model, LogisticRegression)
        assert model.max_iter == 500


class TestTensorFlowModelFactory:
    """Test TensorFlow model creation"""
    
    def test_create_dense_network(self):
        """Test dense network creation"""
        model = TensorFlowModelFactory.create_dense_network(
            input_dim=10,
            hidden_dims=[64, 32],
            output_dim=1
        )
        
        assert isinstance(model, keras.Model)
        assert len(model.layers) > 0
        
        # Check input shape
        assert model.input_shape[1] == 10
        # Check output shape
        assert model.output_shape[1] == 1
    
    def test_create_lstm_network(self):
        """Test LSTM network creation"""
        model = TensorFlowModelFactory.create_lstm_network(
            input_shape=(10, 5),  # timesteps=10, features=5
            lstm_units=32,
            output_dim=1
        )
        
        assert isinstance(model, keras.Model)
        assert len(model.layers) > 0


class TestModelEvaluator:
    """Test model evaluation"""
    
    def test_evaluate_classification(self):
        """Test classification evaluation"""
        y_true = np.array([0, 1, 1, 0, 1])
        y_pred = np.array([0, 1, 0, 0, 1])
        
        metrics = ModelEvaluator.evaluate_classification(y_true, y_pred)
        
        assert 'accuracy' in metrics
        assert 'precision' in metrics
        assert 'recall' in metrics
        assert 'f1' in metrics
        assert isinstance(metrics['accuracy'], float)
        assert 0 <= metrics['accuracy'] <= 1
    
    def test_evaluate_regression(self):
        """Test regression evaluation"""
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 2.1, 2.9, 4.2, 4.8])
        
        metrics = ModelEvaluator.evaluate_regression(y_true, y_pred)
        
        assert 'mse' in metrics
        assert 'rmse' in metrics
        assert 'mae' in metrics
        assert 'r2' in metrics
        assert isinstance(metrics['mse'], float)


class TestModelPersistence:
    """Test model persistence"""
    
    @patch('builtins.open')
    @patch('pickle.dump')
    def test_save_sklearn_model(self, mock_pickle_dump, mock_open):
        """Test saving scikit-learn model"""
        model = Mock()
        path = "/tmp/model.pkl"
        
        ModelPersistence.save_sklearn_model(model, path)
        
        mock_open.assert_called_once_with(path, 'wb')
        mock_pickle_dump.assert_called_once()
    
    @patch('builtins.open')
    @patch('pickle.load')
    def test_load_sklearn_model(self, mock_pickle_load, mock_open):
        """Test loading scikit-learn model"""
        mock_model = Mock()
        mock_pickle_load.return_value = mock_model
        path = "/tmp/model.pkl"
        
        result = ModelPersistence.load_sklearn_model(path)
        
        mock_open.assert_called_once_with(path, 'rb')
        assert result == mock_model


if __name__ == "__main__":
    pytest.main([__file__, "-v"])