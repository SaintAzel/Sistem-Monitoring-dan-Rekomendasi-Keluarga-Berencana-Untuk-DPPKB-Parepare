from flask import Flask, request, jsonify
import joblib
import numpy as np
import pandas as pd
from src.config.db_config import get_db_connection
import mysql.connector
import json
from datetime import datetime
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import bcrypt
from flask import send_from_directory
import uuid


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
print("FLASK API READY - CORS ENABLED")


# === Load model dan encoder ===
model = joblib.load('src/python_ml/model.joblib')
encoders = joblib.load('src/python_ml/label_encoder.joblib')  # pastikan nama file sesuai

# === Koneksi ke database utama ===
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Bebymaya25",
    database="smartkb_db"
)
cursor = conn.cursor()

@app.route('/api/admin/login', methods=['POST', 'OPTIONS'])
def login_admin():

    # === Tangani Preflight Request CORS ===
    if request.method == "OPTIONS":
        response = jsonify({"status": "ok"})
        response.headers["Access-Control-Allow-Origin"] = "http://127.0.0.1:5500"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response, 200

    print("🔥 POST LOGIN RECEIVED")

    data = request.get_json()
    username = data.get("username")
    password = data.get("password")  # plaintext dari input user

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Ambil user berdasarkan username saja
        cursor.execute("SELECT * FROM admin_user WHERE username=%s", (username,))
        admin = cursor.fetchone()

        cursor.close()
        conn.close()

        # Jika user ditemukan dan password cocok
        if admin and bcrypt.checkpw(password.encode('utf-8'), admin["password_hash"].encode('utf-8')):
            return jsonify({
                "status": "success",
                "message": "Login berhasil",
                "admin": {"id": admin["id"], "username": admin["username"]}
            }), 200

        # Jika tidak cocok
        return jsonify({"status": "error", "message": "Username atau password salah"}), 401

    except Exception as e:
        print("❌ ERROR:", str(e))
        return jsonify({"status": "error", "message": str(e)}), 500

@app.after_request
def apply_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "http://127.0.0.1:5500"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    return response



# === ROUTE UNTUK PREDIKSI ===
@app.route('/predict', methods=['POST'])
def predict():
    try:
        user_data = request.get_json()

        # Pastikan kolom input sesuai urutan model
        expected_cols = ['Umur', 'Jenis_Kelamin', 'Status_Pernikahan',
                         'Jumlah_Anak', 'Riwayat_Penyakit', 'Preferensi_KB']

        for col in expected_cols:
            if col not in user_data:
                return jsonify({
                    "status": "error",
                    "message": f"Kolom '{col}' tidak ditemukan dalam input."
                }), 400

        # === 🟢 Encoding data kategorikal ===
        for col in ['Jenis_Kelamin', 'Status_Pernikahan', 'Riwayat_Penyakit', 'Preferensi_KB']:
            if user_data[col] not in encoders[col].classes_:
                return jsonify({
                    "status": "error",
                    "message": f"Nilai '{user_data[col]}' tidak dikenal untuk kolom {col}"
                }), 400
            user_data[col] = int(encoders[col].transform([user_data[col]])[0])

        # Buat dataframe sesuai urutan fitur model
        input_df = pd.DataFrame([[
            user_data['Umur'],
            user_data['Jenis_Kelamin'],
            user_data['Status_Pernikahan'],
            user_data['Jumlah_Anak'],
            user_data['Riwayat_Penyakit'],
            user_data['Preferensi_KB']
        ]], columns=expected_cols)

        # === 🔮 Prediksi ===
        prediction = model.predict(input_df)[0]

        # === 🔢 Confidence Score (jika model mendukung) ===
        confidence = None
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(input_df)
            confidence = float(np.max(proba))

        # === 💾 Simpan hasil prediksi ke tabel 'konsultasi' ===
        query = """
        INSERT INTO konsultasi (
            nama, umur, jenis_kelamin, status_pernikahan,
            jumlah_anak, riwayat_penyakit, preferensi_kb,
            hasil_prediksi, tingkat_kepercayaan, tanggal_konsultasi
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """
        cursor.execute(query, (
            user_data.get('Nama', 'Anonim'),
            int(user_data['Umur']),
            user_data['Jenis_Kelamin'],
            user_data['Status_Pernikahan'],
            int(user_data['Jumlah_Anak']),
            user_data['Riwayat_Penyakit'],
            user_data['Preferensi_KB'],
            str(prediction),
            confidence
        ))
        conn.commit()

        # === ✅ Response ke client ===
        return jsonify({
            "status": "success",
            "prediction": str(prediction),
            "confidence": confidence
        })

    except Exception as e:
        conn.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# === ROUTE UNTUK DASHBOARD ADMIN ===
