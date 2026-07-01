import db from "../config/db.js";
import bcrypt from "bcrypt";

// === LOGIN ADMIN ===
export const loginAdmin = async (req, res) => {
  try {
    const { username, password } = req.body;

    // cek apakah username ada di database
    const [rows] = await db.query("SELECT * FROM admin_user WHERE username = ?", [username]);

    if (rows.length === 0) {
      return res.status(401).json({ message: "Username tidak ditemukan!" });
    }

    const admin = rows[0];

    // verifikasi password hash
    const isPasswordValid = await bcrypt.compare(password, admin.password_hash);
    if (!isPasswordValid) {
      return res.status(401).json({ message: "Password salah!" });
    }

    // login berhasil
    res.status(200).json({
      message: "Login berhasil!",
      admin: {
        id: admin.id,
        username: admin.username,
      },
    });
  } catch (err) {
    console.error("❌ Error login:", err);
    res.status(500).json({ message: "Terjadi kesalahan server." });
  }
};
