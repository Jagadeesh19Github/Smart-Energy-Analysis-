# Project Pipeline Flow

This document outlines the end-to-end workflow of the **Smart Energy Analysis & Theft Detection System**.

## 🔄 Visual Pipeline Flowchart

```mermaid
graph TD
    %% Nodes
    RAW[("Raw Data (CSV)")]
    
    subgraph "1. Spark Data Processing (run_spark_pipeline.py)"
        SPARK_INIT[Initialize Spark Session]
        TRANSFORM[Transformation<br/>(Wide to Long)]
        CLEAN[Datatype Casting & Cleaning]
        SAVE_PROC[Save Processed Data<br/>(Parquet/CSV)]
    end
    
    subgraph "2. Deep Learning Pipeline (run_dl_pipeline.py)"
        subgraph "Preprocessing"
            LOAD_PROC[Load Processed Data]
            SCALE[MinMax Scaling]
            WINDOWS[Create Sliding Windows<br/>(Sequencing)]
            SAVE_NPY[Save X.npy, y.npy]
        end
        
        subgraph "Model Training"
            TRAIN_DL[<b>Train Forecasting Models</b><br/>LSTM, Transformer, TCN, VAE]
            TRAIN_THEFT[<b>Train Theft Models</b><br/>XGBoost, RF, NN, IsoForest, Autoenc]
        end
        
        EVAL[<b>Evaluation</b><br/>compare_ml_vs_dl.py]
    end
    
    subgraph "3. Application (app.py)"
        FLASK[Flask Web Server]
        API_THEFT[API: /detect_theft]
        API_FORECAST[API: /predict]
        DASH[Web Dashboard]
    end

    %% Edge Connections
    RAW --> SPARK_INIT
    SPARK_INIT --> TRANSFORM
    TRANSFORM --> CLEAN
    CLEAN --> SAVE_PROC
    
    SAVE_PROC --> LOAD_PROC
    LOAD_PROC --> SCALE
    SCALE --> WINDOWS
    WINDOWS --> SAVE_NPY
    
    SAVE_NPY --> TRAIN_DL
    SAVE_PROC --> TRAIN_THEFT
    
    TRAIN_DL --> EVAL
    TRAIN_THEFT --> EVAL
    
    TRAIN_DL -.-> FLASK
    TRAIN_THEFT -.-> FLASK
    EVAL -.-> FLASK
    
    FLASK --> API_THEFT
    FLASK --> API_FORECAST
    FLASK --> DASH
    
    %% Styles
    style RAW fill:#f9f,stroke:#333,stroke-width:2px
    style SPARK_INIT fill:#e1f5fe,stroke:#01579b
    style TRANSFORM fill:#e1f5fe,stroke:#01579b
    style CLEAN fill:#e1f5fe,stroke:#01579b
    style SAVE_PROC fill:#b3e5fc,stroke:#01579b,stroke-width:2px
    
    style LOAD_PROC fill:#fff3e0,stroke:#e65100
    style SCALE fill:#fff3e0,stroke:#e65100
    style WINDOWS fill:#fff3e0,stroke:#e65100
    style SAVE_NPY fill:#ffe0b2,stroke:#e65100,stroke-width:2px
    
    style TRAIN_DL fill:#e8f5e9,stroke:#1b5e20
    style TRAIN_THEFT fill:#e8f5e9,stroke:#1b5e20
    style EVAL fill:#c8e6c9,stroke:#1b5e20
    
    style FLASK fill:#f3e5f5,stroke:#4a148c
    style API_THEFT fill:#e1bee7,stroke:#4a148c
    style API_FORECAST fill:#e1bee7,stroke:#4a148c
    style DASH fill:#e1bee7,stroke:#4a148c
```

---

## 📝 Detailed Step-by-Step Explanation

### 1. Data Processing Phase
**Goal:** Convert raw, messy CSV files into clean, structured data for AI.

1.  **Ingestion:** The system reads raw energy consumption logs. These files are often in a "wide" format (dates as columns, one row per consumer).
2.  **Transformation (Spark):** Python's `stack` function pivots the data. instead of 1000 columns for 1000 days, we get 1000 rows for 1 consumer. This "Long Format" (`ConsumerID`, `Date`, `Value`) is required for time-series analysis.
3.  **Cleaning:** Missing values are handled (usually filled with 0.0), and data types are enforced (e.g., ensuring consumption is a `Float`).
4.  **Verification:** The intermediate result is saved to `processed_data/` effectively checkpointing the work.

### 2. Training Preparation Phase
**Goal:** Format the clean data specifically for Neural Networks.

1.  **Scaling:** Neural Networks fail if numbers are too big (like 2500 kWh). We use **MinMax Scaling** to squash all values between **0.0 and 1.0**.
2.  **Sequencing (Sliding Windows):**
    *   To predict Day 31, the model needs to see Days 1-30.
    *   **X (Input):** Past 30 days of consumption.
    *   **y (Target):** Next 1 day (or more) of consumption.
    *   **Result:** Thousands of `(30, 1)` matrices saved as `.npy` files.

### 3. Model Training Phase
The "brain" of the project is built here in two parallel tracks.

*   **Track A: Forecasting (Deep Learning)**
    *   Models learn the *sequence* of consumption.
    *   **LSTM:** Remembers long-term patterns (seasonal usage).
    *   **Transformer:** Uses "Attention" to focus on critical past events (like specific holidays).
*   **Track B: Theft Detection (Classification)**
    *   Models learn to look at a consumer's profile and say "Thief" or "Honest".
    *   **Features Used:** Average consumption, variance, peak usage, and the "flag" provided in training data.
    *   **Ensemble:** Several models vote. If XGBoost says "Thief" but Random Forest says "Honest", the Ensemble acts as the tie-breaker.

### 4. Application Phase
**Goal:** Delivery of intelligence to the end-user.

1.  **Model Loading:** When `app.py` starts, it checks for the `.h5` (Deep Learning) or `.pkl` (Scikit-Learn) files created in Phase 3.
2.  **API Serving:**
    *   **Real-time Request:** A user clicks "Check for Theft" on the dashboard.
    *   **Processing:** The app grabs the consumer's ID, fetches their latest data, scales it (just like in Phase 2), and feeds it to the loaded models.
    *   **Response:** The app returns a JSON object with the probability (e.g., `"theft_prob": 0.85`).
3.  **Visualization:** The logic from the API is presented as beautiful charts on the dashboard.
