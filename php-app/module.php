<?php
require 'config/database.php';
require 'includes/auth.php';
requireLogin();
$moduleId = (int)($_GET['id'] ?? 0);
$stmt = $pdo->prepare('SELECT id, title, description FROM modules WHERE id = ?');
$stmt->execute([$moduleId]);
$module = $stmt->fetch();

$stmt = $pdo->prepare('SELECT id, title, content FROM lessons WHERE module_id = ? ORDER BY id');
$stmt->execute([$moduleId]);
$lessons = $stmt->fetchAll();

$pageTitle = $module['title'] ?? 'Module';
include 'includes/header.php';
?>
<h1><?= htmlspecialchars($module['title'] ?? 'Module not found') ?></h1>
<p><?= htmlspecialchars($module['description'] ?? '') ?></p>
<?php foreach ($lessons as $lesson): ?>
    <article>
        <h2><?= htmlspecialchars($lesson['title']) ?></h2>
        <div><?= nl2br(htmlspecialchars($lesson['content'])) ?></div>
    </article>
<?php endforeach; ?>
<?php include 'includes/footer.php'; ?>
