# Draft skills

Packages under `drafts/<category>/<id>/` are registered with draft status. They are excluded from normal routing, bulk packaging, packs and releases.

To inspect or stage one named draft, use `python3 scripts/package_skill.py --skill <id> --include-drafts --output-dir <external-directory>`. A draft package carries an explicit manifest marker; it is not an approved active skill. Native installation is separate and requires user approval of the exact draft diff.

For local promotion, review `python3 scripts/promote_draft.py --id <id> --pack <name> --dry-run` before applying. Promotion only changes the checkout and does not publish, install or push.
