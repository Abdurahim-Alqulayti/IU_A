<?php
require 'config/database.php';
$pageTitle = 'Tracks';
$tracks = $pdo->query('SELECT id, name, description FROM tracks ORDER BY name')->fetchAll();
include 'includes/header.php';
?>
<h1>All Tracks</h1>
<?php foreach ($tracks as $track): ?>
    <article>
        <h2><a href="track.php?id=<?= (int)$track['id'] ?>"><?= htmlspecialchars($track['name']) ?></a></h2>
        <p><?= htmlspecialchars($track['description']) ?></p>
    </article>
<?php endforeach; ?>
<?php include 'includes/footer.php'; ?>
