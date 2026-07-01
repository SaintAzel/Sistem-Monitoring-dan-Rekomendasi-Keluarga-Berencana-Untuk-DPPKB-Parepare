import express from "express";
import cors from "cors";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5050;

// ✅ Middleware konfigurasi
app.use(cors({
  origin: "*", // izinkan semua asal request (sementara)
  methods: ["GET", "POST", "PUT", "DELETE"],
  allowedHeaders: ["Content-Type", "Authorization"]
}));

app.use(express.json());

// ✅ Logging request untuk debugging
app.use((req, res, next) => {
  console.log(`📥 ${req.method} ${req.url}`);
  next();
});

import db from "./config/db.js";
import adminRoutes from "./routes/adminRoutes.js";

// ✅ Route default
app.get("/", (req, res) => {
  console.log("📡 Endpoint / diakses");
  res.status(200).send("✅ Server berjalan dengan baik!");
});

// ✅ Route tambahan untuk tes POST
app.post("/test", (req, res) => {
  console.log("📤 Data diterima:", req.body);
  res.status(200).json({
    message: "Data berhasil diterima!",
    data: req.body
  });
});

// ✅ Route untuk login admin
app.use("/api/admin", adminRoutes);

// ✅ Jalankan server
app.listen(PORT, () => {
  console.log(`🚀 Server running on http://localhost:${PORT}`);
});
