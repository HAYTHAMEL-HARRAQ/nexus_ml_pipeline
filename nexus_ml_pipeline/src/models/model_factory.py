"""
NEXUS ML Pipeline - Model Factory
Creates and manages different ML models
"""

import logging
from typing import Dict, Any, Optional, Tuple
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import torch
import torch.nn as nn
import pickle

logger = logging.getLogger(__name__)

class SklearnModelFactory:
    """Factory for Scikit-learn models"""
    
    @staticmethod
    def create_random_forest(
        n_estimators: int = 100,
        max_depth: int = 10,
        random_state: int = 42
    ) -> RandomForestClassifier:
        """Create Random Forest classifier"""
        model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=-1
        )
        logger.info(f"Created Random Forest: {n_estimators} trees, depth={max_depth}")
        return model
    
    @staticmethod
    def create_gradient_boosting(
        n_estimators: int = 100,
        learning_rate: float = 0.1,
        max_depth: int = 5
    ) -> GradientBoostingClassifier:
        """Create Gradient Boosting classifier"""
        model = GradientBoostingClassifier(
            n_estimators=n_estimators,
            learning_rate=learning_rate,
            max_depth=max_depth
        )
        logger.info(f"Created Gradient Boosting: {n_estimators} trees")
        return model
    
    @staticmethod
    def create_logistic_regression(
        max_iter: int = 1000,
        random_state: int = 42
    ) -> LogisticRegression:
        """Create Logistic Regression classifier"""
        model = LogisticRegression(
            max_iter=max_iter,
            random_state=random_state,
            n_jobs=-1
        )
        logger.info("Created Logistic Regression")
        return model
    
    @staticmethod
    def create_linear_regression() -> LinearRegression:
        """Create Linear Regression model"""
        model = LinearRegression(n_jobs=-1)
        logger.info("Created Linear Regression")
        return model


