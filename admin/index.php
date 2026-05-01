<?php require_once __DIR__.'/../includes/auth.php'; require_login(); require_admin(); $title='Admin Dashboard'; include __DIR__.'/../includes/header.php'; ?>
<h1>Admin</h1><ul><li><a href="/admin/tracks.php">Tracks</a></li><li><a href="/admin/modules.php">Modules</a></li><li><a href="/admin/lessons.php">Lessons</a></li><li><a href="/admin/articles.php">Articles</a></li></ul>
<?php include __DIR__.'/../includes/footer.php'; ?>
