<?php if (session_status() === PHP_SESSION_NONE) { session_start(); } ?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><?= htmlspecialchars($pageTitle ?? 'Learning Platform') ?></title>
    <link rel="stylesheet" href="/php-app/public/assets/css/styles.css">
</head>
<body>
<header>
    <nav>
        <a href="index.php">Home</a>
        <a href="tracks.php">Tracks</a>
        <a href="dashboard.php">Dashboard</a>
        <a href="profile.php">Profile</a>
        <?php if (!empty($_SESSION['user']) && $_SESSION['user']['role'] === 'admin'): ?>
            <a href="admin/index.php">Admin</a>
        <?php endif; ?>
        <?php if (!empty($_SESSION['user'])): ?>
            <a href="logout.php">Logout</a>
        <?php else: ?>
            <a href="login.php">Login</a>
            <a href="signup.php">Sign Up</a>
        <?php endif; ?>
    </nav>
</header>
<main>
