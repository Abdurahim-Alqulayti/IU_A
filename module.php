<?php require_once __DIR__.'/includes/functions.php'; $id=(int)($_GET['id']??0); $title='Module'; $lessons=lessons_by_module($id); include __DIR__.'/includes/header.php'; ?>
<h1>Lessons</h1><?php foreach($lessons as $l): ?><article><h3><?= htmlspecialchars($l['title']) ?></h3><div><?= nl2br(htmlspecialchars($l['content'])) ?></div></article><?php endforeach; ?>
<?php include __DIR__.'/includes/footer.php'; ?>
