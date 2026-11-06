# TODO

## Menu check

- `scope_selection_media_hub` and `scope_selection_media_panel` use `all()`, which is
  true for an empty selection, so the menu item may appear with nothing selected, and
  would then do nothing. In `set-in-out-marks`, right-clicking empty space in the Media
  Panel did this. Test it here in Flame. If it happens, change the checks to
  `bool(selection) and all(...)`.
