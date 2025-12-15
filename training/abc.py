import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Step 1: Load the data
df = pd.read_csv("intrusion_detection_dataset.csv")  # Replace with actual CSV path

# Step 2: Drop timestamp if not needed for prediction
df = df.drop(columns=["timestamp"])

# Step 3: Encode categorical columns
label_encoders = {}
for column in df.select_dtypes(include=['object']).columns:
    le = LabelEncoder()
    df[column] = le.fit_transform(df[column])
    label_encoders[column] = le  # Save encoders for later use

# Step 4: Split into features and target
X = df.drop("intrusion", axis=1)
y = df["intrusion"]

# Step 5: Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Step 6: Train Random Forest Classifier
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# Step 7: Evaluate
y_pred = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# Step 8: Save model and encoders
joblib.dump(model, "intrusion_detection_model.pkl")
joblib.dump(label_encoders, "label_encoders.pkl")
