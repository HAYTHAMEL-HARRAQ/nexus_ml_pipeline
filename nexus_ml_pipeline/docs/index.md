# NEXUS ML Pipeline - Documentation

Welcome to the NEXUS ML Pipeline documentation!

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Installation Guide](#installation-guide)
3. [Quick Start](#quick-start)
4. [Core Components](#core-components)
5. [API Reference](#api-reference)
6. [Deployment Guide](#deployment-guide)
7. [Troubleshooting](#troubleshooting)

## Architecture Overview

NEXUS ML Pipeline follows a microservices architecture designed for scalability and maintainability:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Sources  │───▶│  Kafka Cluster  │───▶│   Spark Engine  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Model Training │◀───│   MLflow Store  │◀───│Feature Pipeline │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Model Serving  │───▶│  FastAPI Layer  │───▶│   Applications  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────┐    ┌─────────────────┐
│  Monitoring     │◀───│  Prometheus     │
└─────────────────┘    └─────────────────┘
```

## Installation Guide

### System Requirements

- **Operating System**: Linux, macOS, or Windows
- **RAM**: Minimum 8GB (16GB recommended)
- **Disk Space**: 20GB free space
- **Docker**: Version 20.10+
- **Python**: 3.8+

### Installation Steps

1. **Clone the Repository**
```bash
git clone https://github.com/yourusername/nexus-ml-pipeline.git
cd nexus-ml-pipeline
```

2. **Install Dependencies**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install package
pip install -e .
```

3. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Start Services**
```bash
docker-compose up -d
```

## Quick Start

See our [Quick Start Guide](notebooks/quick_start_guide.ipynb) for a hands-on tutorial.

## Core Components

### Data Layer

**Kafka Producer** (`src/data/kafka_producer.py`)
- Handles real-time data streaming
- Supports various data generators
- Configurable batching and compression

**Spark Processor** (`src/data/spark_processor.py`)
- Distributed data processing
- Feature engineering pipelines
- Data validation and cleaning

### Model Layer

**Model Factory** (`src/models/model_factory.py`)
- Creates Scikit-learn, TensorFlow, and PyTorch models
- Standardized model interfaces
- Model evaluation utilities

**MLflow Tracker** (`src/training/mlflow_tracker.py`)
- Experiment tracking
- Model versioning
- Parameter and metric logging

### Serving Layer

**FastAPI Server** (`src/serving/api.py`)
- RESTful API endpoints
- Real-time predictions
- Async request handling
- Health monitoring

## API Reference

### Health Endpoints

```
GET /health
GET /api/v1/info
```

### Model Endpoints

```
GET /api/v1/models
GET /api/v1/models/{model_name}
```

### Prediction Endpoints

```
POST /api/v1/predict
POST /api/v1/batch-predict
```

### Training Endpoints

```
POST /api/v1/train
POST /api/v1/evaluate
```

## Deployment Guide

### Docker Deployment

```bash
# Build image
docker build -t nexus-ml-pipeline .

# Run container
docker run -p 8000:8000 nexus-ml-pipeline
```

### Kubernetes Deployment

```bash
# Apply manifests
kubectl apply -f k8s/

# Check status
kubectl get pods
kubectl get services
```

### Cloud Deployment

**AWS Deployment:**
```bash
# Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com
docker tag nexus-ml-pipeline:latest <account>.dkr.ecr.<region>.amazonaws.com/nexus-ml-pipeline:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/nexus-ml-pipeline:latest
```

## Troubleshooting

### Common Issues

**1. Kafka Connection Failed**
```
Error: Connection refused to localhost:9092
Solution: Ensure Kafka is running with docker-compose up -d kafka
```

**2. MLflow Tracking Error**
```
Error: Could not connect to MLflow server
Solution: Check MLflow service status and tracking URI configuration
```

**3. Spark Initialization Failed**
```
Error: Could not initialize Spark session
Solution: Verify Java installation and SPARK_HOME environment variable
```

**4. Docker Permission Denied**
```
Error: Permission denied while trying to connect to the Docker daemon
Solution: Add user to docker group or run with sudo
```

### Debugging Tips

1. **Check Service Status**
```bash
docker-compose ps
docker-compose logs <service_name>
```

2. **Verify Configuration**
```bash
cat .env
docker-compose config
```

3. **Test Individual Components**
```bash
# Test Kafka
python -c "from src.data.kafka_producer import DataStreamProducer; print('Kafka OK')"

# Test Models
python -c "from src.models.model_factory import SklearnModelFactory; print('Models OK')"
```

## Best Practices

### Development
- Use virtual environments
- Follow PEP 8 style guide
- Write unit tests for new features
- Document public APIs

### Production
- Monitor resource usage
- Implement proper logging
- Set up alerting for critical metrics
- Regular backup of model artifacts

### Security
- Never commit sensitive data
- Use environment variables for secrets
- Implement authentication for APIs
- Regular security audits

## Support

For issues and questions:
- 🐛 [Issue Tracker](https://github.com/yourusername/nexus-ml-pipeline/issues)
- 💬 [Discussions](https://github.com/yourusername/nexus-ml-pipeline/discussions)
- 📧 Email: your.email@example.com

## Contributing

See [Contributing Guidelines](CONTRIBUTING.md) for details on how to contribute to this project.