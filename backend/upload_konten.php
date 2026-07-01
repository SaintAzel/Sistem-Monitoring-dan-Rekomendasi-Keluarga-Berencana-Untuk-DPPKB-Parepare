<?php
include "koneksi.php";

$judul = $_POST['judul'];
$deskripsi = $_POST['deskripsi'];

$target_dir = "uploads/";
$filename = basename($_FILES["gambar"]["name"]);
$target_file = $target_dir . $filename;

// Pindahkan file ke folder uploads
if (move_uploaded_file($_FILES["gambar"]["tmp_name"], $target_file)) {
    // Simpan ke database
    $query = "INSERT INTO konten (judul, deskripsi, gambar) VALUES ('$judul', '$deskripsi', '$filename')";
    mysqli_query($conn, $query);

    echo "success";
} else {
    echo "error";
}
?>
