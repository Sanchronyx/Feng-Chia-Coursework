<?php
// Start the session
session_start();
include 'connectsql.php';

// Enable error reporting
error_reporting(E_ALL);
ini_set('display_errors', 1);

// Fetch profile data
$sql = "SELECT * FROM Professor WHERE Professor_ID=1";
$result = mysqli_query($conn, $sql);
if ($result) {
    $row = mysqli_fetch_assoc($result);
    $pro_Name = $row['P_Name'];
    $level = $row['Position'];
    $info = $row['Info'];
    $picture = $row['Display_Picture_Data'];
} else {
    die("Error fetching professor's information: " . mysqli_error($conn));
}

// Fetch other data
$education_query = "SELECT * FROM Academic_Background"; 
$education_result = $conn->query($education_query);
if (!$education_result) {
    die("Error executing education query: " . $conn->error);
}

$expertise_query = "SELECT * FROM Speciality";
$expertise_result = $conn->query($expertise_query);
if (!$expertise_result) {
    die("Error executing expertise query: " . $conn->error);
}

$internal_award_query = "SELECT * FROM Internal_Award";
$internal_award_result = $conn->query($internal_award_query);
if (!$internal_award_result) {
    die("Error executing internal award query: " . $conn->error);
}

$external_award_query = "SELECT * FROM External_Awards";
$external_award_result = $conn->query($external_award_query);
if (!$external_award_result) {
    die("Error executing external award query: " . $conn->error);
}

$periodical_query = "SELECT * FROM Periodical";
$periodical_result = $conn->query($periodical_query);
if (!$periodical_result) {
    die("Error executing periodical query: " . $conn->error);
}

$thesis_query = "SELECT * FROM Thesis";
$thesis_result = $conn->query($thesis_query);
if (!$thesis_result) {
    die("Error executing thesis query: " . $conn->error);
}

$industry_academia_query = "SELECT * FROM Industry_Academia_Cooperation";
$industry_academia_result = $conn->query($industry_academia_query);
if (!$industry_academia_result) {
    die("Error executing industry academia query: " . $conn->error);
}

$seminar_query = "SELECT * FROM Seminar";
$seminar_result = $conn->query($seminar_query);
if (!$seminar_result) {
    die("Error executing seminar query: " . $conn->error);
}
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>教授個人網頁</title>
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
            <li class="nav-item active">
                <a class="nav-link" href="#">Home</a>
            </li>
            <li class="nav-item">
                <a class="nav-link" href="schedule.php">課表時間</a>
            </li>
            <?php
            // Check if user is logged in
            if (isset($_SESSION['username'])) {
                echo '<li class="nav-item"><a class="nav-link" href="home_backend.php">後臺管理</a></li>';
                echo '<li class="nav-item"><a class="nav-link" href="logout.php">Logout</a></li>';
            } else {
                // If not logged in, display the login link
                echo '<li class="nav-item"><a class="nav-link" href="login.php">LOGIN</a></li>';
            }
            ?>
        </ul>
    </div>
</nav>

<!-- Home Section -->
<section id="home" class="container mt-5">
    <div class="row">
        <div class="col-md-8">
            <h1 style="font-weight: bold"><?php echo $pro_Name; ?></h1>
            <h5 style="color: #007bff; font-weight: bold"><?php echo $level; ?></h5>
            <p><?php echo $info; ?></p>
        </div>
        <div class="col-md-4">
            <?php
            if (!empty($picture)) {
                echo '<img src="' . $picture . '" class="img-fluid rounded" alt="Professor Image">';
            } else {
                echo '<img src="default_image.jpg" class="img-fluid rounded" alt="Default Image">';
            }
            ?>
        </div>
        <div class="card">
            <div class="card-body">
                <h5 class="card-title"> Contact Information</h5>
                <ul class="list-unstyled">
                    <li><strong>EMAIL:</strong> faculty@example.org</li>
                    <li><strong>分機號碼:</strong> #0000</li>
                </ul>
            </div>
        </div>
    </div>
</section>

