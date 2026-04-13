"""
ML Model Loader
Loads and manages the trained ML model for predictions
"""
import logging
from models.trainer import MLModelTrainer
from config.settings import config

logger = logging.getLogger(__name__)


class ModelLoader:
    """Singleton model loader"""
    
    _instance = None
    _model_trainer = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize and load model"""
        try:
            self._model_trainer = MLModelTrainer()
            self._model_trainer.load_model()
            logger.info("Model loaded successfully")
        except FileNotFoundError:
            logger.warning("Model file not found. Training new model...")
            self._model_trainer = MLModelTrainer()
            self._model_trainer.train()
            self._model_trainer.save_model()
            logger.info("New model trained and saved")
        except Exception as e:
            logger.error(f"Error initializing model: {e}")
            raise
    
    def predict(self, features_dict):
        """Make prediction using loaded model"""
        return self._model_trainer.predict(features_dict)
    
    def get_model_metrics(self):
        """Get model evaluation metrics"""
        return self._model_trainer.metrics


def get_model_loader():
    """Factory function to get model loader instance"""
    return ModelLoader()
