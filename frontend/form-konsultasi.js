/* ============================================================
   Integrasi Backend Flask: Konsultasi KB
   ============================================================ */
document.addEventListener("DOMContentLoaded", () => {

  /* ===============================
     HALAMAN FORM KONSULTASI
     =============================== */
  const formKonsultasi = document.getElementById("kbForm");

  if (formKonsultasi) {
    formKonsultasi.addEventListener("submit", async (e) => {
      e.preventDefault();

      const data = {
        Nama: document.getElementById("nama").value,
        Umur: parseInt(document.getElementById("Umur").value),
        Jenis_Kelamin: document.querySelector('input[name="gender"]:checked').value,
        Status_Pernikahan: document.querySelector('input[name="status"]:checked').value,
        Jumlah_Anak: document.getElementById("anak").value,
        Riwayat_Penyakit: document.getElementById("penyakit").value,
        Preferensi_KB: document.getElementById("preferensi").value
      };

      try {
        const response = await fetch("http://127.0.0.1:5000/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.status === "success") {
          // Simpan data ke localStorage
          localStorage.setItem("hasilKonsultasi", result.prediction);
          localStorage.setItem("namaUser", data.Nama);

          // Pindah ke halaman hasil
          window.location.href = "result konsultasi.html";
        } else {
          alert("Terjadi kesalahan: " + result.message);
        }

      } catch (error) {
        alert("Gagal terhubung ke server. Pastikan backend Flask sedang berjalan.");
        console.error(error);
      }
    });
  }

  /* ===============================
     HALAMAN HASIL KONSULTASI
     =============================== */
  const hasilElem = document.querySelector(".highlight");
  const namaElem = document.getElementById("namaUser");

  if (hasilElem) {
    const hasil = localStorage.getItem("hasilKonsultasi");
    hasilElem.textContent = hasil ? hasil : "Belum ada hasil konsultasi.";
  }

  if (namaElem) {
    const nama = localStorage.getItem("namaUser");
    namaElem.textContent = nama ? nama : "Pengguna";
  }

});
