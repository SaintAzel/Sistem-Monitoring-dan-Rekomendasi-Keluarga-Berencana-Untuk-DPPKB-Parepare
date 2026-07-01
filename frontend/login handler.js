// === LOGIN ADMIN HANDLER ===
document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("loginForm");
  const message = document.getElementById("loginMessage");

  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const username = document.getElementById("username").value.trim();
      const password = document.getElementById("password").value.trim();

      if (!username || !password) {
        message.textContent = "Harap isi semua kolom!";
        message.style.color = "red";
        return;
      }

      try {
        const res = await fetch("http://127.0.0.1:5000/api/admin/login", {
          method: "POST",
          mode: "cors",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
        });

        const data = await res.json();

        if (res.ok) {
          message.textContent = "Login berhasil! Mengarahkan ke dashboard...";
          message.style.color = "green";

          // simpan data admin di localStorage (supaya bisa dicek di dashboard)
          localStorage.setItem("adminData", JSON.stringify(data.admin));

          setTimeout(() => {
            window.location.href = "dashboard admin.html";
          }, 1500);
        } else {
          message.textContent = data.message || "Login gagal!";
          message.style.color = "red";
        }
      } catch (err) {
        console.error("❌ Error:", err);
        message.textContent = "Terjadi kesalahan server!";
        message.style.color = "red";
      }
    });
  }
});

// === LOGOUT ADMIN ===
document.addEventListener("DOMContentLoaded", () => {
  const logoutBtn = document.getElementById("logoutBtn");
  
  if (logoutBtn) {
    console.log("✅ Tombol logout ditemukan");
    logoutBtn.addEventListener("click", () => {
      console.log("🚪 Tombol logout diklik");
      localStorage.removeItem("adminData"); // hapus session login
      alert("Anda telah logout.");
      window.location.href = "login admin.html"; // arahkan ke halaman login
    });
  } else {
    console.log("❌ Tombol logout tidak ditemukan di halaman ini");
  }
});