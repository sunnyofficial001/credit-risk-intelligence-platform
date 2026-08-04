# Developer Guide

Welcome to the **Credit Risk Intelligence Platform**! This guide helps you set up the development environment, train models, and run the backend/frontend services locally.

## Project Structure
* `api/`: FastAPI backend server.
* `frontend/`: React + TypeScript frontend application.
* `scripts/`: MLOps and training scripts.
* `models/`: ML model classes (Scorecard, Challengers).
* `monitoring/`: Drift detection logic.
* `validation/`: SR 11-7 validation logic.
* `risk_analytics/`: Portfolio aggregation logic.

## 1. Initial Setup

### Python Environment
Ensure you have Python 3.10+ installed.
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Environment Variables
Copy the `.env.example` file to `.env`:
```bash
cp .env.example .env
```
Ensure `REQUIRE_AUTH=false` is set in `.env` for easy local testing.

## 2. Model Training & Caching
The API requires trained models and cached analytics to start. Run the training script first:
```bash
python scripts/train.py
```
This will:
1. Load data from `data/home_credit_sample.csv`
2. Train the Champion WoE Scorecard and Challenger models.
3. Compute metrics and deciles.
4. Save artifacts to the `mlflow_experiments/` directory.

## 3. Running Services

### Backend (FastAPI)
Start the backend server on port 8001:
```bash
uvicorn api.main:app --reload --port 8001
```
View the interactive Swagger docs at http://localhost:8001/docs.

### Frontend (React)
Open a new terminal window:
```bash
cd frontend
npm install
npm start
```
The frontend will open at http://localhost:3000.

## 4. Code Quality & Testing
The project uses `pytest` for backend testing.
```bash
python -m pytest tests/
```
