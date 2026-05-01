<?php
require 'config/database.php';
require 'includes/auth.php';
requireLogin();
$userId = $_SESSION['user']['id'];
$stmt = $pdo->prepare('SELECT m.title, p.completion_percentage FROM progress p JOIN modules m ON p.module_id = m.id WHERE p.user_id = ? ORDER BY m.title');
$stmt->execute([$userId]);
$progressRows = $stmt->fetchAll();
$pageTitle = 'Dashboard';
include 'includes/header.php';
?>
<h1>Your Progress</h1>
<?php foreach ($progressRows as $row): ?>
    <p><?= htmlspecialchars($row['title']) ?> - <?= (int)$row['completion_percentage'] ?>%</p>
<?php endforeach; ?>
<?php include 'includes/footer.php'; ?>
