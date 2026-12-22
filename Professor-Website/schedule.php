<?php
// Start the session
session_start();
include 'connectsql.php';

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
    <title>課表時間</title>
    <!-- Bootstrap CSS -->
    <link href="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
<!-- Navigation Bar -->
<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
    <a class="navbar-brand" href="#">YEH C.S. PROFILE</a>
    <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav ml-auto">
            <li class="nav-item">
                <a class="nav-link" href="home.php">Home</a>
            </li>
            <li class="nav-item active">
                <a class="nav-link" href="schedule.php">課表時間</a>
            </li>
            <?php
            // Check if user is logged in
            if (isset($_SESSION['username'])) {
                echo '<li class="nav-item"><a class="nav-link" href="backend.php">後臺管理</a></li>';
                echo '<li class="nav-item"><a class="nav-link" href="schedule_backend.php">課表管理</a></li>';
                echo '<li class="nav-item"><a class="nav-link" href="logout.php">Logout</a></li>';
            } else {
                // If not logged in, display the login link
                echo '<li class="nav-item"><a class="nav-link" href="login.php">LOGIN</a></li>';
            }
            ?>
        </ul>
    </div>
</nav>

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
                <td data-day="<?php echo $j; ?>" data-period="<?php echo $i + 1; ?>"></td>
                <?php endfor; ?>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
</section>

<!-- jQuery, Popper.js, and Bootstrap JS -->
<script src="https://code.jquery.com/jquery-3.5.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@popperjs/core@2.9.2/dist/umd/popper.min.js"></script>
<script src="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/js/bootstrap.min.js"></script>

<script>
    $(document).ready(function() {
        // Populate table with existing courses
        var courses = <?php echo json_encode($courses); ?>;
        courses.forEach(function(course) {
            var cell = $('[data-day="' + course.Day + '"][data-period="' + course.Period + '"]');
            cell.html(course.Course_Name + '<br>' + course.Grade + '<br>' + course.Class);
        });
    });
</script>

</body>
</html>
