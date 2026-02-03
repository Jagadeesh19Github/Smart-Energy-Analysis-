# Power Analysis + Theft Detection - Implementation Plan

## Overview

This project performs **power consumption analysis, forecasting, and theft detection** using multiple datasets and both traditional ML and advanced DL approaches. The system processes real-time power data, trains forecasting models, detects anomalies/theft patterns, and provides a web-based dashboard for visualization and insights.

**Current State:**
- ✅ Three datasets available (520MB+ total):
  - **Dataset 1 (Archive 3)**: Energy Production (2.7MB, hourly generation data)
  - **Dataset 2 (Archive 5)**: Smart Meter (352MB, household consumption + demographics)
  - **Dataset 3 (Archive 6)**: Power Consumption (175MB, with theft FLAG labels)
- ✅ Dependencies installed: PySpark 4.1.1, TensorFlow 2.20.0, Keras 3.13.1
- ✅ Initial pipeline code ready
- ❌ No models trained yet  
- ❌ Theft detection module not implemented

## Data Source Analysis

### Dataset 1: Energy Production (`archive (3)/Energy Production Dataset.csv`)
**Size:** 2.7 MB  
**Features:**
- `Date`, `Start_Hour`, `End_Hour`
- `Source` - Energy source type
- `Day_of_Year`, `Day_Name`, `Month_Name`, `Season`
- `Production` - Energy production value

**Use Case:** Production vs consumption correlation, supply-demand analysis

### Dataset 2: Smart Meter (`archive (5)/`)
**Size:** 352 MB  
**Key Files:**
- `daily_dataset.csv` - Daily aggregated consumption per household
- `informations_households.csv` - Household IDs with demographics (ACORN groups)
- `weather_daily_darksky.csv` - Weather data
- `halfhourly_dataset/` - High-resolution consumption data

**Features:**
- `LCLid` - Household identifier
- `day` - Date
- `energy_median`, `energy_mean`, `energy_max`, `energy_min`, `energy_std`, `energy_sum`
- `Acorn_grouped` - Demographic classification (Affluent, Comfortable, Adversity)

**Use Case:** Normal consumption profiling, demographic-based patterns, weather correlation

### Dataset 3: Power Consumption with Theft FLAG (`archive (6)/data.csv`)
**Size:** 175 MB  
**Features:**
- `CONS_NO` - Consumer identifier
- `FLAG` - **Theft indicator (0=Normal, 1=Theft)**
- 1034 date columns (2014/1/1 to 2016/10/31) with daily consumption values

**Use Case:** Supervised theft classification, anomaly detection

---

## User Review Required

> [!IMPORTANT]
> **Theft Detection Approach**
>
> The system will use a **multi-method theft detection** strategy:
> 1. **Supervised Classification** - Using FLAG labels from Dataset 3 to train theft classifiers
> 2. **Unsupervised Anomaly Detection** - Using Isolation Forest and VAE to detect outliers
> 3. **Consumption Pattern Analysis** - Comparing against demographic/weather-normalized baselines
>
> This hybrid approach maximizes detection accuracy by combining labeled data with pattern-based anomaly detection.

> [!WARNING]
> **Training Time Consideration**
>
> Training DL models (LSTM, Transformer, TCN, VAE) with 50 epochs on 520MB+ data may take **2-6 hours** depending on hardware. We can reduce epochs to 10-20 for faster testing if needed.

---

## Proposed Changes

### 1. Enhanced Data Processing Pipeline

#### [NEW] Multi-Dataset Loader

**File:** `pipeline/multi_dataset_loader.py`

**Purpose:** Unified data loading interface for all three datasets

```python
Functions:
- load_energy_production()  # Dataset 1
- load_smart_meter_data()   # Dataset 2
- load_consumption_with_flags()  # Dataset 3
- merge_datasets_for_theft_detection()
```

#### [MODIFY] [spark_transform.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/pipeline/spark_transform.py)

**Enhancements:**
- Process all three datasets using Spark
- Create unified long-format data with theft flags
- Merge household demographics and weather data
- Feature engineering: consumption ratios, time-based features, weather correlations

