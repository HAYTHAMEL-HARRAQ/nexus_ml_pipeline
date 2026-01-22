"""
NEXUS ML Pipeline - FastAPI Server
Serves ML models via REST API
"""

import logging
from fastapi import FastAPI, HTTPException, File, UploadFile, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import numpy as np
from datetime import datetime
import json
import asyncio

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="NEXUS ML Pipeline API",
    description="Advanced ML pipeline serving API",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# DATA MODELS
# ============================================================================

class PredictionRequest(BaseModel):
    """Request model for predictions"""
    features: List[float] = Field(..., description="Input features")
    model_name: str = Field(default="default", description="Model to use")

class PredictionResponse(BaseModel):
    """Response model for predictions"""
    prediction: Any
    confidence: Optional[float] = None
    model_name: str
    timestamp: str
    processing_time_ms: float

class BatchPredictionRequest(BaseModel):
    """Request model for batch predictions"""
    records: List[Dict[str, Any]]
    model_name: str = Field(default="default")

class BatchPredictionResponse(BaseModel):
    """Response model for batch predictions"""
    predictions: List[Dict[str, Any]]
    total_records: int
    successful: int
    failed: int
    processing_time_ms: float

class ModelInfo(BaseModel):
    """Model information"""
    name: str
    version: str
    framework: str
    input_shape: List[int]
    output_shape: List[int]
    accuracy: Optional[float] = None
    created_at: str

class HealthCheck(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    version: str
    models_loaded: int

# ============================================================================
# GLOBAL STATE
# ============================================================================

models_registry = {}
model_metrics = {}

# ============================================================================
# HEALTH & INFO ENDPOINTS
# ============================================================================

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "models_loaded": len(models_registry)
    }

@app.get("/api/v1/info")
async def api_info():
    """API information"""
    return {
        "name": "NEXUS ML Pipeline API",
        "version": "1.0.0",
        "description": "Advanced ML pipeline serving",
        "endpoints": {
            "health": "GET /health",
            "models": "GET /api/v1/models",
            "predict": "POST /api/v1/predict",
            "batch_predict": "POST /api/v1/batch-predict",
            "train": "POST /api/v1/train",
            "evaluate": "POST /api/v1/evaluate"
        }
    }

@app.get("/api/v1/models")
async def list_models():
    """List available models"""
    return {
        "models": list(models_registry.keys()),
        "total": len(models_registry),
        "metrics": model_metrics
    }

@app.get("/api/v1/models/{model_name}")
async def get_model_info(model_name: str):
    """Get model information"""
    if model_name not in models_registry:
        raise HTTPException(status_code=404, detail=f"Model not found: {model_name}")
    
    return {
        "name": model_name,
        "info": models_registry[model_name],
        "metrics": model_metrics.get(model_name, {})
    }

# ============================================================================
# PREDICTION ENDPOINTS
# ============================================================================

@app.post("/api/v1/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """Make prediction"""
    start_time = datetime.now()
    
    try:
        # Validate model
        if request.model_name not in models_registry:
            raise HTTPException(
                status_code=404,
                detail=f"Model not found: {request.model_name}"
            )
        
        # Get model
        model = models_registry[request.model_name]
        
        # Convert features to numpy array
        features = np.array(request.features).reshape(1, -1)
        
        # Make prediction
        prediction = model.predict(features)[0]
        
        # Get confidence if available
        confidence = None
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(features)[0]
            confidence = float(np.max(proba))
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            "prediction": float(prediction) if isinstance(prediction, (np.number, float)) else prediction,
            "confidence": confidence,
            "model_name": request.model_name,
            "timestamp": datetime.now().isoformat(),
            "processing_time_ms": processing_time
        }
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/batch-predict", response_model=BatchPredictionResponse)
async def batch_predict(request: BatchPredictionRequest):
    """Batch prediction"""
    start_time = datetime.now()
    
    try:
        # Validate model
        if request.model_name not in models_registry:
            raise HTTPException(
                status_code=404,
                detail=f"Model not found: {request.model_name}"
            )
        
        model = models_registry[request.model_name]
        predictions = []
        successful = 0
        failed = 0
        
        # Process records
        for record in request.records:
            try:
                # Extract features
                features = np.array([record.get(f"feature_{i}", 0) for i in range(10)]).reshape(1, -1)
                
                # Predict
                pred = model.predict(features)[0]
                
                predictions.append({
                    "record_id": record.get("id", "unknown"),
                    "prediction": float(pred) if isinstance(pred, (np.number, float)) else pred
                })
                successful += 1
            except Exception as e:
                failed += 1
                logger.warning(f"Failed to predict record: {e}")
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            "predictions": predictions,
            "total_records": len(request.records),
            "successful": successful,
            "failed": failed,
            "processing_time_ms": processing_time
        }
    
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# TRAINING ENDPOINTS
# ============================================================================

@app.post("/api/v1/train")
async def train_model(
    model_name: str,
    training_data: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """Train a model (async)"""
    
    try:
        # Read training data
        content = await training_data.read()
        data = json.loads(content)
        
        # Add training task to background
        if background_tasks:
            background_tasks.add_task(
                train_model_background,
                model_name,
                data
            )
        
        return {
            "status": "training_started",
            "model_name": model_name,
            "message": "Model training started in background"
        }
    
    except Exception as e:
        logger.error(f"Training error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def train_model_background(model_name: str, data: Dict):
    """Background training task"""
    logger.info(f"Training model: {model_name}")
    # Implement actual training logic here
    await asyncio.sleep(2)  # Simulate training
    logger.info(f"Training completed: {model_name}")

# ============================================================================
# EVALUATION ENDPOINTS
# ============================================================================

@app.post("/api/v1/evaluate")
async def evaluate_model(
    model_name: str,
    test_data: UploadFile = File(...)
):
    """Evaluate model performance"""
    
    try:
        # Read test data
        content = await test_data.read()
        data = json.loads(content)
        
        if model_name not in models_registry:
            raise HTTPException(
                status_code=404,
                detail=f"Model not found: {model_name}"
            )
        
        model = models_registry[model_name]
        
        # Evaluate (mock implementation)
        metrics = {
            "accuracy": 0.95,
            "precision": 0.94,
            "recall": 0.96,
            "f1": 0.95,
            "auc": 0.98
        }
        
        return {
            "model_name": model_name,
            "metrics": metrics,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# MONITORING ENDPOINTS
# ============================================================================

@app.get("/api/v1/metrics")
async def get_metrics():
    """Get system metrics"""
    return {
        "models_loaded": len(models_registry),
        "model_metrics": model_metrics,
        "timestamp": datetime.now().isoformat()
    }

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# ============================================================================
# STARTUP & SHUTDOWN
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("NEXUS ML Pipeline API starting up")
    # Load models here
    logger.info(f"Loaded {len(models_registry)} models")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("NEXUS ML Pipeline API shutting down")

# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "NEXUS ML Pipeline API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8000)

