"""The one way the hub writes a JSON file to disk (profiles, the profile index, audio and display preferences).

A temp file is written first and then renamed over the real one, so a crash or a full disk in the middle of a
write leaves the previous file whole instead of half a file. Errors are raised (OSError): each caller decides
how to report a failed save (a console line, a log warning) and what to return.
"""
import json
import os
import tempfile
from uuid import uuid4


def write_json_atomic(path, data, indent=None, make_dirs=False):
    """Write `data` as JSON to `path` via a sibling temporary file and atomic rename. `make_dirs` creates the folder
    first. Raises OSError when the disk refuses."""
    if make_dirs:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    directory = os.path.dirname(path) or "."
    stream = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=directory, prefix=".save-", delete=False,
    )
    temporary = stream.name
    try:
        with stream:
            json.dump(data, stream, indent=indent)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def archive_corrupt_save(path):
    """Keep each unreadable save under a distinct name in the same directory."""
    backup = f"{path}.corrupt"
    if os.path.lexists(backup):
        backup = f"{backup}.{uuid4().hex}"
    os.replace(path, backup)
