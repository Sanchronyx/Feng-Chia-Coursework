<?php
include 'connectsql.php'; // Include your database connection file

// Check if the 'course_id' parameter is set in the POST request
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['course_id'])) {
    $course_id = $_POST['course_id'];

    // Prepare the SQL delete statement
    $sql = "DELETE FROM Courses WHERE Course_ID = ?";
    
    // Initialize the prepared statement
    if ($stmt = $conn->prepare($sql)) {
        // Bind the parameter to the SQL query
        $stmt->bind_param("i", $course_id);

        // Execute the statement
        if ($stmt->execute()) {
            // Send a success response
            echo json_encode(["status" => "success"]);
        } else {
            // Send an error response
            echo json_encode(["status" => "error", "message" => $stmt->error]);
        }

        // Close the statement
        $stmt->close();
    } else {
        // Send an error response if the statement couldn't be prepared
        echo json_encode(["status" => "error", "message" => $conn->error]);
    }
} else {
    // Send an error response if the course_id is not provided
    echo json_encode(["status" => "error", "message" => "No Course_ID provided to delete."]);
}

// Close the database connection
$conn->close();
?>
