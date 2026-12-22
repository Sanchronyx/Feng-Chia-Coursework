<?php
// Debug and session setup
error_reporting(E_ALL);
ini_set('display_errors', 1);
include 'connectsql.php';
session_start();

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
    echo "Error fetching professor's information: " . mysqli_error($conn);
}

// Handle Academic Achievements
if (isset($_POST['submit'])) {
    $degree = $_POST['degree'];
    $university = $_POST['university'];
    $professor_id = 1;

    if (!empty($degree) && !empty($university)) {
        $sql = "INSERT INTO Academic_Background (Professor_ID, Degree, University) VALUES ('$professor_id', '$degree', '$university')";
        if (mysqli_query($conn, $sql)) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $sql . "<br>" . mysqli_error($conn);
        }
    }
}

// Handle Personal Information
if (isset($_POST['submit2'])) {
    $pro_name = $_POST['P_Name'];
    $level = $_POST['Position'];
    $info = $_POST['Info'];
    $target_dir = "uploads/";
    $target_file = $target_dir . basename($_FILES['Display_Picture_Data']['name']);

    // Check if file was uploaded without errors
    if (isset($_FILES['Display_Picture_Data']) && $_FILES['Display_Picture_Data']['error'] == 0) {
        // Move the uploaded file to the target directory
        if (move_uploaded_file($_FILES['Display_Picture_Data']['tmp_name'], $target_file)) {
            $picture = $target_file; // Update the picture path
        } else {
            echo "Error moving uploaded file.";
            $picture = ''; // Set picture to empty string if upload fails
        }
    } else {
        $picture = $row['Display_Picture_Data']; // Keep existing picture if no new file is uploaded
    }

    $sql = "UPDATE Professor SET P_Name='$pro_name', Display_Picture_Data='$picture', Info='$info', Position='$level' WHERE Professor_ID=1";
    if (mysqli_query($conn, $sql)) {
        echo "個人資料已成功更新";
    } else {
        echo "更新個人資料時出錯：" . mysqli_error($conn);
    }
}

// Handle Specialization
if (isset($_POST['submit3'])) {
    $speciality = $_POST['Specialty'];
    $professor_id = 1;
    if (!empty($speciality)) {
        $sql = "INSERT INTO Speciality (Professor_ID, Specialty) VALUES ('$professor_id', '$speciality')";
        if (mysqli_query($conn, $sql)) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $sql . "<br>" . mysqli_error($conn);
        }
    }
}

// Handle Internal Awards
if (isset($_POST['submit4'])) {
    $occupation = $_POST['occupation'];
    $position = $_POST['position'];
    $professor_id = 1;
    if (!empty($occupation) && !empty($position)) {
        $sql = "INSERT INTO Internal_Award (Professor_ID, Occupation, Position) VALUES ('$professor_id', '$occupation', '$position')";
        if (mysqli_query($conn, $sql)) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $sql . "<br>" . mysqli_error($conn);
        }
    }
}

// Handle External Awards
if (isset($_POST['submit5'])) {
    $event_name = $_POST['event_name'];
    $reward_date = $_POST['reward_date'];
    $host_organization = $_POST['host_organization'];
    $professor_id = 1;
    if (!empty($event_name) && !empty($reward_date) && !empty($host_organization)) {
        $sql = "INSERT INTO External_Awards (Professor_ID, Event_Name, Reward_Date, Host_Organization) VALUES ('$professor_id', '$event_name', '$reward_date', '$host_organization')";
        if (mysqli_query($conn, $sql)) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $sql . "<br>" . mysqli_error($conn);
        }
    }
}

// Handle Periodicals
if (isset($_POST['submit_periodical'])) {
    $publisher = $_POST['publisher'];
    $page_number = $_POST['page_number'];
    $professor_id = 1;

    if (!empty($publisher) && !empty($page_number)) {
        $stmt = $conn->prepare("INSERT INTO Periodical (Professor_ID, Publisher, Page_Number) VALUES (?, ?, ?)");
        $stmt->bind_param("iss", $professor_id, $publisher, $page_number);
        if ($stmt->execute()) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $stmt->error;
        }
        $stmt->close();
    }
}

