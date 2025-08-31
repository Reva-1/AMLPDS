# Adversarial Robust Phishing Detector

This is a full-stack adversarial phishing detection system with user login, multi-dataset support, advanced analytics, and a modern 3D dashboard.

**Backend:** Python/Flask/DistilBERT/TextAttack/SHAP  
**Frontend:** Bootstrap, Plotly, Three.js, Flask-Login  
**Dataset:** Included in `/data` folder

## Important: Large Files Download

Due to GitHub's file size limitations, the following files need to be downloaded separately:

### Required Model Files
Download these files and place them in `backend/saved_model/`:
- model.safetensors
- config.json
- special_tokens_map.json
- tokenizer_config.json
- vocab.txt

### Required Dataset Files
Download these files and place them in `data/`:
- legitimate_emails.csv
- phishing_emails.csv
- phishing_legitimate_sample.csv

### Model Checkpoints (Optional)
If you want to use the pre-trained checkpoints, download these files and place them in `deep_learning_models/results/`:
- checkpoint-1/ (directory with model files)
- checkpoint-3/ (directory with model files)

You can download all these files from: [Google Drive Link] or [Alternative Link]
(Please contact the repository owner for access to the files)

## How to Run (Local)

1. **Download required files:**  
   Download and place the model and dataset files as described above.

2. **Install dependencies:**  
   `pip install -r requirements.txt`

3. **Train model:**  
   `python deep_learning_models/train_model.py data/phishing_legitimate_sample.csv`
   (Skip if you downloaded and placed the pre-trained model files)

4. **Generate SHAP plot:**  
   `python explainability/generate_shap_plot.py`

5. **Initialize DB:**  
   `python backend/db.py`

6. **Run Flask app:**  
   `python frontend/app.py`

7. **Visit:**  
   [http://localhost:5000](http://localhost:5000)

## Docker

Build and run with:
```
docker-compose up --build
```
Note: Make sure you have downloaded and placed all required model and dataset files before building the Docker container.

## Features

- Multi-user login/registration (Flask-Login)
- Multi-dataset support (select on homepage)
- Train model on any dataset
- SHAP explanations (dashboard modal)
- Animated 3D dashboard (Three.js background, animated cards)
- Advanced dashboard (search, filter, interactive charts)
- SQLite logging per user

See `docs/report.md` and diagrams for full details.

## File Structure

```
.
├── backend/
│   ├── saved_model/          # Download model files here
│   └── ...
├── data/                     # Download dataset files here
├── deep_learning_models/
│   ├── results/             # Download checkpoints here (optional)
│   └── ...
└── ...
```