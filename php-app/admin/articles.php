<?php
require '../config/database.php';
require '../includes/auth.php';
requireAdmin();

$table = 'articles';
$rows = $pdo->query("SELECT * FROM $table ORDER BY id DESC")->fetchAll();
$pageTitle = 'Admin - ' . ucfirst($table);
include '../includes/header.php';
?>
<h1>Manage <?= ucfirst('articles') ?></h1>
<table>
    <thead><tr><?php if (!empty($rows)): foreach (array_keys($rows[0]) as $col): ?><th><?= htmlspecialchars($col) ?></th><?php endforeach; endif; ?></tr></thead>
    <tbody>
    <?php foreach ($rows as $row): ?>
        <tr><?php foreach ($row as $val): ?><td><?= htmlspecialchars((string)$val) ?></td><?php endforeach; ?></tr>
    <?php endforeach; ?>
    </tbody>
</table>
<?php include '../includes/footer.php'; ?>
