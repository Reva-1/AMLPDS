import shap
import torch
import numpy as np
import logging
from backend.detection import Detector
from config import MODEL_PATH

logger = logging.getLogger(__name__)

class SHAPExplainer:
    def __init__(self, model_path=MODEL_PATH):
        try:
            logger.info("Initializing SHAP explainer")
            self.detector = Detector(model_path)
            
            # Create a prediction function that SHAP can use
            def model_predict(texts):
                if isinstance(texts, str):
                    texts = [texts]
                
                predictions = []
                for text in texts:
                    try:
                        inputs = self.detector.tokenizer(
                            text, 
                            return_tensors='pt', 
                            truncation=True, 
                            padding=True, 
                            max_length=128
                        )
                        with torch.no_grad():
                            outputs = self.detector.model(**inputs)
                            probabilities = torch.softmax(outputs.logits, dim=-1)
                            phishing_prob = probabilities[0, 1].item()
                            predictions.append(phishing_prob)
                    except Exception as e:
                        logger.error(f"Error in model prediction: {str(e)}")
                        predictions.append(0.5)  # neutral prediction on error
                
                return np.array(predictions)
            
            # Initialize SHAP explainer
            self.explainer = shap.Explainer(
                model_predict, 
                shap.maskers.Text(self.detector.tokenizer)
            )
            logger.info("SHAP explainer initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize SHAP explainer: {str(e)}")
            raise RuntimeError(f"SHAP initialization failed: {str(e)}")

    def explain(self, text):
        if not text or not isinstance(text, str):
            logger.error(f"Invalid input text for explanation: {text}")
            return self._error_explanation("Input text must be a non-empty string")
            
        try:
            logger.debug(f"Generating SHAP explanation for text: {text[:100]}...")
            
            # Get SHAP values
            shap_values = self.explainer([text])
            
            # Convert numpy arrays to Python lists and handle NaN values
            values = shap_values.values[0].tolist()
            values = [float(v) if not np.isnan(v) else 0.0 for v in values]
            
            # Get word tokens
            words = text.split()
            tokens = words[:len(values)]
            
            if not tokens:
                return self._error_explanation("No valid tokens found in input text")
            
            # Sort by importance
            token_importance = list(zip(tokens, values))
            token_importance.sort(key=lambda x: abs(x[1]), reverse=True)
            
            # Take top 20 most important tokens
            top_tokens = token_importance[:20]
            tokens, values = zip(*top_tokens) if top_tokens else ([], [])
            
            # Create explanation
            explanation = {
                'values': list(values),
                'data': list(tokens),
                'base_value': float(shap_values.base_values[0]),
                'positive_color': '#198754',  # Bootstrap success color
                'negative_color': '#dc3545'   # Bootstrap danger color
            }
            
            logger.debug("SHAP explanation generated successfully")
            return explanation
            
        except Exception as e:
            logger.error(f"Error generating SHAP explanation: {str(e)}")
            return self._error_explanation(str(e))
    
    def _error_explanation(self, error_msg):
        """Create a minimal explanation object for error cases"""
        return {
            'values': [],
            'data': [],
            'base_value': 0.5,
            'error': error_msg,
            'positive_color': '#198754',
            'negative_color': '#dc3545'
        }