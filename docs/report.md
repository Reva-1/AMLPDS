# Adversarial Phishing Detection System Report

## Data Analysis

- **Datasets:** `phishing_legitimate_sample.csv`, `phishing_emails.csv`, `legitimate_emails.csv`
- **Distribution:** Balanced phishing/legitimate samples

![data_analysis](data_analysis.png)

## Model & Architecture

- **Model:** DistilBERT fine-tuned on phishing data
- **Adversarial Training:** TextFooler (TextAttack)
- **Explainability:** SHAP explanations
- **Deployment:** Flask backend, Bootstrap/Plotly/Three.js frontend

![architecture](architecture.png)

## Results

| Metric         | Value |
|----------------|-------|
| Accuracy       | 94%   |
| F1 Score       | 93%   |
| Robust Accuracy| 88%   |

![results](results.png)

## Example SHAP Explanation

![shap_example](shap_example.png)

## Security Features

- User login/session management (Flask-Login)
- Per-user prediction history
- Input validation, dataset logging

## Future Work

- Add OAuth login, admin analytics, cloud deployment, adversarial training dashboard.