import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
import joblib

# === 1. Load Dataset ===
data = pd.read_csv('/Users/ahmadguffran/GenSmart PTC/backend/src/python_ml/data_kb.csv')

# === 2. Preprocessing ===
from sklearn.preprocessing import LabelEncoder
import joblib

categorical_cols = ['Jenis_Kelamin', 'Status_Pernikahan', 'Riwayat_Penyakit', 'Preferensi_KB']
encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    data[col] = le.fit_transform(data[col])
    encoders[col] = le

# Simpan semua encoder
joblib.dump(encoders, 'src/python_ml/label_encoder.joblib')


# === 3. Pisahkan fitur dan target ===
X = data[['Umur', 'Jenis_Kelamin', 'Status_Pernikahan', 'Jumlah_Anak', 'Riwayat_Penyakit', 'Preferensi_KB']]
y = data['Rekomendasi']

# === 4. Split data training dan testing ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# === 5. Latih model Decision Tree ===
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

# === 6. Evaluasi model ===
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Model training selesai ✅\nAkurasi: {accuracy:.2f}")

# === 7. Simpan model ===
joblib.dump(model, 'model.joblib')
print("Model disimpan sebagai 'model.joblib'")