<!-- Education and Expertise Section -->
<section id="info" class="container mt-5">
    <div class="row">
        <div class="col-md-6">
            <div class="info-card">
                <h3>學歷</h3>
                <ul>
                    <?php
                    if ($education_result->num_rows > 0) {
                        while ($row = $education_result->fetch_assoc()) {
                            echo "<li>{$row['University']} {$row['Degree']}</li>";
                        }
                    } else {
                        echo "<p>未提供學歷信息。</p>";
                    }
                    ?>
                </ul>
            </div>
        </div>
        <div class="col-md-6">
            <div class="info-card">
                <h3>專長</h3>
                <ul>
                    <?php
                    if ($expertise_result->num_rows > 0) {
                        while ($row = $expertise_result->fetch_assoc()) {
                            echo "<li>{$row['Specialty']}</li>";
                        }
                    } else {
                        echo "<p>未提供專長信息。</p>";
                    }
                    ?>
                </ul>
            </div>
        </div>
    </div>
</section>

<!-- School Experiences Section -->
<section id="experiences" class="container mt-5">
    <div class="row">
        <div class="col-md-6">
            <h3>校內經歷</h3>
            <ul>
                <?php
                if ($internal_award_result->num_rows > 0) {
                    while ($row = $internal_award_result->fetch_assoc()) {
                        echo "<li>{$row['Occupation']} - {$row['Position']}</li>";
                    }
                } else {
                    echo "<p>未提供校內經歷信息。</p>";
                }
                ?>
            </ul>
        </div>
        <div class="col-md-6">
            <h3>校外經歷</h3>
            <ul>
                <?php
                if ($external_award_result->num_rows > 0) {
                    while ($row = $external_award_result->fetch_assoc()) {
                        echo "<li>{$row['Event_Name']} - {$row['Host_Organization']} ({$row['Reward_Date']})</li>";
                    }
                } else {
                    echo "<p>未提供校外經歷信息。</p>";
                }
                ?>
            </ul>
        </div>
    </div>
</section>

<!-- Thesis Section -->
<section id="thesis" class="container mt-5 thesis-section">
    <div class="row">
        <div class="col-12">
            <h3>論文及參與計畫</h3>
            <div class="btn-group" role="group" aria-label="Expand and Collapse buttons">
                <button type="button" class="btn btn-primary">全部展開</button>
                <button type="button" class="btn btn-secondary">全部縮合</button>
            </div>
            <div class="card">
                <div class="card-header">發表期刊論文</div>
                <div class="card-body">
                    <ol>
                        <?php
                        if ($periodical_result->num_rows > 0) {
                            while ($row = $periodical_result->fetch_assoc()) {
                                echo "<li>{$row['Publisher']} - {$row['Page_Number']}</li>";
                            }
                        } else {
                            echo "<p>未提供發表期刊論文信息。</p>";
                        }
                        ?>
                    </ol>
                </div>
            </div>
            <div class="card">
                <div class="card-header">會議論文</div>
                <div class="card-body">
                    <ol>
                        <?php
                        if ($thesis_result->num_rows > 0) {
                            while ($row = $thesis_result->fetch_assoc()) {
                                echo "<li>{$row['Author']} - {$row['Thesis_Name']}</li>";
                            }
                        } else {
                            echo "<p>未提供會議論文信息。</p>";
                        }
                        ?>
                    </ol>
                </div>
            </div>
            <div class="card">
                <div class="card-header">產學合作</div>
                <div class="card-body">
                    <ol>
                        <?php
                        if ($industry_academia_result->num_rows > 0) {
                            while ($row = $industry_academia_result->fetch_assoc()) {
                                echo "<li>{$row['Role_Assumed']} - {$row['Project_Name']} ({$row['Collaboration_Date']})</li>";
                            }
                        } else {
                            echo "<p>未提供產學合作信息。</p>";
                        }
                        ?>
                    </ol>
                </div>
            </div>
            <div class="card">
                <div class="card-header">校外獎勵及指導學生獲獎</div>
                <div class="card-body">
                    <ol>
                        <?php
                        if ($seminar_result->num_rows > 0) {
                            while ($row = $seminar_result->fetch_assoc()) {
                                echo "<li>{$row['Conference_Time']} - {$row['Conference_Name']} ({$row['Conference_Location']})</li>";
                            }
                        } else {
                            echo "<p>未提供校外獎勵及指導學生獲獎信息。</p>";
                        }
                        ?>
                    </ol>
                </div>
            </div>
        </div>
    </div>
</section>

<!-- Bootstrap JS and dependencies -->
<script src="https://code.jquery.com/jquery-3.5.1.slim.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@popperjs/core@2.5.4/dist/umd/popper.min.js"></script>
<script src="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/js/bootstrap.min.js"></script>
</body>
</html>
