"""
Fraud Detection Engine
Uses a scikit-learn RandomForestClassifier trained on simulated data
to predict the probability that a call is a scam.
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler


class FraudDetector:
    """
    ML-based fraud detector.
    Trained on simulated data to classify calls as scam or legitimate.
    """

    def __init__(self):
        """Initialize the classifier and scaler."""
        # RandomForest is robust and works well with mixed features
        self.model = RandomForestClassifier(
            n_estimators=100,    # 100 decision trees
            random_state=42,     # For reproducibility
            max_depth=6          # Prevent overfitting on small data
        )
        # StandardScaler normalizes features to zero mean, unit variance
        self.scaler = StandardScaler()
        self.is_trained = False
        self.n_features = 18  # Must match voice_processor output

    def _generate_dummy_data(self, n_samples: int = 500):
        """
        Generate simulated training data since we don't have a real dataset.

        Strategy:
        - Legitimate calls: higher MFCC variation, natural pitch variance
        - Scam/deepfake calls: flatter MFCCs, unnaturally steady pitch

        Returns:
            X: feature matrix of shape (n_samples, n_features)
            y: labels (0 = legitimate, 1 = scam)
        """
        np.random.seed(42)
        half = n_samples // 2

        # --- Legitimate call features (label = 0) ---
        legit_mfcc = np.random.normal(loc=0, scale=15, size=(half, 13))       # Natural variation
        legit_pitch_mean = np.random.normal(loc=180, scale=40, size=(half, 1)) # Natural pitch
        legit_pitch_std = np.random.normal(loc=30, scale=10, size=(half, 1))   # High pitch variation
        legit_zcr = np.random.normal(loc=0.06, scale=0.02, size=(half, 1))
        legit_rms_mean = np.random.normal(loc=0.05, scale=0.02, size=(half, 1))
        legit_rms_std = np.random.normal(loc=0.02, scale=0.008, size=(half, 1))
        X_legit = np.hstack([legit_mfcc, legit_pitch_mean, legit_pitch_std,
                              legit_zcr, legit_rms_mean, legit_rms_std])

        # --- Scam/deepfake call features (label = 1) ---
        scam_mfcc = np.random.normal(loc=0, scale=5, size=(half, 13))         # Flat, synthetic
        scam_pitch_mean = np.random.normal(loc=200, scale=10, size=(half, 1)) # Unnaturally high
        scam_pitch_std = np.random.normal(loc=5, scale=2, size=(half, 1))     # Too steady = AI
        scam_zcr = np.random.normal(loc=0.09, scale=0.01, size=(half, 1))
        scam_rms_mean = np.random.normal(loc=0.08, scale=0.005, size=(half, 1))
        scam_rms_std = np.random.normal(loc=0.005, scale=0.002, size=(half, 1))
        X_scam = np.hstack([scam_mfcc, scam_pitch_mean, scam_pitch_std,
                             scam_zcr, scam_rms_mean, scam_rms_std])

        # Combine and create labels
        X = np.vstack([X_legit, X_scam])
        y = np.array([0] * half + [1] * half)

        # Shuffle the data
        idx = np.random.permutation(n_samples)
        return X[idx], y[idx]

    def train(self):
        """
        Train the model on simulated data.
        Called once at application startup.
        """
        print("[FraudDetector] Training model on simulated data...")
        X, y = self._generate_dummy_data(n_samples=500)

        # Normalize features
        X_scaled = self.scaler.fit_transform(X)

        # Train the classifier
        self.model.fit(X_scaled, y)
        self.is_trained = True
        print("[FraudDetector] Model training complete.")

    def predict_scam_probability(self, features: list) -> float:
        """
        Given a voice feature vector, return the scam probability (0.0 to 1.0).

        Args:
            features: List of floats from extract_voice_features()

        Returns:
            Probability of scam (0.0 = definitely legit, 1.0 = definitely scam)
        """
        if not self.is_trained:
            raise RuntimeError("Model must be trained before prediction. Call .train() first.")

        # Pad or truncate features to match expected size
        features = features[:self.n_features]
        while len(features) < self.n_features:
            features.append(0.0)

        # Reshape to 2D array (1 sample, n_features)
        X = np.array(features).reshape(1, -1)

        # Scale using the fitted scaler
        X_scaled = self.scaler.transform(X)

        # Get probability of class 1 (scam)
        prob = self.model.predict_proba(X_scaled)[0][1]

        return float(prob)
