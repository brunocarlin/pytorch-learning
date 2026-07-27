import time

import kagglehub
import numpy as np
import pandas as pd
import torch

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split

from tabfm import TabFMRegressor
from tabfm import tabfm_v1_0_0_pytorch as tabfm_v1_0_0


# =====================================================
# GPU
# =====================================================

print("=" * 70)
print("PyTorch:", torch.__version__)
print("CUDA:", torch.version.cuda)
print("CUDA Available:", torch.cuda.is_available())

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
print("=" * 70)


# =====================================================
# Load data
# =====================================================

path = kagglehub.competition_download("playground-series-s5e5")
print("Dataset:", path)

train = pd.read_csv(f"{path}/train.csv")
test = pd.read_csv(f"{path}/test.csv")
sample_submission = pd.read_csv(f"{path}/sample_submission.csv")


TARGET = "Calories"

X = train.drop(columns=TARGET)
y = train[TARGET]

X_test = test


# =====================================================
# Validation split
# =====================================================

X_train, X_valid, y_train, y_valid = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
)


# =====================================================
# Load pretrained model
# =====================================================

model = tabfm_v1_0_0.load().to(device)

print("Model device:", next(model.parameters()).device)


# =====================================================
# TabFM
# =====================================================

clf = TabFMRegressor(
    model=model,
    batch_size=512,          # Excellent starting point for a 4090
    use_amp=True,
    n_estimators=32,
    verbose=True,
)


# =====================================================
# Fit
# =====================================================

print("\nFitting...")
t0 = time.time()

clf.fit(X_train, y_train)

print(f"Fit finished in {time.time()-t0:.2f}s")


# =====================================================
# Validation
# =====================================================

print("\nPredicting validation...")

t0 = time.time()

pred = clf.predict(X_valid)

print(f"Prediction time: {time.time()-t0:.2f}s")


rmse = np.sqrt(mean_squared_error(y_valid, pred))
mae = mean_absolute_error(y_valid, pred)
r2 = r2_score(y_valid, pred)

print("\nValidation")
print("-" * 40)
print(f"RMSE : {rmse:.5f}")
print(f"MAE  : {mae:.5f}")
print(f"R²   : {r2:.5f}")


# =====================================================
# Retrain
# =====================================================

print("\nRetraining on full dataset...")

clf.fit(X, y)


# =====================================================
# Predict Kaggle test
# =====================================================

print("\nPredicting competition test set...")

test_pred = clf.predict(X_test)


# =====================================================
# Submission
# =====================================================

submission = sample_submission.copy()
submission[TARGET] = test_pred

submission.to_csv("submission.csv", index=False)

print("\nSaved submission.csv")


# =====================================================
# GPU statistics
# =====================================================

if torch.cuda.is_available():
    print("\nGPU Memory")
    print("------------------------------")
    print(
        f"Allocated : {torch.cuda.memory_allocated()/1024**3:.2f} GB"
    )
    print(
        f"Reserved  : {torch.cuda.memory_reserved()/1024**3:.2f} GB"
    )