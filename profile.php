<?php require_once __DIR__.'/includes/auth.php'; require_login(); $title='Profile'; include __DIR__.'/includes/header.php'; ?>
<h1>Profile</h1><p>Name: <?= htmlspecialchars(current_user()['name'] ?? '') ?></p>
<?php include __DIR__.'/includes/footer.php'; ?>
