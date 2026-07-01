import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
import joblib

# === 1. Load Dataset ===
data = pd.read_csv('/Users/ahmadguffran/GenSmart PTC/backend/src/python_ml/data_kb.csv')

# === 2. Preprocessing ===
categorical_cols = ['Jenis_Kelamin', 'Status_Pernikahan', 'Riwayat_Penyakit', 'Preferensi_KB']
encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    data[col] = le.fit_transform(data[col])
    encoders[col] = le

# Simpan encoder untuk penggunaan selanjutnya (misal di prediksi web)
joblib.dump(encoders, 'src/python_ml/label_encoder.joblib')

# === 3. Pisahkan fitur dan target ===
X = data[['Umur', 'Jenis_Kelamin', 'Status_Pernikahan', 'Jumlah_Anak', 'Riwayat_Penyakit', 'Preferensi_KB']]
y = data['Rekomendasi']

# === 4. Split data training dan testing ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# === 5. Daftar model yang akan dibandingkan ===
models = {
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(random_state=42),
    "SVM": SVC(random_state=42),
    "KNN": KNeighborsClassifier()
}

# === 6. Latih dan evaluasi setiap model ===
results = {}

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    results[name] = acc
    print(f"{name} Accuracy: {acc:.4f}")

# === 7. Tampilkan hasil perbandingan ===
print("\n=== Perbandingan Akurasi Model ===")
for model_name, acc in results.items():
    print(f"{model_name}: {acc:.4f}")

# === 8. Simpan model dengan akurasi terbaik ===
best_model_name = max(results, key=results.get)
best_model = models[best_model_name]
joblib.dump(best_model, f'src/python_ml/best_model_{best_model_name.replace(" ", "_")}.joblib')
print(f"\nModel terbaik adalah: {best_model_name} ✅ (disimpan sebagai 'best_model_{best_model_name.replace(' ', '_')}.joblib')")
