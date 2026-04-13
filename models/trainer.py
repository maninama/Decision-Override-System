"""
ML Model Training Module
Handles model training, evaluation, and serialization
"""
import pickle
import logging
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from config.settings import config

logger = logging.getLogger(__name__)


class MLModelTrainer:
    """Machine Learning Model Trainer"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = ['transaction_amount', 'frequency_last_24h', 
                             'historical_success_rate', 'anomaly_score']
        self.metrics = {}
    
    def load_training_data(self, data_path=None):
        """Load training data from file or generate synthetic data"""
        if data_path:
            try:
                df = pd.read_csv(data_path)
                logger.info(f"Training data loaded from {data_path}")
                return df
            except Exception as e:
                logger.error(f"Error loading training data: {e}")
                raise
        else:
            # Generate synthetic training data
            logger.info("Generating synthetic training data")
            return self._generate_synthetic_data()
    
    def _generate_synthetic_data(self, n_samples=1000):
        """Generate synthetic training data for demonstration"""
        np.random.seed(42)
        
        data = {
            'transaction_amount': np.random.uniform(1000, 100000, n_samples),
            'frequency_last_24h': np.random.randint(0, 20, n_samples),
            'historical_success_rate': np.random.uniform(0, 1, n_samples),
            'anomaly_score': np.random.uniform(0, 1, n_samples),
        }
        
        df = pd.DataFrame(data)
        
        # Create label based on business logic
        df['label'] = ((df['transaction_amount'] < 50000) & 
                       (df['frequency_last_24h'] < 10) & 
                       (df['historical_success_rate'] > 0.6) & 
                       (df['anomaly_score'] < 0.7)).astype(int)
        
        # Add some noise
        noise_indices = np.random.choice(len(df), int(0.1 * len(df)), replace=False)
        df.loc[noise_indices, 'label'] = 1 - df.loc[noise_indices, 'label']
        
        logger.info(f"Generated {len(df)} synthetic training samples")
        return df
    
    def preprocess_data(self, df):
        """Preprocess and validate data"""
        logger.info("Preprocessing data")
        
        # Handle missing values
        df = df.fillna(df.median(numeric_only=True))
        
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Ensure correct data types
        for col in self.feature_names:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Detect and handle outliers using IQR
        for col in self.feature_names:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            # Cap outliers instead of removing
            df[col] = df[col].clip(lower_bound, upper_bound)
        
        logger.info(f"Data preprocessing complete. Shape: {df.shape}")
        return df
    
    def train(self, data_path=None, test_size=0.2, random_state=42):
        """Train the ML model"""
        logger.info("Starting model training")
        
        # Load and preprocess data
        df = self.load_training_data(data_path)
        df = self.preprocess_data(df)
        
        # Split features and target
        X = df[self.feature_names]
        y = df['label']
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        logger.info(f"Training set size: {len(X_train)}, Test set size: {len(X_test)}")
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest model
        logger.info("Training Random Forest Classifier")
        
        param_grid = {
            'n_estimators': [100, 200],
            'max_depth': [10, 15, None],
            'min_samples_split': [2, 5],
            'min_samples_leaf': [1, 2]
        }
        
        base_model = RandomForestClassifier(random_state=random_state, n_jobs=-1)
        
        grid_search = GridSearchCV(
            base_model, param_grid, cv=3, scoring='f1', n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X_train_scaled, y_train)
        
        self.model = grid_search.best_estimator_
        
        logger.info(f"Best parameters: {grid_search.best_params_}")
        
        # Evaluate model
        self._evaluate_model(X_train_scaled, X_test_scaled, y_train, y_test)
        
        logger.info("Model training completed successfully")
        
        return self.model
    
    def _evaluate_model(self, X_train, X_test, y_train, y_test):
        """Evaluate model performance"""
        # Training predictions
        y_train_pred = self.model.predict(X_train)
        y_train_pred_proba = self.model.predict_proba(X_train)[:, 1]
        
        # Testing predictions
        y_test_pred = self.model.predict(X_test)
        y_test_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        self.metrics = {
            'train_accuracy': accuracy_score(y_train, y_train_pred),
            'test_accuracy': accuracy_score(y_test, y_test_pred),
            'precision': precision_score(y_test, y_test_pred),
            'recall': recall_score(y_test, y_test_pred),
            'f1_score': f1_score(y_test, y_test_pred),
            'auc_roc': roc_auc_score(y_test, y_test_pred_proba),
            'confusion_matrix': confusion_matrix(y_test, y_test_pred).tolist()
        }
        
        logger.info("Model Evaluation Metrics:")
        logger.info(f"  Train Accuracy: {self.metrics['train_accuracy']:.4f}")
        logger.info(f"  Test Accuracy: {self.metrics['test_accuracy']:.4f}")
        logger.info(f"  Precision: {self.metrics['precision']:.4f}")
        logger.info(f"  Recall: {self.metrics['recall']:.4f}")
        logger.info(f"  F1 Score: {self.metrics['f1_score']:.4f}")
        logger.info(f"  AUC-ROC: {self.metrics['auc_roc']:.4f}")
    
    def save_model(self, path=None):
        """Serialize and save trained model"""
        if path is None:
            path = config.MODEL_PATH
        
        if self.model is None:
            logger.error("No model to save. Train model first.")
            raise ValueError("Model not trained")
        
        try:
            # Save model and scaler
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names,
                'metrics': self.metrics
            }
            
            with open(path, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Model saved to {path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise
    
    def load_model(self, path=None):
        """Load serialized model"""
        if path is None:
            path = config.MODEL_PATH
        
        try:
            with open(path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_names = model_data['feature_names']
            self.metrics = model_data.get('metrics', {})
            
            logger.info(f"Model loaded from {path}")
            return self.model
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def predict(self, features_dict):
        """
        Make prediction with probability
        
        Args:
            features_dict: Dictionary with feature names as keys
            
        Returns:
            dict with prediction and probability
        """
        if self.model is None:
            raise ValueError("Model not loaded. Load or train model first.")
        
        # Create feature array in correct order
        features = np.array([[
            features_dict['transaction_amount'],
            features_dict['frequency_last_24h'],
            features_dict['historical_success_rate'],
            features_dict['anomaly_score']
        ]])
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Get prediction and probability
        prediction = self.model.predict(features_scaled)[0]
        probability = self.model.predict_proba(features_scaled)[0][1]
        
        return {
            'prediction': 'ALLOW' if prediction == 1 else 'REJECT',
            'probability': float(probability)
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    trainer = MLModelTrainer()
    trainer.train()
    trainer.save_model()
    
    print("\nModel Metrics:")
    for metric, value in trainer.metrics.items():
        print(f"  {metric}: {value}")
