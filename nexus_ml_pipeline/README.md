# NEXUS - Advanced ML Pipeline

A comprehensive, production-ready machine learning pipeline with advanced tools for data processing, model training, and deployment at scale.

## 🎯 Overview

NEXUS is an enterprise-grade ML pipeline that integrates:

- **Kafka** : Real-time data streaming
- **Apache Spark** : Distributed data processing
- **MLflow** : Experiment tracking and model registry
- **Airflow** : Workflow orchestration
- **Ray** : Distributed ML training
- **TensorFlow/PyTorch** : Deep learning frameworks
- **FastAPI** : Model serving API
- **Prometheus** : Monitoring and metrics
- **Docker** : Containerization and deployment

## 🏗️ Architecture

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

## 📁 Project Structure

```
nexus_ml_pipeline/
├── src/
│   ├── data/
│   │   ├── kafka_producer.py       # Kafka streaming
│   │   └── spark_processor.py      # Spark processing
│   ├── models/
│   │   └── model_factory.py        # Model creation
│   ├── training/
│   │   └── mlflow_tracker.py       # Experiment tracking
│   ├── serving/
│   │   └── api.py                  # FastAPI server
│   ├── evaluation/
│   ├── monitoring/
│   └── utils/
├── pipelines/
│   ├── airflow/
│   │   └── dags/                   # Airflow DAGs
│   └── spark/
│       └── jobs/                   # Spark jobs
├── data/
│   ├── raw/                        # Raw data
│   ├── processed/                  # Processed data
│   └── features/                   # Feature data
├── models/
│   ├── checkpoints/                # Training checkpoints
│   ├── registry/                   # Model registry
│   └── serving/                    # Serving models
├── notebooks/                      # Jupyter notebooks
├── docker/                         # Docker configuration
├── config/                         # Configuration files
├── tests/                          # Unit tests
├── docker-compose.yml              # Docker Compose
├── requirements.txt                # Dependencies
└── README.md                       # This file
```

## 🚀 Quick Start

### 1. Prerequisites

- Docker & Docker Compose
- Python 3.8+
- 8GB+ RAM
- 20GB+ disk space

### 2. Installation

```bash
# Clone repository
git clone <repository-url>
cd nexus_ml_pipeline

# Install dependencies
pip install -r requirements.txt

# Or use Docker
docker-compose up -d
```

### 3. Start Services

```bash
# Using Docker Compose (recommended)
docker-compose up -d

# Check services
docker-compose ps

# View logs
docker-compose logs -f ml-api
```

### 4. Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| FastAPI API | http://localhost:8000 | - |
| API Docs | http://localhost:8000/docs | - |
| Jupyter | http://localhost:8888 | - |
| MLflow | http://localhost:5000 | - |
| Airflow | http://localhost:8080 | admin/admin |
| Prometheus | http://localhost:9090 | - |
| Grafana | http://localhost:3000 | admin/admin |

## 📊 Core Modules

### Data Processing

#### Kafka Producer
```python
from src.data.kafka_producer import DataStreamProducer

producer = DataStreamProducer(
    bootstrap_servers="localhost:9092",
    topic="raw-data"
)

producer.send_record({"sensor_id": "s1", "value": 25.5})
```

#### Spark Processor
```python
from src.data.spark_processor import SparkDataProcessor

processor = SparkDataProcessor()
df = processor.load_csv("data/raw/data.csv")
df = processor.clean_data(df)
processor.save_parquet(df, "data/processed/output.parquet")
```

### Model Training

#### Model Factory
```python
from src.models.model_factory import SklearnModelFactory, ModelEvaluator

# Create model
model = SklearnModelFactory.create_random_forest(n_estimators=100)

# Train
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
metrics = ModelEvaluator.evaluate_classification(y_test, y_pred)
```

#### MLflow Tracking
```python
from src.training.mlflow_tracker import MLflowTracker

tracker = MLflowTracker(experiment_name="my-experiment")
tracker.start_run("run-1")
tracker.log_params({"n_estimators": 100})
tracker.log_metrics({"accuracy": 0.95})
tracker.end_run()
```

### Model Serving

#### FastAPI
```bash
# Start API
python -m uvicorn src.serving.api:app --host 0.0.0.0 --port 8000

# Make prediction
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{
    "features": [1.0, 2.0, 3.0],
    "model_name": "default"
  }'
```

## 📈 Workflow Examples

### Complete ML Pipeline

```python
from src.data.kafka_producer import DataStreamProducer, SyntheticDataGenerator
from src.data.spark_processor import SparkDataProcessor
from src.models.model_factory import SklearnModelFactory, ModelEvaluator
from src.training.mlflow_tracker import MLflowTracker

# 1. Generate data
data = SyntheticDataGenerator.generate_transaction_data(1000)

# 2. Process with Spark
processor = SparkDataProcessor()
df = processor.spark.createDataFrame(data)
df = processor.clean_data(df)

# 3. Train model
X = df.select("amount", "co2_level").toPandas().values
y = df.select("is_fraud").toPandas().values.ravel()

model = SklearnModelFactory.create_random_forest()
model.fit(X, y)

# 4. Track with MLflow
tracker = MLflowTracker()
tracker.start_run("fraud-detection-v1")
tracker.log_params({"n_estimators": 100})
metrics = ModelEvaluator.evaluate_classification(y, model.predict(X))
tracker.log_metrics(metrics)
tracker.end_run()
```

