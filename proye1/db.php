<?php
$host = "localhost";
$port = 3307;
$user = "root";
$pass = "admon"; 
$dbname = "proye1";

$conn = new mysqli($host, $user, $pass, $dbname, $port);

if ($conn->connect_error) {
    die("Conexión fallida: " . $conn->connect_error);
}
?>
