<?php
error_reporting(E_ALL);
ini_set('display_errors', 1);
include 'connectsql.php';

if (isset($_GET['id']) && isset($_GET['type'])) {
    $id = $_GET['id'];
    $type = $_GET['type'];

    if ($type == 'academic') {
        $sql = "DELETE FROM Academic_Background WHERE Academic_Background_ID = ?";
    } elseif ($type == 'internal_award') {
        $sql = "DELETE FROM Internal_Award WHERE Internal_Award_ID = ?";
    } elseif ($type == 'specialty') {
        $sql = "DELETE FROM Speciality WHERE Specialty_ID = ?";
    } elseif ($type == 'external_award') {
        $sql = "DELETE FROM External_Awards WHERE External_Awards_ID = ?";
    } elseif ($type == 'periodical') {
        $sql = "DELETE FROM Periodical WHERE Periodical_ID = ?";
    } elseif ($type == 'thesis') {
        $sql = "DELETE FROM Thesis WHERE Thesis_ID = ?";
    } elseif ($type == 'industry_academia') {
        $sql = "DELETE FROM Industry_Academia_Cooperation WHERE Industry_Award_ID = ?";
    } elseif ($type == 'seminar') {
        $sql = "DELETE FROM Seminar WHERE Seminar_ID = ?";
    } else {
        echo "Invalid deletion type.";
        exit();
    }

    if ($stmt = $conn->prepare($sql)) {
        $stmt->bind_param("s", $id);

        if ($stmt->execute()) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error executing query: " . $stmt->error;
        }

        $stmt->close();
    } else {
        echo "Error preparing statement: " . $conn->error;
    }
} else {
    echo "No ID or type provided to delete.";
}

$conn->close();
?>
