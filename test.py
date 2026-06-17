import joblib
import numpy as np

model = joblib.load('model.pkl')

child_1 = [33,1,0,0,3,3,1,0,1,4,4,0,0,1,4,4,3,4,4,3,3,0.08925869371187665,0.9696146918311737,0.29085612619562684,0.19005740995375175] # CV: High Eye Contact, Low Motion, High Presence, High Focus

child_2 = [21,3,4,4,1,0,4,3,4,0,1,3,3,3,0,0,0,0,0,0,0,0.6934511924447571,0.2712875698659691,0.8469787086279866,0.7702149505363718] # CV: Low Eye Contact, Max Motion, High Presence, Low Focus

test_data = [child_1, child_2]

predictions = model.predict(test_data)
probabilities = model.predict_proba(test_data)

risk_map = {0: "Low", 1: "Moderate", 2: "High"}

for i, pred in enumerate(predictions):
    print(f"--- Results for Child {i+1} ---")
    print(f"Predicted Risk: {risk_map[pred]}")
    print(f"Confidence: {np.max(probabilities[i]) * 100:.2f}%")
    print("-" * 30)