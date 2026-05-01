<?php
require 'config/database.php';
$trackId = (int)($_GET['id'] ?? 0);
$stmt = $pdo->prepare('SELECT id, name, description FROM tracks WHERE id = ?');
$stmt->execute([$trackId]);
$track = $stmt->fetch();

$stmt = $pdo->prepare('SELECT id, title, description, `order` FROM modules WHERE track_id = ? ORDER BY `order`');
$stmt->execute([$trackId]);
$modules = $stmt->fetchAll();

$pageTitle = $track['name'] ?? 'Track';
include 'includes/header.php';
?>
<h1><?= htmlspecialchars($track['name'] ?? 'Track not found') ?></h1>
<p><?= htmlspecialchars($track['description'] ?? '') ?></p>
<?php foreach ($modules as $module): ?>
    <article>
        <h2><a href="module.php?id=<?= (int)$module['id'] ?>"><?= htmlspecialchars($module['title']) ?></a></h2>
        <p><?= htmlspecialchars($module['description']) ?></p>
    </article>
<?php endforeach; ?>
<?php include 'includes/footer.php'; ?>
