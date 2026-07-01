/* ============================================================
   Halaman Kelola Konten - Admin DPPKB Parepare
   Versi FINAL — FIX kategori, upload & edit
   ============================================================ */
document.addEventListener("DOMContentLoaded", () => {
  console.log("📢 JS Kelola Konten dimuat");

  // ============================================================
  // 🔧 ELEMENT UTAMA
  // ============================================================
  const contentList =
    document.getElementById("contentList") ||
    document.getElementById("kontenCards");

  const uploadForm = document.getElementById("uploadForm");
  const fileInput = document.getElementById("fileInput");

  // Modal Edit
  const editModal = document.getElementById("editModal");
  const closeModal = document.getElementById("closeModal");
  const editFileInput = document.getElementById("editFileInput");
  const editDescription = document.getElementById("editDescription");
  const saveChanges = document.getElementById("saveChanges");

  let currentEditId = null;

  // ============================================================
  // 🔧 HELPER: Build URL gambar
  // ============================================================
  const buildImageUrl = (filename) => {
    if (!filename) return "/assets/image-placeholder.png";
    const clean = filename.replace(/^uploads\//, "").replace(/^\/+/, "");
    return `http://127.0.0.1:5000/uploads/${clean}`;
  };

  // ============================================================
  // 🔄 LOAD KONTEN
  // ============================================================
  async function loadKonten() {
    if (!contentList) return;

    contentList.innerHTML = "";

    try {
      const res = await fetch("http://127.0.0.1:5000/admin/konten");
      const data = await res.json();

      if (!data.length) {
        contentList.innerHTML = `<div class="empty-message">Belum ada konten diupload</div>`;
        return;
      }

      data.forEach((item) => {
        const card = document.createElement("div");
        card.classList.add("konten-card");

        card.innerHTML = `
          <img src="${buildImageUrl(item.gambar)}" class="konten-img">
          <div class="konten-info">
            <h3>${item.judul}</h3>
            <p>${item.deskripsi}</p>
            <p class="tanggal">📅 ${
              item.tanggal_update
                ? new Date(item.tanggal_update).toLocaleDateString("id-ID")
                : "-"
            }</p>
            <span class="tag">Kategori: ${item.kategori}</span>
          </div>

          <div class="konten-actions">
            <button class="edit-btn" data-id="${item.id}">Edit</button>
            <button class="delete-btn" data-id="${item.id}">Hapus</button>
          </div>
        `;

        contentList.appendChild(card);
      });

      // EVENT Edit
      document.querySelectorAll(".edit-btn").forEach((btn) =>
        btn.addEventListener("click", () => openEditModal(btn.dataset.id))
      );

      // EVENT Delete
      document.querySelectorAll(".delete-btn").forEach((btn) =>
        btn.addEventListener("click", () => deleteKonten(btn.dataset.id))
      );
    } catch (err) {
      console.error("❌ Gagal memuat konten:", err);
      contentList.innerHTML = `<div class="error-message">Gagal memuat data dari server.</div>`;
    }
  }

  // ============================================================
  // 📤 UPLOAD KONTEN
  // ============================================================
  if (uploadForm) {
    uploadForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const file = fileInput.files[0];
      const judul = document.getElementById("judul").value.trim();
      const deskripsi = document.getElementById("deskripsi").value.trim();
      const edukasi = document.getElementById("kategoriEdukasi");
      const informasi = document.getElementById("kategoriInformasi");

      if (!file) return alert("Silakan pilih gambar terlebih dahulu.");
      if (!judul || !deskripsi)
        return alert("Judul dan deskripsi harus diisi.");

      const fd = new FormData();
      fd.append("file", file);
      fd.append("judul", judul);
      fd.append("deskripsi", deskripsi);
      fd.append("edukasi", edukasi?.checked ? "1" : "0");
      fd.append("informasi", informasi?.checked ? "1" : "0");

      try {
        const res = await fetch(
          "http://127.0.0.1:5000/admin/upload-konten",
          {
            method: "POST",
            body: fd,
          }
        );

        const result = await res.json();
        if (!res.ok) throw new Error(result.error);

        alert("Konten berhasil diupload!");
        uploadForm.reset();
        fileInput.value = "";
        loadKonten();
      } catch (err) {
        console.error("❌ Upload gagal:", err);
        alert("Terjadi kesalahan saat upload.");
      }
    });
  }

  // ============================================================
  // ✏️ BUKA MODAL EDIT
  // ============================================================
  async function openEditModal(id) {
    currentEditId = id;

    try {
      const res = await fetch("http://127.0.0.1:5000/admin/konten");
      const all = await res.json();
      const konten = all.find((k) => String(k.id) === String(id));

      if (!konten) return alert("Konten tidak ditemukan.");

      editDescription.value = konten.deskripsi;

      // Checkbox kategori
      const edu = document.getElementById("editKategoriEdukasi");
      const info = document.getElementById("editKategoriInformasi");

      if (edu) edu.checked = konten.kategori === "edukasi";
      if (info) info.checked = konten.kategori === "informasi";

      editModal.style.display = "block";
    } catch (err) {
      console.error("❌ Gagal mengambil data konten:", err);
      alert("Gagal membuka menu edit.");
    }
  }

  // ============================================================
  // 💾 SIMPAN PERUBAHAN EDIT
  // ============================================================
  if (saveChanges) {
    saveChanges.addEventListener("click", async () => {
      if (!currentEditId) return;

      const fd = new FormData();
      fd.append("deskripsi", editDescription.value);

      const edu = document.getElementById("editKategoriEdukasi");
      const info = document.getElementById("editKategoriInformasi");

      // kategori harus hanya 1
      if (edu.checked) {
        fd.append("kategori", "edukasi");
      } else if (info.checked) {
        fd.append("kategori", "informasi");
      }

      // file baru jika ada
      if (editFileInput.files[0]) {
        fd.append("file", editFileInput.files[0]);
      }

      try {
        const res = await fetch(
          `http://127.0.0.1:5000/admin/konten/${currentEditId}`,
          {
            method: "PUT",
            body: fd,
          }
        );

        const result = await res.json();
        if (!res.ok) throw new Error(result.error);

        alert("Konten berhasil diperbarui!");
        editModal.style.display = "none";
        currentEditId = null;

        loadKonten();
      } catch (err) {
        console.error("❌ Edit gagal:", err);
        alert("Gagal memperbarui konten.");
      }
    });
  }

  // ============================================================
  // 🗑️ HAPUS KONTEN
  // ============================================================
  async function deleteKonten(id) {
    if (!confirm("Yakin ingin menghapus konten ini?")) return;

    try {
      const res = await fetch(
        `http://127.0.0.1:5000/admin/konten/${id}`,
        {
          method: "DELETE",
        }
      );

      const result = await res.json();
      if (!res.ok) throw new Error(result.error);

      alert("Konten berhasil dihapus!");
      loadKonten();
    } catch (err) {
      console.error("❌ Gagal menghapus:", err);
      alert("Gagal menghapus konten.");
    }
  }

  // ============================================================
  // ❌ TUTUP MODAL
  // ============================================================
  if (closeModal) {
    closeModal.addEventListener("click", () => {
      editModal.style.display = "none";
      currentEditId = null;
    });
  }

  window.addEventListener("click", (e) => {
    if (e.target === editModal) {
      editModal.style.display = "none";
      currentEditId = null;
    }
  });

  // Load awal
  loadKonten();
});
