# Copy Name to Clipboard

Autodesk Flame 2025+ plugin (Python 3.11, PySide6). It copies the names of
the selected items in the Media Hub, Media Panel (and Desktop) and Timeline
to the clipboard, one per line, without repeats. It follows the conventions
of `../continue-folder/` (see the `flame-script-refactor` skill).

## Running things

- Tests: `.venv/bin/python -m pytest -q` (`python` is not on PATH).
- Lint: `ruff check .` (ruff is installed globally, not in `.venv`).
- `flame` and the bundled PySide6 only import inside Flame, so
  `copy_name_to_clipboard.py` cannot be imported or run here. There is no
  model module, so `tests/test_version.py` is the only test; say so when a
  change touches anything it doesn't cover.
- `TODO.md` lists open questions to test in Flame and possible bugs left as
  they were.

## Layout

`copy_name_to_clipboard.py` is a single file of module-level functions (no
class):

- The constants at the top: `TITLE`, `VERSION_INFO`, `MENU_NAME`,
  `ACTION_NAME` and the `MEDIA_HUB_OBJECTS`, `MEDIA_PANEL_OBJECTS` and
  `TIMELINE_OBJECTS` tuples.
- `get_names_media_hub`, `get_names_media_panel` and `get_names_timeline`
  return the names of a selection.
- `_copy_names` is the one function all three actions go through, and the
  only place repeated names are removed (`dict.fromkeys`).
- `copy_names_media_hub`, `copy_names_media_panel` and
  `copy_names_timeline` are thin wrappers, used as the menu `execute`
  values.
- `scope_selection_media_hub`, `scope_selection_media_panel` and
  `scope_selection_timeline` decide whether the menu item shows.
- The Flame menu hooks `get_mediahub_files_custom_ui_actions`,
  `get_media_panel_custom_ui_actions` and `get_timeline_custom_ui_actions`.

It has no window, so it copies nothing from pyflame-lib-knhn.

## Conventions

- Style is set in `pyproject.toml`: single quotes, Google docstrings, code
  lines <= 88, docstring lines <= 79.
- Use `media_hub` / `MEDIA_HUB` in names and `Media Hub` in prose. The hook
  name `get_mediahub_files_custom_ui_actions` is required by Flame, so it
  keeps its spelling.
- Timeline selections drop `PyTransition` when the names are read, but the
  scope check allows them so shift + click range selections work.

## Leave as is

- The `copy_name_to_clipboard.py` module docstring is a fixed Flame script
  header and fails D205/D212/D415 (silenced with `noqa`). Don't reformat it.
  `Written by:` is spelled that way on purpose; the Logik Portal looks for
  the exact text.
- The version appears in that header, in `VERSION_INFO` and in
  `pyproject.toml`. Bump all three together, along with `Update Date`.
  `tests/test_version.py` checks they match.
