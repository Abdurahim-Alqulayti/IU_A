# PHP Learning Platform MVP

## Suggested structure
- `config/`: database and environment bootstrap
- `includes/`: shared auth, header/footer helpers
- `public/assets/`: CSS/JS only
- `admin/`: role-restricted administration section
- root `*.php`: user-facing pages

## Security best practices
1. Use PDO prepared statements (already used in dynamic queries).
2. Use `password_hash` and `password_verify` for credentials.
3. Escape output with `htmlspecialchars`.
4. Regenerate session IDs after login and use secure cookie flags in production.
5. Add CSRF tokens to all write forms before production deployment.

## Scalability notes
- The Track → Module → Lesson hierarchy is normalized and easy to extend with new domains.
- Add indexing on `modules.track_id`, `lessons.module_id`, `progress.user_id` for larger datasets.
- Move business logic into service classes as features grow.
