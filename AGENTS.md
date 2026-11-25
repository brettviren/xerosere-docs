# For LLM sessions

Before writing or editing any page here or in a package's `docs/`:

1. Run `xdoc guidelines PATH` and follow what it prints.  Guidelines are
   layered: `docs/GUIDELINES.md` applies to everything, and each
   `GUIDELINES.md` further down adds rules for its subtree.
2. Read `docs/design/documentation-system.md` for the mechanisms (front
   matter, `tracks`, snippets, links).
3. After editing: `xdoc sync`, then `xdoc check`.  Run `xdoc stamp PAGE` only
   after comparing the page with the code diff (`xdoc status --diff`).

A rule you find missing or wrong belongs in the nearest `GUIDELINES.md`, not
in a one-off choice on a page.  Propose the change to the human.
