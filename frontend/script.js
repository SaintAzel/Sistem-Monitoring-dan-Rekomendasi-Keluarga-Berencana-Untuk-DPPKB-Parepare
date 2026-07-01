/* ============================================================
   SMARTKB SCRIPT.JS FINAL
   ============================================================ */

// === Tanggal dan Waktu Real-Time ===
function updateDateTime() {
  const now = new Date();
  const days = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"];
  const months = ["januari", "februari", "maret", "april", "mei", "juni", "juli", "agustus", "september", "oktober", "november", "desember"];
  const dayName = days[now.getDay()];
  const date = now.getDate();
  const month = months[now.getMonth()];
  const year = now.getFullYear();
  const hours = String(now.getHours()).padStart(2, "0");
  const minutes = String(now.getMinutes()).padStart(2, "0");
  const seconds = String(now.getSeconds()).padStart(2, "0");

  const dayDateEl = document.getElementById("day-date");
  const clockEl = document.getElementById("clock");
  if (dayDateEl) dayDateEl.textContent = `${dayName}, ${date} ${month} ${year}`;
  if (clockEl) clockEl.textContent = `${hours}:${minutes}:${seconds}`;
}
setInterval(updateDateTime, 1000);
updateDateTime();

/* ============================================================
   Animasi Scroll Fade-in
   ============================================================ */
function checkVisibility() {
  const fadeElements = document.querySelectorAll(".fade-in, .fade-in-up");
  fadeElements.forEach((el) => {
    const rect = el.getBoundingClientRect();
    const isVisible = rect.top < window.innerHeight - 100 && rect.bottom > 0;
    if (isVisible) el.classList.add("visible");
  });
}
window.addEventListener("scroll", checkVisibility);
window.addEventListener("load", checkVisibility);

/* ============================================================
   Dashboard Data (dari API backend Flask)
   ============================================================ */

document.addEventListener("DOMContentLoaded", function () {

  async function loadDashboardData() {
    try {
      // ===== AMBIL DATA RINGKASAN =====
      const resStats = await fetch("http://127.0.0.1:5000/admin/dashboard-data");
      const stats = await resStats.json();

      // ===== AMBIL DATA CHART =====
      const resCharts = await fetch("http://127.0.0.1:5000/admin/dashboard-charts");
      const charts = await resCharts.json();

      // ===== UPDATE ANGKA RINGKASAN =====
      const totalUsersEl = document.getElementById("totalUsers");
      const consultTodayEl = document.getElementById("consultToday");
      const consultTotalEl = document.getElementById("consultTotal");
      const totalConsultEl = document.getElementById("totalConsultations");

      if (totalUsersEl) totalUsersEl.textContent = stats.total_pengguna;
      if (consultTodayEl) consultTodayEl.textContent = stats.konsultasi_hari_ini + " Hari Ini";
      if (consultTotalEl) consultTotalEl.textContent = "(Total: " + stats.total_konsultasi + ")";

      // ===== CHART PENGGUNA =====
      const userCtx = document.getElementById("userChart");
      if (userCtx && charts.pengguna && charts.pengguna.length > 0) {
        new Chart(userCtx, {
          type: "line",
          data: {
            labels: charts.pengguna.map(item => item.tanggal),
            datasets: [{
              label: "Jumlah Pengguna",
              data: charts.pengguna.map(item => item.total_pengguna),
              borderColor: "#a020f0",
              backgroundColor: "rgba(160, 32, 240, 0.1)",
              tension: 0.3,
              fill: true
            }]
          },
          options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
          }
        });
      }

      // ===== CHART KONSULTASI =====
      const consultCtx = document.getElementById("consultChart");
      if (consultCtx && charts.konsultasi && charts.konsultasi.length > 0) {
        new Chart(consultCtx, {
          type: "bar",
          data: {
            labels: charts.konsultasi.map(item => item.tanggal),
            datasets: [{
              label: "Konsultasi Masuk",
              data: charts.konsultasi.map(item => item.total),
              backgroundColor: "rgba(160, 32, 240, 0.7)",
              borderRadius: 8
            }]
          },
          options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
          }
        });
      }

      // ===== TOTAL KONSULTASI =====
      if (totalConsultEl && charts.konsultasi) {
        const totalConsult = charts.konsultasi.reduce((a, b) => a + b.total, 0);
        totalConsultEl.textContent = "Total: " + totalConsult + " Konsultasi";
      }

    } catch (err) {
      console.error("Gagal memuat data dashboard:", err);
    }
  }

  loadDashboardData();
});



/* ============================================================
   Load Data Konsultasi dari Backend
   ============================================================ */
async function loadDataKonsultasi() {
  const tableBody = document.getElementById("tabel-konsultasi-body");
  if (!tableBody) {
    console.error("Elemen tbody 'tabel-konsultasi-body' tidak ditemukan!");
    return;
  }

  try {
    const res = await fetch("http://127.0.0.1:5000/admin/data-konsultasi");
    const data = await res.json();

    if (!Array.isArray(data)) {
      console.error("Data bukan array:", data);
      return;
    }

    console.log("Data Konsultasi:", data); // Debug

    tableBody.innerHTML = ""; // kosongkan tabel

    data.forEach((item, index) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${index + 1}</td>
        <td>${item.umur}</td>
        <td>${item.metode_direkomendasikan}</td>
        <td>${item.tanggal_konsultasi}</td>
      `;
      tableBody.appendChild(tr);
    });

  } catch (err) {
    console.error("Gagal memuat data konsultasi:", err);
  }
}

/* Jalankan saat halaman selesai dimuat */
document.addEventListener("DOMContentLoaded", loadDataKonsultasi);








