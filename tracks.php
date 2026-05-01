<?php require_once __DIR__.'/includes/functions.php'; $title='Tracks'; $tracks=all_tracks(); include __DIR__.'/includes/header.php'; ?>
<h1>All Tracks</h1><ul><?php foreach($tracks as $t): ?><li><a href="/track.php?id=<?= (int)$t['id'] ?>"><?= htmlspecialchars($t['name']) ?></a></li><?php endforeach; ?></ul>
<?php include __DIR__.'/includes/footer.php'; ?>