#### [MODIFY] [dl_preprocessing.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/pipeline/dl_preprocessing.py)

**Enhancements:**
- Add theft flag to sequence generation
- Create separate datasets for forecasting and theft detection
- Balance class distribution for theft training data
- Generate features: rolling statistics, hour-of-day encoding, day-of-week encoding

---

### 2. Theft Detection Models

#### [NEW] `models/theft_detection/`

Create new directory structure:
```
models/theft_detection/
├── supervised_classifier.py
├── anomaly_detector.py
├── ensemble_theft_model.py
└── train_theft_models.py
```

#### [NEW] Supervised Theft Classifier

**File:** `models/theft_detection/supervised_classifier.py`

**Models to implement:**
1. **XGBoost Classifier** - Gradient boosting on engineered features
2. **Random Forest** - Ensemble decision trees
3. **Neural Network** - MLP for non-linear pattern detection

**Features:**
- Statistical: mean, std, max, min consumption
- Time-based: hour, day, month patterns
- Behavioral: consumption spikes, unusual hour activity
- Comparative: deviation from demographic average

#### [NEW] Anomaly-Based Theft Detector

**File:** `models/theft_detection/anomaly_detector.py`

**Models:**
1. **Isolation Forest** - Traditional ML anomaly detection
2. **Autoencoder** - Deep learning reconstruction error
3. **One-Class SVM** - Novelty detection

**Approach:** Train on normal (FLAG=0) data only, detect theft as anomalies

#### [NEW] Ensemble Theft Model

**File:** `models/theft_detection/ensemble_theft_model.py`

**Purpose:** Combine predictions from multiple models using weighted voting

**Logic:**
```
Theft Score = 0.4×Supervised + 0.3×Anomaly + 0.3×Consumption_Pattern
Decision: Theft if score > threshold (0.5)
```

---

### 3. Enhanced Forecasting Models

#### [MODIFY] [train_all_dl_models.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/models/dl/train_all_dl_models.py)

**Enhancements:**
- Add multi-dataset support
- Include external features (weather, demographics)
- Implement early stopping callbacks
- Add model checkpointing
- Reduce epochs to 20 for faster training (configurable)

#### [NEW] Weather-Augmented Models

**File:** `models/dl/weather_aware_forecasting.py`

**Purpose:** Incorporate weather data into forecasting models
- Temperature, humidity, precipitation correlation
- Improved accuracy for weather-sensitive consumption patterns

---

### 4. Comprehensive Evaluation

#### [MODIFY] [compare_ml_vs_dl.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/evaluation/compare_ml_vs_dl.py)

**Enhancements:**

**Section 1: Forecasting Performance**
- Load and evaluate LSTM, Transformer, TCN models
- Calculate metrics: MAE, RMSE, MAPE, R²
- Generate prediction vs actual plots
- Compare execution time

**Section 2: Theft Detection Performance**
- Evaluate theft classifiers on test data
- Metrics: Accuracy, Precision, Recall, F1-Score, ROC-AUC
- Confusion matrix visualization
- False positive/negative analysis
- Feature importance plots

**Section 3: Integrated Analysis**
- Combined forecasting + theft detection results
- Economic impact analysis (money lost to theft)
- Detection time analysis

**Output:** Professional HTML report with embedded Plotly charts

---

### 5. Advanced Web Application

#### [MODIFY] [app.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/app.py)

**Major Enhancements:**

**New Routes:**

1. **Dashboard (`/`)**
   - Overview statistics
   - Live consumption charts
   - Theft detection summary
   - Model performance metrics

2. **Forecasting (`/forecast`)**
   - Model selector (LSTM, Transformer, TCN)
   - Date range picker
   - Interactive forecast charts
   - Confidence intervals

3. **Theft Detection (`/theft`)**
   - Real-time theft alerts
   - Suspicious consumer list
   - Theft probability heatmap
   - Geographic visualization (if lat/long available)