class TensorFlowModelFactory:
    """Factory for TensorFlow models"""
    
    @staticmethod
    def create_dense_network(
        input_dim: int,
        hidden_dims: list = [128, 64, 32],
        output_dim: int = 1,
        activation: str = 'relu',
        dropout_rate: float = 0.3
    ) -> keras.Model:
        """Create dense neural network"""
        model = keras.Sequential([
            layers.Input(shape=(input_dim,)),
            layers.Dense(hidden_dims[0], activation=activation),
            layers.Dropout(dropout_rate),
            layers.Dense(hidden_dims[1], activation=activation),
            layers.Dropout(dropout_rate),
            layers.Dense(hidden_dims[2], activation=activation),
            layers.Dropout(dropout_rate),
            layers.Dense(output_dim, activation='sigmoid' if output_dim == 1 else 'softmax')
        ])
        logger.info(f"Created Dense Network: {hidden_dims}")
        return model
    
    @staticmethod
    def create_lstm_network(
        input_shape: Tuple[int, int],
        lstm_units: int = 64,
        output_dim: int = 1
    ) -> keras.Model:
        """Create LSTM network for time series"""
        model = keras.Sequential([
            layers.Input(shape=input_shape),
            layers.LSTM(lstm_units, return_sequences=True),
            layers.Dropout(0.2),
            layers.LSTM(lstm_units // 2),
            layers.Dropout(0.2),
            layers.Dense(32, activation='relu'),
            layers.Dense(output_dim)
        ])
        logger.info(f"Created LSTM Network: units={lstm_units}")
        return model
    
    @staticmethod
    def create_cnn_network(
        input_shape: Tuple[int, int, int],
        num_classes: int = 10
    ) -> keras.Model:
        """Create CNN network for image classification"""
        model = keras.Sequential([
            layers.Input(shape=input_shape),
            layers.Conv2D(32, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.Flatten(),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(num_classes, activation='softmax')
        ])
        logger.info(f"Created CNN Network: {num_classes} classes")
        return model


class PyTorchModelFactory:
    """Factory for PyTorch models"""
    
    @staticmethod
    def create_mlp(
        input_dim: int,
        hidden_dims: list = [128, 64, 32],
        output_dim: int = 1
    ) -> nn.Module:
        """Create Multi-Layer Perceptron"""
        layers_list = []
        
        # Input layer
        layers_list.append(nn.Linear(input_dim, hidden_dims[0]))
        layers_list.append(nn.ReLU())
        layers_list.append(nn.Dropout(0.3))
        
        # Hidden layers
        for i in range(len(hidden_dims) - 1):
            layers_list.append(nn.Linear(hidden_dims[i], hidden_dims[i + 1]))
            layers_list.append(nn.ReLU())
            layers_list.append(nn.Dropout(0.3))
        
        # Output layer
        layers_list.append(nn.Linear(hidden_dims[-1], output_dim))
        
        model = nn.Sequential(*layers_list)
        logger.info(f"Created PyTorch MLP: {hidden_dims}")
        return model
    
    @staticmethod
    def create_lstm(
        input_dim: int,
        hidden_dim: int = 64,
        num_layers: int = 2,
        output_dim: int = 1
    ) -> nn.Module:
        """Create LSTM network"""
        class LSTMModel(nn.Module):
            def __init__(self, input_dim, hidden_dim, num_layers, output_dim):
                super().__init__()
                self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True)
                self.fc = nn.Linear(hidden_dim, output_dim)
            
            def forward(self, x):
                _, (h_n, _) = self.lstm(x)
                out = self.fc(h_n[-1])
                return out
        
        model = LSTMModel(input_dim, hidden_dim, num_layers, output_dim)
        logger.info(f"Created PyTorch LSTM: hidden={hidden_dim}, layers={num_layers}")
        return model


class ModelEvaluator:
    """Evaluate model performance"""
    
    @staticmethod
    def evaluate_classification(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_pred_proba: Optional[np.ndarray] = None
    ) -> Dict[str, float]:
        """Evaluate classification model"""
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
            'f1': f1_score(y_true, y_pred, average='weighted', zero_division=0)
        }
        
        if y_pred_proba is not None:
            metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba, average='weighted', multi_class='ovr')
        
        logger.info(f"Classification metrics: {metrics}")
        return metrics
    
    @staticmethod
    def evaluate_regression(
        y_true: np.ndarray,
        y_pred: np.ndarray
    ) -> Dict[str, float]:
        """Evaluate regression model"""
        from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
        
        metrics = {
            'mse': mean_squared_error(y_true, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
            'mae': mean_absolute_error(y_true, y_pred),
            'r2': r2_score(y_true, y_pred)
        }
        
        logger.info(f"Regression metrics: {metrics}")
        return metrics


class ModelPersistence:
    """Save and load models"""
    
    @staticmethod
    def save_sklearn_model(model, path: str):
        """Save Scikit-learn model"""
        with open(path, 'wb') as f:
            pickle.dump(model, f)
        logger.info(f"Saved Sklearn model to {path}")
    
    @staticmethod
    def load_sklearn_model(path: str):
        """Load Scikit-learn model"""
        with open(path, 'rb') as f:
            model = pickle.load(f)
        logger.info(f"Loaded Sklearn model from {path}")
        return model
    
    @staticmethod
    def save_tensorflow_model(model: keras.Model, path: str):
        """Save TensorFlow model"""
        model.save(path)
        logger.info(f"Saved TensorFlow model to {path}")
    
    @staticmethod
    def load_tensorflow_model(path: str) -> keras.Model:
        """Load TensorFlow model"""
        model = keras.models.load_model(path)
        logger.info(f"Loaded TensorFlow model from {path}")
        return model
    
    @staticmethod
    def save_pytorch_model(model: nn.Module, path: str):
        """Save PyTorch model"""
        torch.save(model.state_dict(), path)
        logger.info(f"Saved PyTorch model to {path}")
    
    @staticmethod
    def load_pytorch_model(model: nn.Module, path: str) -> nn.Module:
        """Load PyTorch model"""
        model.load_state_dict(torch.load(path))
        logger.info(f"Loaded PyTorch model from {path}")
        return model


def example_usage():
    """Example usage of model factory"""
    
    # Create sample data
    X = np.random.randn(1000, 20)
    y = np.random.randint(0, 2, 1000)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    
    # Scikit-learn model
    rf_model = SklearnModelFactory.create_random_forest()
    rf_model.fit(X_train, y_train)
    y_pred = rf_model.predict(X_test)
    metrics = ModelEvaluator.evaluate_classification(y_test, y_pred)
    print(f"Random Forest: {metrics}")
    
    # TensorFlow model
    tf_model = TensorFlowModelFactory.create_dense_network(input_dim=20, output_dim=2)
    tf_model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    tf_model.fit(X_train, y_train, epochs=5, verbose=0)
    
    # PyTorch model
    pt_model = PyTorchModelFactory.create_mlp(input_dim=20, output_dim=2)
    logger.info("Created PyTorch model")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    example_usage()

