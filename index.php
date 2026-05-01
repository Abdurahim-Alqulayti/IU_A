<?php require_once __DIR__.'/includes/functions.php'; $title='Home'; $tracks=array_slice(all_tracks(),0,6); include __DIR__.'/includes/header.php'; ?>
<h1>Featured Tracks</h1><ul><?php foreach($tracks as $t): ?><li><a href="/track.php?id=<?= (int)$t['id'] ?>"><?= htmlspecialchars($t['name']) ?></a></li><?php endforeach; ?></ul>
<?php include __DIR__.'/includes/footer.php'; ?>
