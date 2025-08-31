import shap
import matplotlib.pyplot as plt
import torch
import numpy as np
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

def predict_wrapper(texts, model, tokenizer):
    """Wrapper function for SHAP to make predictions"""
    if isinstance(texts, str):
        texts = [texts]
    
    predictions = []
    for text in texts:
        inputs = tokenizer(text, return_tensors='pt', truncation=True, padding=True, max_length=128)
        with torch.no_grad():
            outputs = model(**inputs)
            # Get probability of phishing class (class 1)
            probabilities = torch.softmax(outputs.logits, dim=-1)
            phishing_prob = probabilities[0, 1].item()  # Get probability of class 1 (phishing)
            predictions.append(phishing_prob)
    
    return np.array(predictions)

def generate_shap_plot(email_text, save_path="docs/shap_example.png", model_path='backend/saved_model'):
    tokenizer = DistilBertTokenizer.from_pretrained(model_path)
    model = DistilBertForSequenceClassification.from_pretrained(model_path)
    model.eval()
    
    # Create a prediction function that SHAP can use
    def model_predict(texts):
        return predict_wrapper(texts, model, tokenizer)
    
    # Use SHAP's text explainer with partition explainer
    explainer = shap.Explainer(model_predict, shap.maskers.Text(tokenizer))
    
    # Generate SHAP values
    shap_values = explainer([email_text])
    
    # Create the plot
    plt.figure(figsize=(12, 6))
    shap.plots.text(shap_values[0], display=False)
    plt.title(f"SHAP Explanation for Phishing Detection")
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"SHAP plot saved to: {save_path}")
    
    # Also print some information
    prediction = model_predict([email_text])[0]
    print(f"Model prediction (probability of phishing): {prediction:.4f}")
    if prediction > 0.5:
        print("Classification: PHISHING")
    else:
        print("Classification: LEGITIMATE")

if __name__ == "__main__":
    generate_shap_plot("Your account has been compromised. Please click the link to secure it.")