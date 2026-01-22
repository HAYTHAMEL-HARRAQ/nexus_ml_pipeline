"""
NEXUS ML Pipeline - MLflow Experiment Tracking
Tracks experiments, metrics, and models
"""

import logging
from typing import Dict, Any, Optional, List
import mlflow
from mlflow.entities import Metric, Param
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class MLflowTracker:
    """Track ML experiments with MLflow"""
    
    def __init__(
        self,
        experiment_name: str = "NEXUS-ML-Pipeline",
        tracking_uri: str = "http://localhost:5000"
    ):
        """
        Initialize MLflow tracker
        
        Args:
            experiment_name: Name of the experiment
            tracking_uri: MLflow server URI
        """
        self.experiment_name = experiment_name
        
        # Set tracking URI
        mlflow.set_tracking_uri(tracking_uri)
        
        # Set experiment
        mlflow.set_experiment(experiment_name)
        
        logger.info(f"MLflow tracker initialized: {experiment_name}")
    
    def start_run(self, run_name: str, tags: Optional[Dict[str, str]] = None):
        """Start a new MLflow run"""
        mlflow.start_run(run_name=run_name)
        
        if tags:
            mlflow.set_tags(tags)
        
        logger.info(f"Started MLflow run: {run_name}")
    
    def log_params(self, params: Dict[str, Any]):
        """Log parameters"""
        mlflow.log_params(params)
        logger.info(f"Logged {len(params)} parameters")
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log metrics"""
        for key, value in metrics.items():
            mlflow.log_metric(key, value, step=step)
        logger.info(f"Logged {len(metrics)} metrics")
    
    def log_model(
        self,
        model,
        artifact_path: str = "model",
        framework: str = "sklearn"
    ):
        """
        Log model
        
        Args:
            model: Model object
            artifact_path: Path to save model
            framework: Framework type (sklearn, tensorflow, pytorch)
        """
        if framework == "sklearn":
            mlflow.sklearn.log_model(model, artifact_path)
        elif framework == "tensorflow":
            mlflow.tensorflow.log_model(model, artifact_path)
        elif framework == "pytorch":
            mlflow.pytorch.log_model(model, artifact_path)
        
        logger.info(f"Logged {framework} model: {artifact_path}")
    
    def log_artifact(self, local_path: str, artifact_path: str = None):
        """Log artifact (file)"""
        mlflow.log_artifact(local_path, artifact_path)
        logger.info(f"Logged artifact: {local_path}")
    
    def log_artifacts(self, local_dir: str, artifact_path: str = None):
        """Log artifacts (directory)"""
        mlflow.log_artifacts(local_dir, artifact_path)
        logger.info(f"Logged artifacts from: {local_dir}")
    
    def log_dict(self, data: Dict, filename: str):
        """Log dictionary as JSON"""
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        mlflow.log_artifact(filename)
        logger.info(f"Logged dict: {filename}")
    
    def end_run(self):
        """End current run"""
        mlflow.end_run()
        logger.info("Ended MLflow run")
    
    def get_run_id(self) -> str:
        """Get current run ID"""
        return mlflow.active_run().info.run_id
    
    def log_training_summary(
        self,
        model_name: str,
        framework: str,
        train_metrics: Dict[str, float],
        val_metrics: Dict[str, float],
        test_metrics: Dict[str, float],
        hyperparams: Dict[str, Any],
        training_time: float
    ):
        """Log complete training summary"""
        
        # Log hyperparameters
        self.log_params(hyperparams)
        
        # Log metrics
        for key, value in train_metrics.items():
            mlflow.log_metric(f"train_{key}", value)
        
        for key, value in val_metrics.items():
            mlflow.log_metric(f"val_{key}", value)
        
        for key, value in test_metrics.items():
            mlflow.log_metric(f"test_{key}", value)
        
        # Log training time
        mlflow.log_metric("training_time_seconds", training_time)
        
        # Log tags
        mlflow.set_tags({
            "model_name": model_name,
            "framework": framework,
            "status": "completed"
        })
        
        logger.info(f"Logged training summary for {model_name}")


class ExperimentManager:
    """Manage multiple experiments"""
    
    def __init__(self, tracking_uri: str = "http://localhost:5000"):
        """Initialize experiment manager"""
        mlflow.set_tracking_uri(tracking_uri)
        self.tracking_uri = tracking_uri
    
    def list_experiments(self) -> List[Dict]:
        """List all experiments"""
        experiments = mlflow.search_experiments()
        return [
            {
                'name': exp.name,
                'experiment_id': exp.experiment_id,
                'artifact_location': exp.artifact_location
            }
            for exp in experiments
        ]
    
    def get_experiment_runs(self, experiment_name: str) -> List[Dict]:
        """Get runs for an experiment"""
        experiment = mlflow.get_experiment_by_name(experiment_name)
        
        if not experiment:
            logger.warning(f"Experiment not found: {experiment_name}")
            return []
        
        runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
        
        return [
            {
                'run_id': run.info.run_id,
                'run_name': run.info.run_name,
                'status': run.info.status,
                'start_time': run.info.start_time,
                'end_time': run.info.end_time,
                'metrics': run.data.metrics,
                'params': run.data.params
            }
            for run in runs
        ]
    
    def compare_runs(self, run_ids: List[str]) -> Dict:
        """Compare multiple runs"""
        comparison = {
            'runs': []
        }
        
        for run_id in run_ids:
            run = mlflow.get_run(run_id)
            comparison['runs'].append({
                'run_id': run_id,
                'metrics': run.data.metrics,
                'params': run.data.params
            })
        
        return comparison
    
    def get_best_run(
        self,
        experiment_name: str,
        metric_name: str,
        mode: str = "max"
    ) -> Optional[Dict]:
        """Get best run by metric"""
        runs = self.get_experiment_runs(experiment_name)
        
        if not runs:
            return None
        
        # Find best run
        best_run = max(
            runs,
            key=lambda r: r['metrics'].get(metric_name, float('-inf') if mode == 'max' else float('inf'))
        ) if mode == 'max' else min(
            runs,
            key=lambda r: r['metrics'].get(metric_name, float('inf'))
        )
        
        return best_run


def example_tracking():
    """Example experiment tracking"""
    
    tracker = MLflowTracker(experiment_name="demo-experiment")
    
    # Start run
    tracker.start_run(
        run_name="random-forest-v1",
        tags={"model_type": "classification", "dataset": "iris"}
    )
    
    # Log parameters
    tracker.log_params({
        "n_estimators": 100,
        "max_depth": 10,
        "learning_rate": 0.1
    })
    
    # Log metrics
    tracker.log_metrics({
        "accuracy": 0.95,
        "precision": 0.94,
        "recall": 0.96,
        "f1": 0.95
    })
    
    # Log training summary
    tracker.log_training_summary(
        model_name="RandomForest",
        framework="sklearn",
        train_metrics={"accuracy": 0.97, "loss": 0.05},
        val_metrics={"accuracy": 0.95, "loss": 0.08},
        test_metrics={"accuracy": 0.94, "loss": 0.10},
        hyperparams={"n_estimators": 100, "max_depth": 10},
        training_time=45.5
    )
    
    # End run
    tracker.end_run()
    
    # List experiments
    manager = ExperimentManager()
    experiments = manager.list_experiments()
    print(f"Experiments: {experiments}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    example_tracking()

