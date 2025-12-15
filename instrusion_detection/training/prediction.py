import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Load model and encoders
model = joblib.load("intrusion_detection_model.pkl")
label_encoders = joblib.load("label_encoders.pkl")

# Example input (in the same order as training features)
input_data = {
    'duration': 363,
    'protocol': 'UDP',
    'source_ip': '192.168.1.106',
    'destination_ip': '192.168.2.199',
    'source_port': 9668,
    'destination_port': 28969,
    'bytes_sent': 845,
    'bytes_received': 2187,
    'packet_count': 80,
    'flags': 'SYN',
    'attempted_logins': 1,
    'failed_logins': 0,
    'malicious_activity_score': 0.75177
}

# Encode categorical values
for col in input_data:
    if col in label_encoders:
        input_data[col] = label_encoders[col].transform([input_data[col]])[0]

# Create DataFrame and predict
input_df = pd.DataFrame([input_data])
prediction = model.predict(input_df)
print("Prediction (0 = Normal, 1 = Intrusion):", prediction[0])
