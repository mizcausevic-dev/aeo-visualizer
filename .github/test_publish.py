"""Exercise the production writer on Linux with an isolated fake home."""
import hashlib
import io
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

from promote import ALLOWED, SITE, install


def sha(data):
    return hashlib.sha256(data).hexdigest()


def publish(old, new, body, name="llms.txt", restore=False):
    with patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(body))):
        install(SITE, ALLOWED, name, old, new, restore)


def refuse(*args):
    try:
        publish(*args)
    except ValueError:
        return
    raise AssertionError("Expected a refused write")


with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"HOME": home}):
    assert Path.home() == Path(home) and __debug__
    site = Path(home) / "domains/kineticgain.com/public_html" / SITE
    site.mkdir(parents=True)
    target = site / "llms.txt"
    old, new = sha(b"first"), sha(b"second")
    publish("missing", old, b"first")
    refuse(new, sha(b"other"), b"other")
    refuse(old, new, b"corrupt")
    refuse("missing", new, b"second", ".htaccess")
    refuse("missing", new, b"second", "../index.html")
    (site / "index.html").symlink_to(target)
    refuse(old, new, b"second", "index.html")
    assert target.read_bytes() == b"first"
    publish(old, new, b"second")
    publish(old, new, b"second")
    assert target.read_bytes() == b"second"
    publish(new, old, b"", restore=True)
    assert target.read_bytes() == b"first"
    print("Scoped upload, refusal, idempotency and restoration passed")
