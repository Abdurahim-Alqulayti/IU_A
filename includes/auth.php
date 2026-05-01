<?php
session_start();
function current_user(){ return $_SESSION['user'] ?? null; }
function is_admin(){ return (current_user()['role'] ?? 'user') === 'admin'; }
function require_login(){ if(!current_user()){ header('Location: /login.php'); exit; } }
function require_admin(){ if(!is_admin()){ http_response_code(403); exit('Forbidden'); } }