4. **Analytics (`/analytics`)**
   - Consumption patterns by demographics
   - Weather correlation analysis
   - Time-series decomposition
   - Seasonal trends

**API Endpoints:**

```python
POST /api/predict
  - Input: consumer_id, date_range
  - Output: forecast values with confidence

POST /api/detect_theft
  - Input: consumer_id or consumption_data
  - Output: theft_probability, anomaly_score, classification

GET /api/consumers/suspicious
  - Output: list of consumers with high theft probability

GET /api/statistics
  - Output: system-wide statistics, theft rate, consumption trends

GET /api/models/performance
  - Output: all model accuracy metrics
```

**UI Design:**
- **Color Scheme:** Dark theme with electric blue/purple gradients
- **Typography:** Inter font from Google Fonts
- **Components:**
  - Glassmorphism cards for metrics
  - Animated line charts (Plotly.js)
  - Gradient progress bars
  - Hover effects and micro-animations
  - Responsive grid layout

#### [NEW] `static/` Directory

**Files:**
- `style.css` - Modern CSS with variables, animations
- `dashboard.js` - Interactive chart logic
- `theft_detector.js` - Real-time theft detection UI

#### [NEW] `templates/` Directory

**Files:**
- `base.html` - Base template with navigation
- `dashboard.html` - Main overview page
- `forecast.html` - Forecasting interface
- `theft_detection.html` - Theft analysis page
- `analytics.html` - Advanced analytics dashboard

---

### 6. Configuration Updates

#### [MODIFY] [config.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/config.py)

Add paths for new datasets:
```python
# Dataset Paths
ENERGY_PROD_PATH = os.path.join(BASE_DIR, 'archive (3)', 'Energy Production Dataset.csv')
SMART_METER_DIR = os.path.join(BASE_DIR, 'archive (5)')
SMART_METER_DAILY = os.path.join(SMART_METER_DIR, 'daily_dataset.csv')
HOUSEHOLD_INFO = os.path.join(SMART_METER_DIR, 'informations_households.csv')
WEATHER_DATA = os.path.join(SMART_METER_DIR, 'weather_daily_darksky.csv')

# Theft Detection Paths
THEFT_MODELS_DIR = os.path.join(MODELS_DIR, 'theft_detection')
THEFT_CLASSIFIER_PATH = os.path.join(THEFT_MODELS_DIR, 'theft_classifier.pkl')
ANOMALY_MODEL_PATH = os.path.join(THEFT_MODELS_DIR, 'anomaly_model.pkl')
```

#### [MODIFY] [config_dl.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/config_dl.py)

Add theft detection parameters:
```python
# Theft Detection Config
THEFT_EPOCHS = 30
THEFT_BATCH_SIZE = 128
THEFT_THRESHOLD = 0.5  # Probability threshold for classification
CLASS_WEIGHT = {0: 1.0, 1: 5.0}  # Balance for imbalanced data
```

#### [UPDATE] [requirements.txt](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/requirements.txt)

Add new dependencies:
```
plotly
pyarrow
joblib
imbalanced-learn
shap  # For feature importance visualization
```

---

### 7. Enhanced Demo Runner

#### [MODIFY] [run_demo.py](file:///d:/CDAC/CDAC%20PROJECT%20IDEAS/POWER%20ANALYSIS%20WITH%20REAL%20TIME%20DATA%20SETS/run_demo.py)

**New workflow:**
```python
1. Load and merge all three datasets (Spark)
2. Preprocess for DL (with theft flags)
3. Train forecasting models (LSTM, Transformer, TCN, VAE)
4. Train theft detection models (XGBoost, Random Forest, NN, Isolation Forest)
5. Generate comprehensive evaluation report
6. Launch Flask app with theft detection dashboard
```

---

## Verification Plan

### Automated Tests

#### 1. **Multi-Dataset Pipeline Test**
```bash
python pipeline/multi_dataset_loader.py
```
**Expected:** All three datasets loaded, merged DataFrame with theft flags

