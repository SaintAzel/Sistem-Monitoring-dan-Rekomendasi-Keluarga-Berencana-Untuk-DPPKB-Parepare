import express from "express";
import cors from "cors";
import bodyParser from "body-parser";
import dotenv from "dotenv";
import db from "./config/db.js";

dotenv.config();

const app = express();

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(express.json());

// Tes endpoint utama
app.get("/", (req, res) => {
  res.send("🚀 Backend DPPKB berjalan dengan baik!");
});

// Export untuk server.js
export default app;
