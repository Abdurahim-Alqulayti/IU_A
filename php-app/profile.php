<?php
require 'includes/auth.php';
requireLogin();
$pageTitle = 'Profile';
include 'includes/header.php';
?>
<h1>Profile</h1>
<p>Name: <?= htmlspecialchars($_SESSION['user']['name']) ?></p>
<p>Email: <?= htmlspecialchars($_SESSION['user']['email']) ?></p>
<p>Role: <?= htmlspecialchars($_SESSION['user']['role']) ?></p>
<?php include 'includes/footer.php'; ?>