#### 2. **Theft Model Training Test**
```bash
python models/theft_detection/train_theft_models.py
```
**Expected:** 
- Theft classifier accuracy > 85%
- Anomaly detector trained on normal data
- Ensemble model weights saved

#### 3. **Forecasting Models Test**
```bash
python models/dl/train_all_dl_models.py
```
**Expected:** 
- Four models trained (LSTM, Transformer, TCN, VAE)
- Model files saved (.h5 format)
- Training MAE < 0.2

#### 4. **Comprehensive Evaluation**
```bash
python evaluation/compare_ml_vs_dl.py
```
**Expected:**
- HTML report with charts
- Forecasting metrics table
- Theft detection confusion matrix
- ROC curves for theft classifiers

### Integration Test

#### 5. **Full Pipeline Test**
```bash
python run_demo.py
```
**Expected:**
- All steps execute without errors
- Flask app starts successfully
- All models loaded and accessible via API

### Manual Verification

#### 6. **Web Application Test**

**Dashboard Page (`http://localhost:5000/`)**
- ✅ Modern dark theme with gradients
- ✅ Statistics cards showing total consumers, theft rate, accuracy
- ✅ Live consumption chart
- ✅ Recent theft alerts panel

**Theft Detection Page (`/theft`)**
- ✅ Consumer ID search field
- ✅ Theft probability gauge
- ✅ Anomaly score visualization
- ✅ List of top 10 suspicious consumers

**Forecasting Page (`/forecast`)**
- ✅ Model selector dropdown
- ✅ Date range picker
- ✅ Interactive forecast chart with confidence bands
- ✅ Download CSV button

**API Endpoints Test**
```bash
# Test theft detection API
curl -X POST http://localhost:5000/api/detect_theft -H "Content-Type: application/json" -d '{"consumer_id": "MAC000131"}'

# Expected: {"theft_probability": 0.23, "classification": "Normal", "anomaly_score": 0.15}
```

**Success Criteria:**
- All pages load with modern, premium design
- Charts render smoothly with real data
- APIs return correct JSON responses
- No console errors
- Mobile responsive layout works correctly

---

## Execution Order

### Phase 1: Data Preparation (Estimated: 30 min)
1. ✅ Update dependencies
2. ▶️ Create multi-dataset loader
3. ▶️ Run Spark transformation on all datasets
4. ▶️ Execute DL preprocessing with theft flags

### Phase 2: Model Training (Estimated: 2-4 hours)
5. ▶️ Train forecasting models (LSTM, Transformer, TCN, VAE)
6. ▶️ Train theft detection models (Supervised + Anomaly)
7. ▶️ Create ensemble theft model

### Phase 3: Evaluation & Reporting (Estimated: 15 min)
8. ▶️ Enhance evaluation script
9. ▶️ Generate comprehensive reports

### Phase 4: Web Application (Estimated: 1 hour)
10. ▶️ Create modern UI templates
11. ▶️ Implement theft detection dashboard
12. ▶️ Add interactive forecasting interface
13. ▶️ Build analytics page

### Phase 5: Testing & Validation (Estimated: 30 min)
14. ▶️ Run automated tests
15. ▶️ Manual UI/API verification
16. ▶️ Create project documentation

**Total Estimated Time:** 4-6 hours (mostly model training)

---

## Key Features Summary

✨ **Forecasting:**
- LSTM, Transformer, TCN models for time-series prediction
- VAE for anomaly detection in consumption patterns
- Weather-aware forecasting

🔒 **Theft Detection:**
- Supervised classification using labeled theft data
- Unsupervised anomaly detection (Isolation Forest, Autoencoder)
- Ensemble voting for robust detection
- Demographic and weather-normalized baselines

📊 **Web Dashboard:**
- Real-time consumption monitoring
- Interactive theft alerts
- Multi-model forecasting interface
- Advanced analytics with Plotly charts
- Modern glassmorphism UI design

🚀 **Performance:**
- PySpark for efficient large-scale data processing
- TensorFlow/Keras for deep learning
- RESTful API for easy integration
- Scalable architecture
