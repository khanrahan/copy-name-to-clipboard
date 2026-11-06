"""
Script Name: Copy Name to Clipboard
Written by: Kieran Hanrahan

Script Version: 3.2.0
Flame Version: 2025

URL: http://www.github.com/khanrahan/copy-name-to-clipboard

Creation Date: 10.12.23
Update Date: 11.19.25

Description:

    Copy names of selected items to clipboard.

Menus:

    Right-click selected items on the Desktop -> Copy... -> Name to Clipboard
    Right-click selected items in the Media Hub -> Copy... -> Name to Clipboard
    Right-click selected items in the Media Panel -> Copy... -> Name to Clipboard
    Right-click selected items in the Timeline -> Copy... -> Name to Clipboard

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy this file to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy this file to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""

import os

import flame
from PySide6 import QtWidgets

TITLE = 'Copy Name to Clipboard'
VERSION_INFO = (3, 2, 0)
VERSION = '.'.join(str(num) for num in VERSION_INFO)
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'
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


def _message(string):
    """Print message to shell window and append global MESSAGE_PREFIX."""
    print(' '.join([MESSAGE_PREFIX, string]))


def copy_to_clipboard(text):
    """Self explanitory.  Only takes a string."""
    QtWidgets.QApplication.clipboard().setText(text)


def plural_s(item):
    """Examine an item's length and return an 's' if necessary.

    Used to add a trailing s to a name in an fstring if it should be plural.  Zero or
    multiple will return a trailing s.

    https://stackoverflow.com/questions/21872366/plural-string-formatting
    """
    return '' if len(item) == 1 else 's'


def get_names_media_hub(selection):
    """Get the name of each selected Media Hub item."""
    return [os.path.basename(os.path.normpath(item.path)) for item in selection]


def get_names_media_panel(selection):
    """Get the name of each selected Media Panel object."""
    return [item.name.get_value() for item in selection]


def get_names_timeline(selection):
    """Get the name of each selected Timeline object, skipping PyTransitions."""
    return [
        item.name.get_value()
        for item in selection
        if not isinstance(item, flame.PyTransition)
    ]


def _copy_names(selection, get_names):
    """Copy the names of the selection to the clipboard, each name only once."""
    _message(TITLE_VERSION)
    _message(f'Script called from {__file__}')
    names = list(dict.fromkeys(get_names(selection)))
    copy_to_clipboard('\n'.join(names))
    _message(f'Sent {len(names)} name{plural_s(names)} to the clipboard.')
    _message('Done!')


def copy_names_media_hub(selection):
    """The main function for Media Hub selections."""
    _copy_names(selection, get_names_media_hub)


def copy_names_media_panel(selection):
    """The main function for Media Panel selections."""
    _copy_names(selection, get_names_media_panel)


def copy_names_timeline(selection):
    """The main function for Timeline selections."""
    _copy_names(selection, get_names_timeline)


def scope_selection_media_hub(selection):
    """Filter out only supported Media Hub exobjects."""
    return all(isinstance(item, MEDIA_HUB_OBJECTS) for item in selection)


def scope_selection_media_panel(selection):
    """Filter out only supported Media Panel objects."""
    return all(isinstance(item, MEDIA_PANEL_OBJECTS) for item in selection)


def scope_selection_timeline(selection):
    """Filter out only supported Timeline objects.

    PyTransitions are included to allow artists to range select segments using shift +
    click.  Shift + click selections will include PyTransitions.  This is more
    convenient than ctrl + click multiple selections to exclude PyTransitions.
    """
    return all(isinstance(item, TIMELINE_OBJECTS) for item in selection)


def get_mediahub_files_custom_ui_actions():
    """Python hook to add custom right click menu item to Media Hub."""
    menu_name = 'Copy...'
    action = {
        'name': 'Name to Clipboard',
        'isVisible': scope_selection_media_hub,
        'execute': copy_names_media_hub,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]


def get_media_panel_custom_ui_actions():
    """Python hook to add custom right click menu item to Media Panel or Desktop."""
    menu_name = 'Copy...'
    action = {
        'name': 'Name to Clipboard',
        'isVisible': scope_selection_media_panel,
        'execute': copy_names_media_panel,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]


def get_timeline_custom_ui_actions():
    """Python hook to add custom right click menu item to Timeline."""
    menu_name = 'Copy...'
    action = {
        'name': 'Name to Clipboard',
        'isVisible': scope_selection_timeline,
        'execute': copy_names_timeline,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]
