import pandas as pd
import random

# definisi data dasar
jenis_kelamin = ["Laki-laki", "Perempuan"]
status_pernikahan = ["Belum Menikah", "Menikah"]
riwayat_penyakit = ["Tidak Ada", "Hipertensi", "Diabetes", "Anemia", "Lainnya"]
preferensi_kb = ["Hormonal", "Non-Hormonal", "Alami"]
rekomendasi_map = {
    ("Perempuan", "Hormonal"): ["Pil KB", "Suntik KB", "Implan"],
    ("Perempuan", "Non-Hormonal"): ["IUD", "MOW"],
    ("Laki-laki", "Non-Hormonal"): ["Kondom", "MOP"],
    ("Laki-laki", "Hormonal"): ["Kondom"],
    ("Perempuan", "Alami"): ["Pantang Berkala", "Menyusui"],
    ("Laki-laki", "Alami"): ["Pantang Berkala"]
}

# buat 600 data
data = []
for i in range(1, 601):
    nama = f"Responden_{i}"
    jk = random.choice(jenis_kelamin)
    umur = random.randint(18, 45)
    status = random.choice(status_pernikahan)
    jumlah_anak = random.randint(0, 4 if status == "Menikah" else 0)
    penyakit = random.choice(riwayat_penyakit)
    preferensi = random.choice(preferensi_kb)
    rekom = random.choice(rekomendasi_map.get((jk, preferensi), ["Konsultasi Dokter"]))
    data.append([nama, umur, jk, status, jumlah_anak, penyakit, preferensi, rekom])

# buat dataframe dan simpan ke CSV
df = pd.DataFrame(data, columns=[
    "Nama", "Umur", "Jenis_Kelamin", "Status_Pernikahan", "Jumlah_Anak",
    "Riwayat_Penyakit", "Preferensi_KB", "Rekomendasi"
])

df.to_csv("Dataset_KB_600_Final.csv", index=False, encoding="utf-8-sig")
print("✅ Dataset 600 baris berhasil dibuat: Dataset_KB_600_Final.csv")