@app.route('/admin/dashboard-data', methods=['GET'])
def get_dashboard_data():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Karena tidak ada login user, total pengguna = total konsultasi
        cursor.execute("SELECT COUNT(*) AS total_pengguna FROM konsultasi")
        total_pengguna = cursor.fetchone()['total_pengguna']

        # Jumlah konsultasi
        cursor.execute("SELECT COUNT(*) AS total_konsultasi FROM konsultasi")
        total_konsultasi = cursor.fetchone()['total_konsultasi']

        # Konsultasi hari ini
        cursor.execute("""
            SELECT COUNT(*) AS konsultasi_hari_ini 
            FROM konsultasi 
            WHERE DATE(tanggal_konsultasi) = CURDATE()
        """)
        konsultasi_hari_ini = cursor.fetchone()['konsultasi_hari_ini']

        # Total stok alat KB
        cursor.execute("SELECT SUM(stok) AS total_stok FROM alat_kb")
        total_stok = cursor.fetchone()['total_stok']

        cursor.close()
        conn.close()

        return jsonify({
            "total_pengguna": total_pengguna,
            "total_konsultasi": total_konsultasi,
            "konsultasi_hari_ini": konsultasi_hari_ini,
            "total_stok": total_stok
        })

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": str(e)}), 500
    
