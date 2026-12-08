# sim-pulseox

Read [NOTES.md](NOTES.md) first: conventions, decisions, verified facts with sources, open questions
and the search recipes (aliexpress.ru prices, 3D-model sites). Keep it current: add each decision,
verified fact or new unknown there in the same PR as the change.

- Docs are in Russian; every part, price and claim carries a source link.
- Board x display combinations are variants in `hardware/model.py` (`VARIANTS`); add new ones, never
  overwrite another variant's renders. Keep `enclosure.scad` in sync.
- Check: `uv run --no-project --with manifold3d --with matplotlib --with numpy python hardware/model.py check render`
- Commits as `Denis Iusupov <yusdyr@gmail.com>`; branch + PR, merge with `gh pr merge --rebase --delete-branch`.
