import torch
import logging
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
from config import MODEL_PATH

logger = logging.getLogger(__name__)

class Detector:
    def __init__(self, model_path=MODEL_PATH):
        try:
            logger.info(f"Loading model from {model_path}")
            self.tokenizer = DistilBertTokenizer.from_pretrained(model_path)
            self.model = DistilBertForSequenceClassification.from_pretrained(model_path)
            self.model.eval()
        except Exception as e:
            logger.error(f"Failed to initialize model: {str(e)}")
            raise RuntimeError(f"Model initialization failed: {str(e)}")

    def predict(self, text):
        if not text or not isinstance(text, str):
            logger.error(f"Invalid input text: {text}")
            raise ValueError("Input text must be a non-empty string")
            
        try:
            # Tokenize with proper error handling
            inputs = self.tokenizer(
                text, 
                return_tensors='pt', 
                truncation=True, 
                padding=True, 
                max_length=128
            )
            
            # Make prediction
            with torch.no_grad():
                outputs = self.model(**inputs)
                pred = torch.argmax(outputs.logits, dim=1).item()
                conf = torch.softmax(outputs.logits, dim=1).max().item()
                
            prediction = 'phishing' if pred == 1 else 'legitimate'
            logger.debug(f"Prediction: {prediction} with confidence: {conf:.2f}")
            
            return prediction, conf
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise RuntimeError(f"Failed to make prediction: {str(e)}")