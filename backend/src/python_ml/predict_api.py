from flask import Flask, request, jsonify
import joblib
import pandas as pd
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

model = joblib.load('src/python_ml/model.joblib')
encoders = joblib.load('src/python_ml/label_encoder.joblib')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        df = pd.DataFrame([{
            'Umur': data.get('Umur'),
            'Jenis_Kelamin': data.get('Jenis_Kelamin'),
            'Status_Pernikahan': data.get('Status_Pernikahan'),
            'Jumlah_Anak': data.get('Jumlah_Anak'),
            'Riwayat_Penyakit': data.get('Riwayat_Penyakit'),
            'Preferensi_KB': data.get('Preferensi_KB')
        }])

        categorical_cols = ['Jenis_Kelamin', 'Status_Pernikahan', 'Riwayat_Penyakit', 'Preferensi_KB']

        for col in categorical_cols:
            val = str(df.at[0, col]).strip().lower()
            known_labels = [x.lower() for x in encoders[col].classes_]

            if val not in known_labels:
                val = known_labels[0]  # fallback jika label tidak dikenal

            df.at[0, col] = encoders[col].transform(
                [encoders[col].classes_[known_labels.index(val)]]
            )[0]

        print("=== DATA MASUK ===")
        print(df)

        prediction = model.predict(df)[0]
        return jsonify({'status': 'success', 'prediction': prediction})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(port=5000, debug=True)
