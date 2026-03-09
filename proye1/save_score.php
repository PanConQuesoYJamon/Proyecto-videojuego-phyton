<?php
header("Content-Type: application/json");
include "db.php";

if (isset($_POST["nickname"], $_POST["score"], $_POST["level"], $_POST["finished"])) {
    $nickname = $conn->real_escape_string($_POST["nickname"]);
    $score = (int)$_POST["score"];
    $level = (int)$_POST["level"];
    $finished = (int)$_POST["finished"];

    $sql = "INSERT INTO scores (nickname, score, level_reached, finished) 
            VALUES ('$nickname', $score, $level, $finished)";

    if ($conn->query($sql) === TRUE) {
        echo json_encode(["status" => "success", "message" => "Score guardado correctamente"]);
    } else {
        echo json_encode(["status" => "error", "message" => $conn->error]);
    }
} else {
    echo json_encode(["status" => "error", "message" => "Datos incompletos"]);
}
?>
