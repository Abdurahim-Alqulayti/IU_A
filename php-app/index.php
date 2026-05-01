<?php
require 'config/database.php';
$pageTitle = 'Home';
$featuredTracks = $pdo->query('SELECT id, name, description FROM tracks LIMIT 4')->fetchAll();
$articles = $pdo->query('SELECT id, title, content FROM articles WHERE featured = 1 ORDER BY id DESC LIMIT 5')->fetchAll();
include 'includes/header.php';
?>
<h1>Featured Tracks</h1>
<?php foreach ($featuredTracks as $track): ?>
    <article>
        <h2><a href="track.php?id=<?= (int)$track['id'] ?>"><?= htmlspecialchars($track['name']) ?></a></h2>
        <p><?= htmlspecialchars($track['description']) ?></p>
    </article>
<?php endforeach; ?>

<h1>Featured Articles</h1>
<?php foreach ($articles as $article): ?>
    <article>
        <h2><?= htmlspecialchars($article['title']) ?></h2>
        <p><?= htmlspecialchars(mb_strimwidth(strip_tags($article['content']), 0, 220, '...')) ?></p>
    </article>
<?php endforeach; ?>
<?php include 'includes/footer.php'; ?>