### Streaming Pipeline

```python
from src.data.kafka_producer import DataStreamProducer, SyntheticDataGenerator

producer = DataStreamProducer(topic="sensor-data")

def data_generator():
    for record in SyntheticDataGenerator.generate_sensor_data(10000):
        yield record

producer.stream_data(data_generator(), duration_seconds=300, interval=0.1)
```

## 🔧 Configuration

### Environment Variables

```bash
# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092

# MLflow
MLFLOW_TRACKING_URI=http://localhost:5000

# Spark
SPARK_MASTER=local[*]

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### Configuration Files

- `config/prometheus.yml` : Prometheus configuration
- `config/airflow.cfg` : Airflow configuration
- `config/spark-defaults.conf` : Spark configuration

## 📊 Monitoring

### Prometheus Metrics

```bash
# View metrics
curl http://localhost:9090/api/v1/query?query=up
```

### Grafana Dashboards

1. Access http://localhost:3000
2. Login with admin/admin
3. Add Prometheus data source
4. Create dashboards

### MLflow Tracking

```bash
# View experiments
mlflow ui --backend-store-uri file:///path/to/mlruns
```

## 🧪 Testing

```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=src tests/

# Specific test
pytest tests/test_models.py::test_random_forest
```

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t nexus-ml:latest .
```

### Run Container

```bash
docker run -p 8000:8000 \
  -e KAFKA_BOOTSTRAP_SERVERS=kafka:9092 \
  -e MLFLOW_TRACKING_URI=http://mlflow:5000 \
  nexus-ml:latest
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f
```

## 🚀 Production Deployment

### Kubernetes

```bash
# Create deployment
kubectl apply -f k8s/deployment.yaml

# Check status
kubectl get pods
kubectl get services
```

### AWS

```bash
# Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com
docker tag nexus-ml:latest <account>.dkr.ecr.<region>.amazonaws.com/nexus-ml:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/nexus-ml:latest

# Deploy to ECS
aws ecs create-service --cluster nexus --service-name ml-api --task-definition nexus-ml
```

## 📚 API Documentation

### Endpoints

#### Health Check
```
GET /health
```

#### Predictions
```
POST /api/v1/predict
Content-Type: application/json

{
  "features": [1.0, 2.0, 3.0],
  "model_name": "default"
}
```

#### Batch Predictions
```
POST /api/v1/batch-predict
Content-Type: application/json

{
  "records": [
    {"id": 1, "feature_0": 1.0, "feature_1": 2.0},
    {"id": 2, "feature_0": 3.0, "feature_1": 4.0}
  ],
  "model_name": "default"
}
```

#### List Models
```
GET /api/v1/models
```

#### Model Info
```
GET /api/v1/models/{model_name}
```

## 🔒 Security

- API authentication (implement JWT)
- Data encryption in transit (TLS)
- Secrets management (environment variables)
- Access control (RBAC)
- Audit logging

## 📈 Performance Tuning

### Spark
- Increase executor memory: `--executor-memory 4g`
- Increase executor cores: `--executor-cores 4`
- Tune partitions: `spark.sql.shuffle.partitions=200`

### Kafka
- Increase batch size: `batch.size=32768`
- Increase buffer memory: `buffer.memory=67108864`

### FastAPI
- Use uvicorn workers: `--workers 4`
- Enable HTTP/2: `--http=h2`

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit pull request

## 📄 License

This project is provided as-is for educational and research purposes.

## 🆘 Support

For issues and questions:
1. Check the documentation
2. Review example notebooks
3. Check logs in `./logs/`
4. Open an issue on GitHub

## 🎓 Learning Resources

- [Kafka Documentation](https://kafka.apache.org/documentation/)
- [Apache Spark Guide](https://spark.apache.org/docs/latest/)
- [MLflow Documentation](https://mlflow.org/docs/)
- [Airflow Tutorial](https://airflow.apache.org/docs/apache-airflow/stable/tutorial.html)
- [FastAPI Guide](https://fastapi.tiangolo.com/)
- [Ray Documentation](https://docs.ray.io/)

## 🚀 Roadmap

- [ ] Kubernetes support
- [ ] Advanced monitoring dashboards
- [ ] Model explainability (SHAP)
- [ ] A/B testing framework
- [ ] Feature store integration
- [ ] Real-time model updates
- [ ] Multi-cloud support
- [ ] Advanced security features

---

**Created**: October 2025
**Version**: 1.0.0
**Status**: Production Ready

For more information, visit the [documentation](README.md).