// Handle Thesis
if (isset($_POST['submit_thesis'])) {
    $author = $_POST['author'];
    $thesis_name = $_POST['thesis_name'];
    $professor_id = 1;

    if (!empty($author) && !empty($thesis_name)) {
        $stmt = $conn->prepare("INSERT INTO Thesis (Professor_ID, Author, Thesis_Name) VALUES (?, ?, ?)");
        $stmt->bind_param("iss", $professor_id, $author, $thesis_name);
        if ($stmt->execute()) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $stmt->error;
        }
        $stmt->close();
    }
}

// Handle Industry-Academia Cooperation
if (isset($_POST['submit_industry_academia'])) {
    $role_assumed = $_POST['role_assumed'];
    $project_name = $_POST['project_name'];
    $collaboration_date = $_POST['collaboration_date'];
    $professor_id = 1;

    if (!empty($role_assumed) && !empty($project_name) && !empty($collaboration_date)) {
        $sql = "INSERT INTO Industry_Academia_Cooperation (Professor_ID, Role_Assumed, Project_Name, Collaboration_Date) VALUES ('$professor_id', '$role_assumed', '$project_name', '$collaboration_date')";
        if (mysqli_query($conn, $sql)) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $sql . "<br>" . mysqli_error($conn);
        }
    }
}

// Handle Seminar
if (isset($_POST['submit_seminar'])) {
    $conference_time = $_POST['conference_time'];
    $conference_name = $_POST['conference_name'];
    $conference_location = $_POST['conference_location'];
    $professor_id = 1;

    if (!empty($conference_time) && !empty($conference_name) && !empty($conference_location)) {
        $sql = "INSERT INTO Seminar (Professor_ID, Conference_Time, Conference_Name, Conference_Location) VALUES ('$professor_id', '$conference_time', '$conference_name', '$conference_location')";
        if (mysqli_query($conn, $sql)) {
            header("Location: home_backend.php");
            exit();
        } else {
            echo "Error: " . $sql . "<br>" . mysqli_error($conn);
        }
    }
}

// Fetch data for display
$education_query = "SELECT * FROM Academic_Background"; 
$education_result = $conn->query($education_query);

$expertise_query = "SELECT * FROM Speciality";
$expertise_result = $conn->query($expertise_query);

$internal_award_query = "SELECT * FROM Internal_Award";
$internal_award_result = $conn->query($internal_award_query);

$external_award_query = "SELECT * FROM External_Awards";
$external_award_result = $conn->query($external_award_query);

$periodical_query = "SELECT * FROM Periodical";
$periodical_result = $conn->query($periodical_query);

$thesis_query = "SELECT * FROM Thesis";
$thesis_result = $conn->query($thesis_query);

$industry_academia_query = "SELECT * FROM Industry_Academia_Cooperation";
$industry_academia_result = $conn->query($industry_academia_query);

$seminar_query = "SELECT * FROM Seminar";
$seminar_result = $conn->query($seminar_query);
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>後臺管理區</title>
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
            <li class="nav-item">
                <a class="nav-link" href="schedule.php">課表時間</a>
            </li>
            <?php
            if (isset($_SESSION['username'])) {
                echo '<li class="nav-item"><a class="nav-link active" href="home_backend.php">後臺管理</a></li>';
                echo '<li class="nav-item"><a class="nav-link" href="logout.php">Logout</a></li>';
            } else {
                echo '<li class="nav-item"><a class="nav-link" href="login.php">LOGIN</a></li>';
            }
            ?>
        </ul>
    </div>
</nav>

