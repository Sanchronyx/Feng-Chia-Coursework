<?php
include 'connectsql.php';
session_start();

// Check if user is logged in
if (!isset($_SESSION['username'])) {
    header("Location: login.php");
    exit();
}

// Handle AJAX request to save course information
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] === 'save_course') {
    $day = $_POST['day'];
    $period = $_POST['period'];
    $course_name = $_POST['course_name'];
    $professor_id = 1; // Fixed Professor_ID
    $time_period = $_POST['time_period'];
    $grade = $_POST['grade'];
    $class = $_POST['class'];
    $date = $_POST['date'];

    if (!empty($course_name) && !empty($time_period) && !empty($grade) && !empty($class) && !empty($date)) {
        $sql = "INSERT INTO Courses (Course_Name, Professor_ID, Time_Period, Grade, Class, Day, Period, Date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)";
        $stmt = $conn->prepare($sql);
        $stmt->bind_param('sisssiis', $course_name, $professor_id, $time_period, $grade, $class, $day, $period, $date);
        
        if ($stmt->execute()) {
            echo json_encode(["status" => "success"]);
        } else {
            echo json_encode(["status" => "error", "message" => $stmt->error]);
        }
        $stmt->close();
    } else {
        echo json_encode(["status" => "error", "message" => "All fields are required."]);
    }
    exit();
}

// Fetch courses data
$sql = "SELECT * FROM Courses";
$result = mysqli_query($conn, $sql);
$courses = [];
while ($row = mysqli_fetch_assoc($result)) {
    $courses[] = $row;
}
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Schedule Backend</title>
    <!-- Bootstrap CSS -->
    <link href="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .table td {
            cursor: pointer;
        }
    </style>
</head>
<body>
<!-- Navigation Bar -->
<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
    <a class="navbar-brand" href="#">課表管理主頁</a>
    <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav ml-auto">
            <li class="nav-item">
                <a class="nav-link" href="home.php">Home</a>
            </li>
            <li class="nav-item">
                <a class="nav-link" href="schedule.php">課表</a>
            </li>
            <li class="nav-item">
                <a class="nav-link active" href="schedule_backend.php">課表管理</a>
            </li>
            <li class="nav-item">
                <a class="nav-link" href="logout.php">登出</a>
            </li>
        </ul>
    </div>
</nav>

<div class="container mt-5">
    <!-- Schedule Section -->
    <section id="schedule" class="container mt-5">
        <h2>課表時間</h2>
        <table class="table table-bordered">
            <thead>
                <tr>
                    <th>時間/星期</th>
                    <th data-day="1">星期一</th>
                    <th data-day="2">星期二</th>
                    <th data-day="3">星期三</th>
                    <th data-day="4">星期四</th>
                    <th data-day="5">星期五</th>
                </tr>
            </thead>
            <tbody>
                <?php 
                $periods = [
                    "第1節<br>08:10-09:00",
                    "第2節<br>09:10-10:00",
                    "第3節<br>10:10-11:00",
                    "第4節<br>11:10-12:00",
                    "第5節<br>12:10-13:00",
                    "第6節<br>13:10-14:00",
                    "第7節<br>14:10-15:00",
                    "第8節<br>15:10-16:00",
                    "第9節<br>16:10-17:00",
                    "第10節<br>17:10-18:00",
                    "第11節<br>18:30-19:20",
                    "第12節<br>19:25-20:15",
                    "第13節<br>20:25-21:15",
                    "第14節<br>21:20-22:10"
                ];
                foreach ($periods as $i => $period): ?>
                <tr>
                    <td><?php echo $period; ?></td>
                    <?php for ($j = 1; $j <= 5; $j++): ?>
                    <td data-day="<?php echo $j; ?>" data-period="<?php echo $i + 1; ?>" data-time="<?php echo $period; ?>" data-date="星期<?php echo ['一', '二', '三', '四', '五'][$j-1]; ?>"></td>
                    <?php endfor; ?>
                </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </section>
</div>

<!-- Modal for adding course -->
<div class="modal fade" id="courseModal" tabindex="-1" role="dialog" aria-labelledby="courseModalLabel" aria-hidden="true">
    <div class="modal-dialog" role="document">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title" id="courseModalLabel">Add Course</h5>
                <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                    <span aria-hidden="true">&times;</span>
                </button>
            </div>
            <div class="modal-body">
                <form id="courseForm">
                    <input type="hidden" id="day" name="day">
                    <input type="hidden" id="period" name="period">
                    <input type="hidden" id="time_period" name="time_period">
                    <input type="hidden" id="date" name="date">
                    <div class="form-group">
                        <label for="course_name">Course Name</label>
                        <input type="text" class="form-control" id="course_name" name="course_name" placeholder="Enter course name" required>
                    </div>
                    <div class="form-group">
                        <label for="grade">Grade</label>
                        <input type="text" class="form-control" id="grade" name="grade" placeholder="Enter grade" required>
                    </div>
                    <div class="form-group">
                        <label for="class">Class</label>
                        <input type="text" class="form-control" id="class" name="class" placeholder="Enter class" required>
                    </div>
                    <button type="submit" class="btn btn-primary">Save Course</button>
                </form>
            </div>
        </div>
    </div>
</div>

<!-- jQuery, Popper.js, and Bootstrap JS -->
<script src="https://code.jquery.com/jquery-3.5.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@popperjs/core@2.9.2/dist/umd/popper.min.js"></script>
<script src="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/js/bootstrap.min.js"></script>

<script>
    $(document).ready(function() {
        $('.table td[data-day]').click(function() {
            var day = $(this).data('day');
            var period = $(this).data('period');
            var time = $(this).data('time');
            var date = $(this).data('date');
            $('#day').val(day);
            $('#period').val(period);
            $('#time_period').val(time);
            $('#date').val(date);
            $('#courseModal').modal('show');
        });

        $('#courseForm').submit(function(e) {
            e.preventDefault();
            $.ajax({
                url: 'schedule_backend.php',
                type: 'POST',
                data: $(this).serialize() + '&action=save_course',
                dataType: 'json',
                success: function(response) {
                    if (response.status === 'success') {
                        $('#courseModal').modal('hide');
                        location.reload();
                    } else {
                        alert(response.message);
                    }
                },
                error: function() {
                    alert('An error occurred while saving the course.');
                }
            });
        });

        // Handle delete button click
        $(document).on('click', '.delete-course', function() {
            var course_id = $(this).data('id');
            if (confirm('Are you sure you want to delete this course?')) {
                $.ajax({
                    url: 'schedule_course_deletion.php',
                    type: 'POST',
                    data: { course_id: course_id },
                    dataType: 'json',
                    success: function(response) {
                        if (response.status === 'success') {
                            location.reload();
                        } else {
                            alert(response.message);
                        }
                    },
                    error: function() {
                        alert('An error occurred while deleting the course.');
                    }
                });
            }
        });

        // Populate table with existing courses
        var courses = <?php echo json_encode($courses); ?>;
        courses.forEach(function(course) {
            var cell = $('[data-day="' + course.Day + '"][data-period="' + course.Period + '"]');
            cell.html(course.Course_Name + '<br>' + course.Grade + '<br>' + course.Class +
                      '<br><button class="btn btn-danger btn-sm delete-course" data-id="' + course.Course_ID + '">Delete</button>');
        });
    });
</script>

</body>
</html>
