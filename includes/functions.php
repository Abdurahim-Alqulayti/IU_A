<?php
require_once __DIR__ . '/db.php';
function all_tracks(){ return db()->query('SELECT id,name,description FROM tracks ORDER BY name')->fetchAll(); }
function modules_by_track($trackId){ $s=db()->prepare('SELECT id,title,description,`order` FROM modules WHERE track_id=? ORDER BY `order`'); $s->execute([$trackId]); return $s->fetchAll(); }
function lessons_by_module($moduleId){ $s=db()->prepare('SELECT id,title,content FROM lessons WHERE module_id=? ORDER BY id'); $s->execute([$moduleId]); return $s->fetchAll(); }