@app.route('/admin/dashboard-charts', methods=['GET'])
def get_dashboard_charts():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Ambil jumlah konsultasi per hari (7 hari terakhir)
        cursor.execute("""
            SELECT DATE(tanggal_konsultasi) AS tanggal, COUNT(*) AS total
            FROM konsultasi
            WHERE tanggal_konsultasi >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
            GROUP BY DATE(tanggal_konsultasi)
            ORDER BY tanggal ASC
        """)
        konsultasi_data = cursor.fetchall()

        # Ambil total kumulatif pengguna (anggap pengguna = semua entri konsultasi)
        cursor.execute("""
            SELECT DATE(tanggal_konsultasi) AS tanggal, COUNT(*) AS total_pengguna
            FROM konsultasi
            GROUP BY DATE(tanggal_konsultasi)
            ORDER BY tanggal ASC
        """)
        pengguna_data = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({
            "konsultasi": konsultasi_data,
            "pengguna": pengguna_data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

#Data Konsultasi 
@app.route('/admin/data-konsultasi', methods=['GET'])
def get_data_konsultasi():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        keyword = request.args.get('keyword', '')
        if keyword:
            cursor.execute("""
                SELECT id, nama, umur, hasil_prediksi AS metode_direkomendasikan, tanggal_konsultasi
                FROM konsultasi
                WHERE nama LIKE %s
                ORDER BY tanggal_konsultasi DESC
            """, (f"%{keyword}%",))
        else:
            cursor.execute("""
                SELECT id, nama, umur, hasil_prediksi AS metode_direkomendasikan, tanggal_konsultasi
                FROM konsultasi
                ORDER BY tanggal_konsultasi DESC
            """)

        data = cursor.fetchall()

        # 🧩 Tambahan debug di bawah ini
        print("\n=== DEBUG DATA KONSULTASI ===")
        print(data)
        print("=============================\n")

        cursor.close()
        conn.close()

        return jsonify(data)

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": str(e)}), 500

# ==== KELOLA KONTEN ====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # kembali 1 folder dari python_ml
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

# Pastikan folder uploads ada
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# === 🔹 GET: Ambil semua konten ===
@app.route("/admin/konten", methods=["GET"])
def get_all_konten():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, judul, deskripsi, kategori, gambar, tanggal_update
            FROM konten
            ORDER BY tanggal_update DESC
        """)
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500



# === 🔹 POST: Tambah konten baru ===
@app.route("/admin/upload-konten", methods=["POST"])
def upload_konten():
    try:
        judul = request.form.get("judul", "")
        deskripsi = request.form.get("deskripsi", "")
        edukasi = request.form.get("edukasi", "0")
        informasi = request.form.get("informasi", "0")
        file = request.files.get("file")

        if not file or not allowed_file(file.filename):
            return jsonify({"error": "Format file tidak diizinkan"}), 400

        # ---- Tentukan kategori sesuai DB ----
        if edukasi == "1":
            kategori = "edukasi"
        elif informasi == "1":
            kategori = "informasi"
        else:
            kategori = None  # atau default lain

        # ---- Generate nama file unik ----
        import uuid
        ext = file.filename.rsplit(".", 1)[1].lower()
        filename = f"konten_{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(file_path)

        # ---- Simpan ke database ----
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO konten (judul, deskripsi, kategori, gambar, tanggal_update)
            VALUES (%s, %s, %s, %s, NOW())
            """,
            (judul, deskripsi, kategori, filename),
        )

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Konten berhasil diupload!", "gambar": filename}), 201

    except Exception as e:
        import traceback
        print("\n🔥🔥🔥 TERJADI ERROR DI /admin/upload-konten 🔥🔥🔥")
        traceback.print_exc()
        print("DETAIL ERROR:", e, "\n")
        return jsonify({"error": str(e)}), 500


# === 🔹 PUT: Edit konten ===
@app.route("/admin/konten/<int:id>", methods=["PUT"])
def update_konten(id):
    try:
        judul = request.form.get("judul")
        deskripsi = request.form.get("deskripsi")
        kategori = request.form.get("kategori")  # FIX
        file = request.files.get("file")

        conn = get_db_connection()
        cursor = conn.cursor()

        if file and allowed_file(file.filename):
            ext = file.filename.rsplit(".", 1)[1].lower()
            filename = f"konten_{uuid.uuid4().hex}.{ext}"
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(file_path)

            cursor.execute(
                """
                UPDATE konten
                SET judul = %s, deskripsi = %s, kategori = %s, gambar = %s, tanggal_update = NOW()
                WHERE id = %s
                """,
                (judul, deskripsi, kategori, filename, id),
            )
        else:
            cursor.execute(
                """
                UPDATE konten
                SET judul = %s, deskripsi = %s, kategori = %s, tanggal_update = NOW()
                WHERE id = %s
                """,
                (judul, deskripsi, kategori, id),
            )

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Konten berhasil diperbarui!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# === 🔹 DELETE: Hapus konten ===
@app.route("/admin/konten/<int:id>", methods=["DELETE"])
def delete_konten(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # ambil nama gambar
        cursor.execute("SELECT gambar FROM konten WHERE id = %s", (id,))
        row = cursor.fetchone()

        if row and row["gambar"]:
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], row["gambar"])
            if os.path.exists(file_path):
                os.remove(file_path)

        # hapus data dari DB
        cursor.execute("DELETE FROM konten WHERE id = %s", (id,))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Konten berhasil dihapus!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ==== Chart Laporan Statistik ====
@app.route('/admin/chart-jumlah-konsultasi', methods=['GET'])
def chart_jumlah_konsultasi():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                MONTH(tanggal_konsultasi) AS bulan_angka,
                DATE_FORMAT(tanggal_konsultasi, '%M') AS bulan_nama,
                COUNT(*) AS total
            FROM konsultasi
            GROUP BY bulan_angka, bulan_nama
            ORDER BY bulan_angka
        """)
        data = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/admin/chart-metode-kb', methods=['GET'])
def chart_metode_kb():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT hasil_prediksi AS metode, COUNT(*) AS total
            FROM konsultasi
            GROUP BY hasil_prediksi
        """)
        data = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/admin/chart-umur-anak', methods=['GET'])
def chart_umur_anak():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT umur, jumlah_anak, COUNT(*) AS total
            FROM konsultasi
            GROUP BY umur, jumlah_anak
            ORDER BY umur ASC
        """)
        data = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# === MAIN ===
if __name__ == '__main__':
    app.run(host="127.0.0.1", port=5000, debug=True)




