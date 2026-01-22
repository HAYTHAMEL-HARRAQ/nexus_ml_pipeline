# NEXUS - Advanced ML Pipeline 🚀

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![Build Status](https://github.com/yourusername/nexus-ml-pipeline/workflows/CI/CD%20Pipeline/badge.svg)](https://github.com/yourusername/nexus-ml-pipeline/actions)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code Coverage](https://codecov.io/gh/yourusername/nexus-ml-pipeline/branch/main/graph/badge.svg)](https://codecov.io/gh/yourusername/nexus-ml-pipeline)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

A comprehensive, production-ready machine learning pipeline integrating cutting-edge technologies for scalable data processing, model training, and deployment.

## 🌟 Key Features

- **Real-time Data Streaming** with Apache Kafka
- **Distributed Processing** with Apache Spark
- **Model Management** with MLflow
- **Workflow Orchestration** with Apache Airflow
- **Distributed Training** with Ray
- **API Serving** with FastAPI
- **Monitoring & Observability** with Prometheus/Grafana
- **Containerization** with Docker
- **Automated Testing** with Pytest
- **CI/CD Pipeline** with GitHub Actions

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Data Ingestion                            │
│              Kafka → Real-time Streaming                     │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                  Data Processing                             │
│    Spark → Cleaning → Feature Engineering → Validation      │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                  Model Training                              │
│   Scikit-learn, TensorFlow, PyTorch, Ray → MLflow           │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                  Model Serving                               │
│         FastAPI → REST API → Predictions                    │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Monitoring & Orchestration                      │
│    Prometheus, Grafana, Airflow → Dashboard                │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.8+
- 8GB+ RAM recommended
- 20GB+ disk space

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/nexus-ml-pipeline.git
cd nexus-ml-pipeline

# Install dependencies
pip install -e .

# Or install with development dependencies
pip install -e .[dev,test]
```

### Run with Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f ml-api
```

### Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| **FastAPI API** | http://localhost:8000 | - |
| **API Documentation** | http://localhost:8000/docs | - |
| **Jupyter Notebook** | http://localhost:8888 | - |
| **MLflow UI** | http://localhost:5000 | - |
| **Airflow UI** | http://localhost:8080 | admin/admin |
| **Prometheus** | http://localhost:9090 | - |
| **Grafana** | http://localhost:3000 | admin/admin |

## 🛠️ Core Components

### 1. Data Processing

#### Kafka Producer
```python
from src.data.kafka_producer import DataStreamProducer, SyntheticDataGenerator

# Initialize producer
producer = DataStreamProducer(
    bootstrap_servers="localhost:9092",
    topic="raw-data"
)

# Generate and send data
data = SyntheticDataGenerator.generate_sensor_data(1000)
producer.send_batch(data)
```

#### Spark Processor
```python
from src.data.spark_processor import SparkDataProcessor

# Process data with Spark
processor = SparkDataProcessor()
df = processor.load_csv("data/raw/data.csv")
df_clean = processor.clean_data(df)
processor.save_parquet(df_clean, "data/processed/output.parquet")
```

### 2. Model Training

#### Model Factory
```python
from src.models.model_factory import SklearnModelFactory, ModelEvaluator

# Create and train model
model = SklearnModelFactory.create_random_forest(n_estimators=100)
model.fit(X_train, y_train)

# Evaluate model
y_pred = model.predict(X_test)
metrics = ModelEvaluator.evaluate_classification(y_test, y_pred)
print(f"Accuracy: {metrics['accuracy']:.3f}")
```

#### MLflow Tracking
```python
from src.training.mlflow_tracker import MLflowTracker

# Track experiments
tracker = MLflowTracker(experiment_name="fraud-detection")
tracker.start_run("run-001")
tracker.log_params({"n_estimators": 100, "max_depth": 10})
tracker.log_metrics({"accuracy": 0.95, "f1": 0.92})
tracker.end_run()
```

### 3. Model Serving

#### FastAPI Endpoint
```bash
# Start the API server
uvicorn src.serving.api:app --host 0.0.0.0 --port 8000
```

#### Make Predictions
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{
    "features": [1.0, 2.0, 3.0, 4.0],
    "model_name": "fraud-detector"
  }'
```

## 📁 Project Structure

```
nexus-ml-pipeline/
├── src/                    # Source code
│   ├── data/              # Data processing modules
│   │   ├── kafka_producer.py
│   │   └── spark_processor.py
│   ├── models/            # Model factories
│   │   └── model_factory.py
│   ├── training/          # Training utilities
│   │   └── mlflow_tracker.py
│   ├── serving/           # API serving
│   │   └── api.py
│   └── utils/             # Utility functions
├── tests/                 # Unit tests
│   ├── test_kafka_producer.py
│   └── test_model_factory.py
├── notebooks/             # Jupyter notebooks
├── docker/                # Docker configuration
├── pipelines/             # Workflow pipelines
│   └── airflow/dags/
├── config/                # Configuration files
├── data/                  # Data storage
├── models/                # Model artifacts
├── .github/workflows/     # CI/CD workflows
├── docker-compose.yml     # Docker orchestration
├── pyproject.toml         # Package configuration
├── requirements.txt       # Dependencies
└── README.md             # This file
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_kafka_producer.py

# Run with verbose output
pytest -v tests/
```

## 📊 Development Workflow

### 1. Set up development environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install in development mode
pip install -e .[dev,test]
```

### 2. Code quality checks
```bash
# Format code
black .

# Check style
flake8 .

# Type checking
mypy src/

# Run tests
pytest tests/
```

### 3. Pre-commit hooks
```bash
# Install pre-commit hooks
pre-commit install

# Run all hooks manually
pre-commit run --all-files
```

## 🚢 Deployment

### Docker Deployment
```bash
# Build image
docker build -t nexus-ml-pipeline .

# Run container
docker run -p 8000:8000 nexus-ml-pipeline
```

### Kubernetes (Coming Soon)
```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/

# Check deployment
kubectl get pods
```

## 🔧 Configuration

Copy `.env.example` to `.env` and configure your environment:

```bash
cp .env.example .env
```

Key configuration variables:
- `KAFKA_BOOTSTRAP_SERVERS`: Kafka cluster addresses
- `MLFLOW_TRACKING_URI`: MLflow tracking server
- `SPARK_MASTER`: Spark master URL
- `API_HOST`/`API_PORT`: API server configuration

## 📈 Monitoring

### Prometheus Metrics
Access metrics at: http://localhost:9090

### Grafana Dashboards
1. Visit: http://localhost:3000
2. Login with: admin/admin
3. Import pre-built dashboards

### MLflow Experiments
View experiments at: http://localhost:5000

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Getting Started
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

### Code Style
- Follow PEP 8 guidelines
- Use type hints where possible
- Write docstrings for public APIs
- Include unit tests for new functionality

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

Need help? Here are some resources:

- 📖 [Documentation](docs/)
- 🐛 [Issue Tracker](https://github.com/yourusername/nexus-ml-pipeline/issues)
- 💬 [Discussions](https://github.com/yourusername/nexus-ml-pipeline/discussions)
- 📧 Contact: your.email@example.com

## 🙏 Acknowledgments

- Apache Software Foundation for Kafka, Spark, and Airflow
- MLflow team for experiment tracking
- FastAPI community for the excellent web framework
- All contributors who helped make this project better

---

<p align="center">
  Made with ❤️ by the Nexus Team
</p>

<p align="center">
  <a href="https://github.com/yourusername/nexus-ml-pipeline">GitHub</a> •
  <a href="https://yourusername.github.io/nexus-ml-pipeline">Documentation</a> •
  <a href="https://github.com/yourusername/nexus-ml-pipeline/issues">Issues</a>
</p>