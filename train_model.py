import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

def train_hybrid_model():
    try:
        # 1. Load the dataset
        data = pd.read_csv('hybrid_asd_dataset.csv')
        
        # 2. Separate Features and Label
        # Use 'Label' as it matches the generate_data.py script
        X = data.drop('Label', axis=1) 
        y = data['Label']

        # 3. Create the Testing Data (20% split)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        print(f"Training on {len(X_train)} samples...")

        # 4. Train the Model
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)

        # 5. Evaluate
        predictions = model.predict(X_test)
        print("\nAccuracy Score:", accuracy_score(y_test, predictions))
        print("\nClassification Report:\n", classification_report(y_test, predictions))

        # 6. Save
        joblib.dump(model, 'model.pkl')
        print("\nSuccessfully saved model.pkl")
        
    except KeyError as e:
        print(f"Error: The column {e} was not found in your CSV.")
        print("Please check the column headers in hybrid_asd_dataset.csv")

if __name__ == "__main__":
    train_hybrid_model()