<div class="container mt-5">
    <!-- Academic Achievements Section -->
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    學術成就
                </div>
                <div class="card-body">
                    <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="degree">學位</label>
                            <input type="text" class="form-control" id="degree" name="degree" placeholder="Enter your degree" required>
                        </div>
                        <div class="form-group">
                            <label for="university">大學</label>
                            <input type="text" class="form-control" id="university" name="university" placeholder="Enter your university" required>
                        </div>
                        <button type="submit" name="submit" class="btn btn-primary">Add Academic Background</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>學位</th>
                                <th>大學</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            if ($education_result->num_rows > 0) {
                                while ($row = $education_result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Degree"]."</td>";
                                    echo "<td>".$row["University"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["Academic_Background_ID"]."&type=academic' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='3'>No academic background found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- Personal Information Section -->
<div class="row justify-content-center mt-5">
    <div class="col-md-8">
        <div class="card">
            <div class="card-header">
                個人資料修改
            </div>
            <div class="card-body">
                <form action="home_backend.php" method="post" enctype="multipart/form-data">
                    <div class="form-group row">
                        <label for="P_Name" class="col-sm-3 col-form-label">姓名</label>
                        <div class="col-sm-7">
                            <textarea type="text" class="form-control" id="P_Name" name="P_Name" readonly required><?php echo $pro_Name; ?></textarea>
                        </div>
                        <div class="col-sm-2">
                            <button type="button" class="btn btn-secondary" onclick="editField('P_Name')">編輯</button>
                        </div>
                    </div>
                    <div class="form-group row">
                        <label for="Position" class="col-sm-3 col-form-label">教授等級</label>
                        <div class="col-sm-7">
                            <textarea type="text" class="form-control" id="Position" name="Position" readonly required><?php echo $level; ?></textarea>
                        </div>
                        <div class="col-sm-2">
                            <button type="button" class="btn btn-secondary" onclick="editField('Position')">編輯</button>
                        </div>
                    </div>
                    <div class="form-group row">
                        <label for="Info" class="col-sm-3 col-form-label">個人簡介</label>
                        <div class="col-sm-7">
                            <textarea class="form-control" id="Info" name="Info" rows="6" readonly required><?php echo $info; ?></textarea>
                        </div>
                        <div class="col-sm-2">
                            <button type="button" class="btn btn-secondary" onclick="editField('Info')">編輯</button>
                        </div>
                    </div>
                    <div class="form-group row">
                        <label for="Display_Picture_Data" class="col-sm-3 col-form-label">照片</label>
                        <div class="col-sm-7">
                            <?php
                            if (!empty($picture)) {
                                echo '<img src="'.$picture.'" alt="Display Picture" class="img-fluid">';
                            }
                            ?>
                            <input type="file" class="form-control-file" id="Display_Picture_Data" name="Display_Picture_Data" accept=".jpg,.jpeg,.png">
                        </div>
                    </div>
                    <button type="submit" name="submit2" class="btn btn-primary">Update Personal Information</button>
                </form>
            </div>
        </div>
    </div>
</div>

    <!-- Specialization Section -->
    <div class="row justify-content-center mt-5">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    專長
                </div>
                <div class="card-body">
                    <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="Specialty">專長</label>
                            <input type="text" class="form-control" id="Specialty" name="Specialty" placeholder="Enter your specialty" required>
                        </div>
                        <button type="submit" name="submit3" class="btn btn-primary">Add Specialty</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>專長</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            if ($expertise_result->num_rows > 0) {
                                while ($row = $expertise_result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Specialty"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["Specialty_ID"]."&type=specialty' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='2'>No specialization found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- Internal Awards Section -->
    <div class="row justify-content-center mt-5">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    校內經歷
                </div>
                <div class="card-body">
                    <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="occupation">Occupation</label>
                            <input type="text" class="form-control" id="occupation" name="occupation" placeholder="Enter occupation" required>
                        </div>
                        <div class="form-group">
                            <label for="position">Position</label>
                            <textarea class="form-control" id="position" name="position" placeholder="Enter position" required></textarea>
                        </div>
                        <button type="submit" name="submit4" class="btn btn-primary">Add Internal Award</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>Occupation</th>
                                <th>Position</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            if ($internal_award_result->num_rows > 0) {
                                while ($row = $internal_award_result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Occupation"]."</td>";
                                    echo "<td>".$row["Position"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["Internal_Award_ID"]."&type=internal_award' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='3'>No internal awards found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- External Awards Section -->
    <div class="row justify-content-center mt-5">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    校外經歷
                </div>
                <div class="card-body">
                    <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="event_name">活動名稱</label>
                            <input type="text" class="form-control" id="event_name" name="event_name" placeholder="Enter event name" required>
                        </div>
                        <div class="form-group">
                            <label for="reward_date">獎勵日期</label>
                            <input type="date" class="form-control" id="reward_date" name="reward_date" required>
                        </div>
                        <div class="form-group">
                            <label for="host_organization">主辦單位</label>
                            <input type="text" class="form-control" id="host_organization" name="host_organization" placeholder="Enter host organization" required>
                        </div>
                        <button type="submit" name="submit5" class="btn btn-primary">Add External Award</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>活動名稱</th>
                                <th>獎勵日期</th>
                                <th>主辦單位</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            if ($external_award_result->num_rows > 0) {
                                while ($row = $external_award_result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Event_Name"]."</td>";
                                    echo "<td>".$row["Reward_Date"]."</td>";
                                    echo "<td>".$row["Host_Organization"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["External_Awards_ID"]."&type=external_award' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='4'>No external awards found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

<!-- Periodicals Section -->
<div class="row justify-content-center mt-5">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    發表期刊論文
                </div>
                <div class="card-body">
                    <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="publisher">出版商</label>
                            <input type="text" class="form-control" id="publisher" name="publisher" placeholder="Enter publisher" required>
                        </div>
                        <div class="form-group">
                            <label for="page_number">頁碼</label>
                            <input type="text" class="form-control" id="page_number" name="page_number" placeholder="Enter page number" required>
                        </div>
                        <button type="submit" name="submit_periodical" class="btn btn-primary">Add Periodical</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>出版商</th>
                                <th>頁碼</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            $sql = "SELECT * FROM Periodical WHERE Professor_ID = 1";
                            $result = $conn->query($sql);

                            if ($result->num_rows > 0) {
                                while ($row = $result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Publisher"]."</td>";
                                    echo "<td>".$row["Page_Number"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["Periodical_ID"]."&type=periodical' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='3'>No periodicals found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- Thesis Section -->
    <div class="row justify-content-center mt-5">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    會議論文
                </div>
                <div class="card-body">
                <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="author">作者</label>
                            <input type="text" class="form-control" id="author" name="author" placeholder="Enter author" required>
                        </div>
                        <div class="form-group">
                            <label for="thesis_name">論文名稱</label>
                            <input type="text" class="form-control" id="thesis_name" name="thesis_name" placeholder="Enter thesis name" required>
                        </div>
                        <div class="form-group">
                            <label for="seminar_id">研討會ID</label>
                            <input type="text" class="form-control" id="seminar_id" name="seminar_id" placeholder="Enter Seminar ID" required>
                        </div>
                        <div class="form-group">
                            <label for="periodical_id">期刊ID</label>
                            <input type="text" class="form-control" id="periodical_id" name="periodical_id" placeholder="Enter Periodical ID" required>
                        </div>
                        <button type="submit" name="submit_thesis" class="btn btn-primary">Add Thesis</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>作者</th>
                                <th>論文名稱</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            $sql = "SELECT * FROM Thesis WHERE Professor_ID = 1";
                            $result = $conn->query($sql);

                            if ($result->num_rows > 0) {
                                while ($row = $result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Author"]."</td>";
                                    echo "<td>".$row["Thesis_Name"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["Thesis_ID"]."&type=thesis' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='3'>No theses found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- Industry-Academia Cooperation Section -->
    <div class="row justify-content-center mt-5">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    產學合作
                </div>
                <div class="card-body">
                    <form action="home_backend.php" method="post">
                        <div class="form-group">
                            <label for="role_assumed">擔任角色</label>
                            <input type="text" class="form-control" id="role_assumed" name="role_assumed" placeholder="Enter role assumed" required>
                        </div>
                        <div class="form-group">
                            <label for="project_name">專案名稱</label>
                            <input type="text" class="form-control" id="project_name" name="project_name" placeholder="Enter project name" required>
                        </div>
                        <div class="form-group">
                            <label for="collaboration_date">合作日期</label>
                            <input type="date" class="form-control" id="collaboration_date" name="collaboration_date" required>
                        </div>
                        <button type="submit" name="submit_industry_academia" class="btn btn-primary">Add Industry-Academia Cooperation</button>
                    </form>
                    <hr>
                    <h5>目前資料</h5>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>擔任角色</th>
                                <th>專案名稱</th>
                                <th>合作日期</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <?php
                            $sql = "SELECT * FROM Industry_Academia_Cooperation WHERE Professor_ID = 1";
                            $result = $conn->query($sql);

                            if ($result->num_rows > 0) {
                                while ($row = $result->fetch_assoc()) {
                                    echo "<tr>";
                                    echo "<td>".$row["Role_Assumed"]."</td>";
                                    echo "<td>".$row["Project_Name"]."</td>";
                                    echo "<td>".$row["Collaboration_Date"]."</td>";
                                    echo "<td><a href='home_deletion.php?id=".$row["Industry_Award_ID"]."&type=industry_academia' class='btn btn-danger btn-sm'>Delete</a></td>";
                                    echo "</tr>";
                                }
                            } else {
                                echo "<tr><td colspan='4'>No industry-academia cooperation found.</td></tr>";
                            }
                            ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <!-- Seminar Section -->
    <div class="row justify-content-center mt-5">
    <div class="col-md-8">
        <div class="card">
            <div class="card-header">
                會議論文
            </div>
            <div class="card-body">
                <form action="home_backend.php" method="post">
                    <div class="form-group">
                        <label for="author">作者</label>
                        <input type="text" class="form-control" id="author" name="author" placeholder="Enter author" required>
                    </div>
                    <div class="form-group">
                        <label for="thesis_name">論文名稱</label>
                        <input type="text" class="form-control" id="thesis_name" name="thesis_name" placeholder="Enter thesis name" required>
                    </div>
                    <button type="submit" name="submit_thesis" class="btn btn-primary">Add Thesis</button>
                </form>
                <hr>
                <h5>目前資料</h5>
                <table class="table">
                    <thead>
                        <tr>
                            <th>作者</th>
                            <th>論文名稱</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        <?php
                        $sql = "SELECT * FROM Thesis WHERE Professor_ID = 1";
                        $result = $conn->query($sql);

                        if ($result->num_rows > 0) {
                            while ($row = $result->fetch_assoc()) {
                                echo "<tr>";
                                echo "<td>".$row["Author"]."</td>";
                                echo "<td>".$row["Thesis_Name"]."</td>";
                                echo "<td><a href='home_deletion.php?id=".$row["Thesis_ID"]."&type=thesis' class='btn btn-danger btn-sm'>Delete</a></td>";
                                echo "</tr>";
                            }
                        } else {
                            echo "<tr><td colspan='3'>No theses found.</td></tr>";
                        }
                        ?>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>


<script>
function editField(fieldName) {
    var field = document.getElementById(fieldName);
    if (field.readOnly) {
        field.readOnly = false;
    } else {
        field.readOnly = true;
    }
}
</script>

</body>
</html>
