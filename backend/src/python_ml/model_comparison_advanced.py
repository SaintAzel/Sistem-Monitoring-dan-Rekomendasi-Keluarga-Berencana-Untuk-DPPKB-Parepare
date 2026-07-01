import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
import joblib

# === 1. Load Dataset ===
data = pd.read_csv('/Users/ahmadguffran/GenSmart PTC/backend/src/python_ml/data_kb.csv')
print(f"✅ Dataset berhasil dimuat: {data.shape[0]} baris, {data.shape[1]} kolom")

# === 2. Preprocessing ===
categorical_cols = ['Jenis_Kelamin', 'Status_Pernikahan', 'Riwayat_Penyakit', 'Preferensi_KB']
encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    data[col] = le.fit_transform(data[col])
    encoders[col] = le

# === Encode kolom target (Rekomendasi) ===
label_y = LabelEncoder()
data['Rekomendasi'] = label_y.fit_transform(data['Rekomendasi'])
encoders['Rekomendasi'] = label_y

# Simpan semua encoder
joblib.dump(encoders, 'src/python_ml/label_encoder.joblib')

# === 3. Pisahkan fitur dan target ===
X = data[['Umur', 'Jenis_Kelamin', 'Status_Pernikahan', 'Jumlah_Anak', 'Riwayat_Penyakit', 'Preferensi_KB']]
y = data['Rekomendasi']

# === 4. Split data training dan testing ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)


# === 5. Daftar model ===
models = {
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(random_state=42),
    "SVM": SVC(random_state=42),
    "KNN": KNeighborsClassifier(),
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
    "Gradient Boosting": GradientBoostingClassifier(random_state=42),
    "XGBoost": XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42)
}

# === 6. Latih dan evaluasi model ===
results = []

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    rec = recall_score(y_test, y_pred, average='weighted')
    f1 = f1_score(y_test, y_pred, average='weighted')

    results.append({
        "Model": name,
        "Accuracy": acc,
        "Precision": prec,
        "Recall": rec,
        "F1 Score": f1
    })

    print(f"{name} → Acc: {acc:.4f}, Prec: {prec:.4f}, Rec: {rec:.4f}, F1: {f1:.4f}")

# === 7. Hasil ke DataFrame ===
results_df = pd.DataFrame(results)
results_df = results_df.sort_values(by="Accuracy", ascending=False)
print("\n=== Perbandingan Model ===")
print(results_df)

# === 8. Simpan hasil dan model terbaik ===
results_df.to_csv('src/python_ml/model_results.csv', index=False)
best_model_name = results_df.iloc[0]['Model']
best_model = models[best_model_name]
joblib.dump(best_model, f'src/python_ml/best_model_{best_model_name.replace(" ", "_")}.joblib')

print(f"\n🏆 Model terbaik: {best_model_name} (Akurasi: {results_df.iloc[0]['Accuracy']:.4f})")
print("📄 Hasil lengkap disimpan ke 'model_results.csv'")

# === 9. Visualisasi perbandingan akurasi ===
plt.figure(figsize=(10,6))
sns.barplot(x="Accuracy", y="Model", data=results_df, palette="viridis")
plt.title("Perbandingan Akurasi Model")
plt.xlabel("Akurasi")
plt.ylabel("Model")
plt.tight_layout()
plt.savefig("src/python_ml/model_comparison_chart.png")
plt.show()
