"""
Script Name: Copy Name to Clipboard
Written by: Kieran Hanrahan

Script Version: 3.3.0
Flame Version: 2025

URL: http://www.github.com/khanrahan/copy-name-to-clipboard

Creation Date: 10.12.23
Update Date: 12.21.26

Description:

    Copy names of selected items to clipboard.

Menus:

    Right-click selected items on the Desktop -> Copy... -> Name to Clipboard
    Right-click selected items in the Media Hub -> Copy... -> Name to Clipboard
    Right-click selected items in the Media Panel -> Copy... -> Name to
    Clipboard
    Right-click selected items in the Timeline -> Copy... -> Name to Clipboard

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy this file to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy this file to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""  # noqa: D205, D212, D415

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Any

import flame
from PySide6 import QtWidgets

if TYPE_CHECKING:
    from collections.abc import Callable, Sized

TITLE = 'Copy Name to Clipboard'
VERSION_INFO = (3, 3, 0)
VERSION = '.'.join(str(num) for num in VERSION_INFO)
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'
MENU_NAME = 'Copy...'
ACTION_NAME = 'Name to Clipboard'

MEDIA_HUB_OBJECTS = (
    flame.PyMediaHubFilesEntry,
    flame.PyMediaHubFilesFolder,
)

MEDIA_PANEL_OBJECTS = (
    flame.PyClip,
    flame.PyDesktop,
    flame.PyFolder,
    flame.PyLibrary,
    flame.PyReel,
    flame.PyReelGroup,
    flame.PyWorkspace,
)

TIMELINE_OBJECTS = (
    flame.PyClip,
    flame.PySegment,
    flame.PyTransition,
)


def _message(string: str) -> None:
    """Print message to shell window and append global MESSAGE_PREFIX."""
    print(' '.join([MESSAGE_PREFIX, string]))


def _warning(string: str) -> None:
    """Print a message to the shell window and show it in a warning dialog.

    Args:
        string: The message to print and show.
    """
    _message(string)
    flame.messages.show_in_dialog(
        title=TITLE, message=string, type='warning', buttons=['Ok'])


def copy_to_clipboard(text: str) -> None:
    """Put text on the system clipboard, replacing what was there.

    Args:
        text: The text to copy.
    """
    QtWidgets.QApplication.clipboard().setText(text)


def plural_s(item: Sized) -> str:
    """Get an 's' if the item does not have exactly one element.

    Used to add a trailing s to a name in an fstring if it should be plural.
    Zero or multiple will return a trailing s.

    Args:
        item: Anything with a length.

    Returns:
        An empty string if the length is 1, otherwise 's'.
    """
    return '' if len(item) == 1 else 's'


def get_names_media_hub(selection: list[Any]) -> list[str]:
    """Get the name of each selected Media Hub item.

    Args:
        selection: The selected `PyMediaHubFilesEntry` and
            `PyMediaHubFilesFolder` objects.

    Returns:
        The last part of each item's path, in selection order.  Empty names
        are skipped.
    """
    return [
        name for item in selection
        if (name := os.path.basename(os.path.normpath(item.path)))
    ]


def get_names_media_panel(selection: list[Any]) -> list[str]:
    """Get the name of each selected Media Panel object.

    Args:
        selection: The selected Media Panel or Desktop objects.

    Returns:
        The names, in selection order.  Empty names are skipped.
    """
    return [name for item in selection if (name := item.name.get_value())]


def get_names_timeline(selection: list[Any]) -> list[str]:
    """Get the name of each selected Timeline object.

    Skip PyTransitions that might be included in the selection due to a range
    of segments selection performed using shift + click.

    Args:
        selection: The selected `PyClip`, `PySegment` and `PyTransition`
            objects.

    Returns:
        The names, in selection order.  Empty names, such as those of gaps, are
        skipped.
    """
    return [
        name for item in selection
        if not isinstance(item, flame.PyTransition)
        and (name := item.name.get_value())
    ]


def _copy_names(
        selection: list[Any], get_names: Callable[[list[Any]], list[str]]) -> None:
    """Copy the names of the selection to the system clipboard.

    Each name is copied once, even if it is in the selection more than once.
    If no names are found, the clipboard is left as it was and a
    warning is shown.

    Args:
        selection: The selected objects.
        get_names: Takes the selection and returns the names to copy.
    """
    _message(TITLE_VERSION)
    _message(f'Script called from {__file__}')
    names = list(dict.fromkeys(get_names(selection)))
    if names:
        copy_to_clipboard('\n'.join(names))
        _message(f'Sent {len(names)} name{plural_s(names)} to the clipboard.')
    else:
        _warning('No names found.  Clipboard left as it was.')
    _message('Done!')


def copy_names_media_hub(selection: list[Any]) -> None:
    """Copy the names of the selected Media Hub items to the clipboard."""
    _copy_names(selection, get_names_media_hub)


def copy_names_media_panel(selection: list[Any]) -> None:
    """Copy the names of the selected Media Panel objects to the clipboard."""
    _copy_names(selection, get_names_media_panel)


def copy_names_timeline(selection: list[Any]) -> None:
    """Copy the names of the selected Timeline objects to the clipboard."""
    _copy_names(selection, get_names_timeline)


def scope_selection_media_hub(selection: list[Any]) -> bool:
    """Determine if the selection only contains supported Media Hub objects.

    Right-clicking empty space in the Media Hub passes an empty selection, so
    check there is something selected first.
    """
    return bool(selection) and all(
        isinstance(item, MEDIA_HUB_OBJECTS) for item in selection)


def scope_selection_media_panel(selection: list[Any]) -> bool:
    """Determine if the selection only has supported Media Panel objects."""
    return all(isinstance(item, MEDIA_PANEL_OBJECTS) for item in selection)


def scope_selection_timeline(selection: list[Any]) -> bool:
    """Determine if the selection only contains supported Timeline objects.

    PyTransitions are included to allow artists to range select segments using
    shift + click.  Shift + click selections will include PyTransitions.  This
    is more convenient than ctrl + click multiple selections to exclude
    PyTransitions.  At least one other object must be selected, because
    PyTransitions themselves are not copied.
    """
    return (
        all(isinstance(item, TIMELINE_OBJECTS) for item in selection)
        and not all(isinstance(item, flame.PyTransition) for item in selection)
    )


def get_mediahub_files_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to the Media Hub."""
    action = {
        'name': ACTION_NAME,
        'isVisible': scope_selection_media_hub,
        'execute': copy_names_media_hub,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': MENU_NAME, 'actions': [action]}
    return [menu]


def get_media_panel_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to the Media Panel or Desktop."""
    action = {
        'name': ACTION_NAME,
        'isVisible': scope_selection_media_panel,
        'execute': copy_names_media_panel,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': MENU_NAME, 'actions': [action]}
    return [menu]


def get_timeline_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to the Timeline."""
    action = {
        'name': ACTION_NAME,
        'isVisible': scope_selection_timeline,
        'execute': copy_names_timeline,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': MENU_NAME, 'actions': [action]}
    return [menu]
