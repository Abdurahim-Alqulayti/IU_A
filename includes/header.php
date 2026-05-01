<?php $cfg = require __DIR__ . '/../config/config.php'; ?>
<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title><?= htmlspecialchars($title ?? $cfg['app_name']) ?></title><link rel="stylesheet" href="/assets/css/style.css"></head><body>
<nav><a href="/index.php">Home</a> <a href="/tracks.php">Tracks</a> <a href="/dashboard.php">Dashboard</a> <a href="/profile.php">Profile</a> <a href="/admin/index.php">Admin</a></nav><main>
