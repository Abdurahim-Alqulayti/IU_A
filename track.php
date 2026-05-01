<?php require_once __DIR__.'/includes/functions.php'; $id=(int)($_GET['id']??0); $title='Track'; $modules=modules_by_track($id); include __DIR__.'/includes/header.php'; ?>
<h1>Modules</h1><ul><?php foreach($modules as $m): ?><li><a href="/module.php?id=<?= (int)$m['id'] ?>"><?= htmlspecialchars($m['title']) ?></a></li><?php endforeach; ?></ul>
<?php include __DIR__.'/includes/footer.php'; ?>
