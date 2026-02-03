"""
Script to get actual model accuracies from trained models
"""

import numpy as np
import joblib
import tensorflow as tf
from sklearn.metrics import accuracy_score, roc_auc_score
import config
import os
import json

def get_theft_model_accuracies():
    """Get accuracies for all theft detection models"""
    
    print("Loading test data...")
    try:
        X_test = np.load(config.THEFT_TEST_X)
        y_test = np.load(config.THEFT_TEST_Y)
        print(f"Test data loaded: {X_test.shape[0]} samples")
    except:
        print("Error: Test data not found. Please train models first.")
        return None
    
    accuracies = {}
    
    # 1. XGBoost
    try:
        print("\nEvaluating XGBoost...")
        xgb_model = joblib.load(config.THEFT_CLASSIFIER_PATH)
        y_pred_xgb = xgb_model.predict(X_test)
        y_proba_xgb = xgb_model.predict_proba(X_test)[:, 1]
        accuracies['xgboost'] = {
            'accuracy': accuracy_score(y_test, y_pred_xgb),
            'auc': roc_auc_score(y_test, y_proba_xgb)
        }
        print(f"  Accuracy: {accuracies['xgboost']['accuracy']:.4f}")
        print(f"  AUC: {accuracies['xgboost']['auc']:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 2. Random Forest
    try:
        print("\nEvaluating Random Forest...")
        rf_model = joblib.load(config.THEFT_RF_PATH)
        y_pred_rf = rf_model.predict(X_test)
        y_proba_rf = rf_model.predict_proba(X_test)[:, 1]
        accuracies['random_forest'] = {
            'accuracy': accuracy_score(y_test, y_pred_rf),
            'auc': roc_auc_score(y_test, y_proba_rf)
        }
        print(f"  Accuracy: {accuracies['random_forest']['accuracy']:.4f}")
        print(f"  AUC: {accuracies['random_forest']['auc']:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 3. Neural Network
    try:
        print("\nEvaluating Neural Network...")
        nn_model = tf.keras.models.load_model(config.THEFT_NN_PATH, compile=False)
        nn_scaler = joblib.load(config.THEFT_NN_PATH.replace('.h5', '_scaler.pkl'))
        X_test_scaled = nn_scaler.transform(X_test)
        y_proba_nn = nn_model.predict(X_test_scaled).flatten()
        y_pred_nn = (y_proba_nn > 0.5).astype(int)
        accuracies['neural_network'] = {
            'accuracy': accuracy_score(y_test, y_pred_nn),
            'auc': roc_auc_score(y_test, y_proba_nn)
        }
        print(f"  Accuracy: {accuracies['neural_network']['accuracy']:.4f}")
        print(f"  AUC: {accuracies['neural_network']['auc']:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 4. Isolation Forest
    try:
        print("\nEvaluating Isolation Forest...")
        if_model = joblib.load(config.ANOMALY_MODEL_PATH)
        y_pred_if = if_model.predict(X_test)
        # Convert to binary (1 = anomaly/theft, -1 = normal)
        y_pred_if = (y_pred_if == -1).astype(int)
        if_scores = -if_model.score_samples(X_test)
        # Normalize scores
        if_scores_norm = (if_scores - if_scores.min()) / (if_scores.max() - if_scores.min() + 1e-6)
        accuracies['isolation_forest'] = {
            'accuracy': accuracy_score(y_test, y_pred_if),
            'auc': roc_auc_score(y_test, if_scores_norm)
        }
        print(f"  Accuracy: {accuracies['isolation_forest']['accuracy']:.4f}")
        print(f"  AUC: {accuracies['isolation_forest']['auc']:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 5. Autoencoder
    try:
        print("\nEvaluating Autoencoder...")
        ae_path = config.ANOMALY_MODEL_PATH.replace('anomaly_model.pkl', 'autoencoder_anomaly.h5')
        ae_scaler_path = config.ANOMALY_MODEL_PATH.replace('anomaly_model.pkl', 'autoencoder_anomaly_scaler.pkl')
        ae_threshold_path = config.ANOMALY_MODEL_PATH.replace('anomaly_model.pkl', 'autoencoder_anomaly_threshold.pkl')
        
        ae_model = tf.keras.models.load_model(ae_path, compile=False)
        ae_scaler = joblib.load(ae_scaler_path)
        ae_threshold = joblib.load(ae_threshold_path)
        
        X_test_ae_scaled = ae_scaler.transform(X_test)
        X_test_ae_reconstructed = ae_model.predict(X_test_ae_scaled)
        ae_errors = np.mean(np.square(X_test_ae_scaled - X_test_ae_reconstructed), axis=1)
        y_pred_ae = (ae_errors > ae_threshold).astype(int)
        
        # Normalize errors for AUC
        ae_errors_norm = (ae_errors - ae_errors.min()) / (ae_errors.max() - ae_errors.min() + 1e-6)
        
        accuracies['autoencoder'] = {
            'accuracy': accuracy_score(y_test, y_pred_ae),
            'auc': roc_auc_score(y_test, ae_errors_norm)
        }
        print(f"  Accuracy: {accuracies['autoencoder']['accuracy']:.4f}")
        print(f"  AUC: {accuracies['autoencoder']['auc']:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 6. Ensemble
    try:
        print("\nEvaluating Ensemble...")
        from models.theft_detection.ensemble_theft_model import EnsembleTheftDetector
        
        # Create ensemble with suppressed output to avoid encoding issues
        import sys
        from io import StringIO
        
        # Redirect stdout to avoid encoding issues
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        ensemble = EnsembleTheftDetector()
        models_loaded = ensemble.load_models()
        
        # Restore stdout
        sys.stdout = old_stdout
        
        if models_loaded:
            y_proba_ensemble, _ = ensemble.predict_proba(X_test)
            y_pred_ensemble = (y_proba_ensemble > 0.5).astype(int)
            accuracies['ensemble'] = {
                'accuracy': accuracy_score(y_test, y_pred_ensemble),
                'auc': roc_auc_score(y_test, y_proba_ensemble)
            }
            print(f"  Accuracy: {accuracies['ensemble']['accuracy']:.4f}")
            print(f"  AUC: {accuracies['ensemble']['auc']:.4f}")
        else:
            print("  Could not load ensemble models")
    except Exception as e:
        print(f"  Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Save to JSON file
    output_file = os.path.join(config.MODELS_DIR, 'theft_detection', 'model_accuracies.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(accuracies, f, indent=2)
    print(f"\nAccuracies saved to: {output_file}")
    
    return accuracies

def get_forecasting_model_metrics():
    """Get metrics for forecasting models"""
    
    print("\n\nLoading forecasting test data...")
    try:
        # Check if DL test data exists
        if os.path.exists(config.DL_TEST_X):
            X_test = np.load(config.DL_TEST_X)
            y_test = np.load(config.DL_TEST_Y)
            print(f"Test data loaded: {X_test.shape[0]} samples")
        else:
            print("No forecasting test data found")
            return None
    except Exception as e:
        print(f"Error loading test data: {e}")
        return None
    
    metrics = {}
    
    # 1. LSTM
    try:
        print("\nEvaluating LSTM...")
        lstm_path = os.path.join(config.MODELS_DIR, 'dl', 'lstm_model.h5')
        if os.path.exists(lstm_path):
            lstm_model = tf.keras.models.load_model(lstm_path, compile=False)
            y_pred_lstm = lstm_model.predict(X_test)
            mae = np.mean(np.abs(y_test - y_pred_lstm))
            rmse = np.sqrt(np.mean((y_test - y_pred_lstm)**2))
            metrics['lstm'] = {'mae': mae, 'rmse': rmse}
            print(f"  MAE: {mae:.4f}")
            print(f"  RMSE: {rmse:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 2. Transformer
    try:
        print("\nEvaluating Transformer...")
        transformer_path = os.path.join(config.MODELS_DIR, 'dl', 'transformer_model.h5')
        if os.path.exists(transformer_path):
            transformer_model = tf.keras.models.load_model(transformer_path, compile=False)
            y_pred_transformer = transformer_model.predict(X_test)
            mae = np.mean(np.abs(y_test - y_pred_transformer))
            rmse = np.sqrt(np.mean((y_test - y_pred_transformer)**2))
            metrics['transformer'] = {'mae': mae, 'rmse': rmse}
            print(f"  MAE: {mae:.4f}")
            print(f"  RMSE: {rmse:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # 3. TCN
    try:
        print("\nEvaluating TCN...")
        tcn_path = os.path.join(config.MODELS_DIR, 'dl', 'tcn_model.h5')
        if os.path.exists(tcn_path):
            # TCN might need special loading
            from tcn import TCN
            tcn_model = tf.keras.models.load_model(tcn_path, custom_objects={'TCN': TCN}, compile=False)
            y_pred_tcn = tcn_model.predict(X_test)
            mae = np.mean(np.abs(y_test - y_pred_tcn))
            rmse = np.sqrt(np.mean((y_test - y_pred_tcn)**2))
            metrics['tcn'] = {'mae': mae, 'rmse': rmse}
            print(f"  MAE: {mae:.4f}")
            print(f"  RMSE: {rmse:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
    
    if metrics:
        output_file = os.path.join(config.MODELS_DIR, 'dl', 'forecasting_metrics.json')
        with open(output_file, 'w') as f:
            json.dump(metrics, f, indent=2)
        print(f"\nMetrics saved to: {output_file}")
    
    return metrics

if __name__ == "__main__":
    print("="*80)
    print(" "*25 + "MODEL ACCURACY EXTRACTION")
    print("="*80)
    
    # Get theft detection accuracies
    theft_accuracies = get_theft_model_accuracies()
    
    # Get forecasting metrics
    forecasting_metrics = get_forecasting_model_metrics()
    
    print("\n" + "="*80)
    print("COMPLETE!")
    print("="*80)
