<?php
require '../includes/auth.php';
requireAdmin();
$pageTitle = 'Admin Dashboard';
include '../includes/header.php';
?>
<h1>Admin Dashboard</h1>
<ul>
    <li><a href="tracks.php">Manage Tracks</a></li>
    <li><a href="modules.php">Manage Modules</a></li>
    <li><a href="lessons.php">Manage Lessons</a></li>
    <li><a href="articles.php">Manage Articles</a></li>
</ul>
<?php include '../includes/footer.php'; ?>
