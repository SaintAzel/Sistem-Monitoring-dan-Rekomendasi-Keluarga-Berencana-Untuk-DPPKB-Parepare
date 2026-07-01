import mysql from "mysql2/promise";
import dotenv from "dotenv";

dotenv.config();

let db;

try {
  db = await mysql.createConnection({
    host: process.env.DB_HOST || "localhost",
    user: process.env.DB_USER || "root",
    password: process.env.DB_PASSWORD || "",
    database: process.env.DB_NAME || "smartkb_db",
  });

  console.log("✅ Terhubung ke database MySQL (Promise-based)!");
} catch (err) {
  console.error("❌ Gagal terhubung ke database:", err.message);
}

export default db;
