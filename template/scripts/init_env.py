"""Create .env and fill in its generated values. Run by `task init`.

A missing or empty .env is copied from .env.default. A "<your home>" placeholder is
replaced with the home directory of the current user. In a Reflex project,
REFLEX_SECRET_KEY and the database encryption key are written once: a key that is already set is never replaced, so
browser sessions survive restarts and encrypted columns stay readable.

The script is only needed once, so it deletes itself after it succeeded.
"""

import base64
import re
import secrets
from pathlib import Path

KEY = "REFLEX_SECRET_KEY"
FERNET_PLACEHOLDER = "<your fernet encryption key here>"
# A set value, as opposed to an empty one that is only followed by a comment.
IS_SET = re.compile(rf"^[ \t]*(?:export[ \t]+)?{KEY}[ \t]*=[ \t]*[^ \t\r\n#]", re.M)
# The placeholder line: empty, commented out or not.
PLACEHOLDER = re.compile(rf"^[ \t]*#?[ \t]*{KEY}[ \t]*=.*$", re.M)


def with_secret_key(text: str, key: str) -> str:
    """Return the .env content with a key, unchanged when one is already set."""
    if IS_SET.search(text):
        return text
    line = f"{KEY}={key}"
    text, found = PLACEHOLDER.subn(line, text, count=1)
    if found:
        return text
    separator = "" if not text or text.endswith("\n") else "\n"
    return f"{text}{separator}{line}\n"


def fernet_key() -> str:
    """Return a key in the format of cryptography's Fernet.generate_key()."""
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    env, default = root / ".env", root / ".env.default"
    # Docker leaves an empty .env when the dev container was started first.
    exists = env.exists() and bool(env.read_text(encoding="utf-8").strip())
    source = env if exists else default
    text = source.read_text(encoding="utf-8") if source.exists() else ""
    updated = text.replace("<your home>", Path.home().as_posix())
    updated = updated.replace(FERNET_PLACEHOLDER, fernet_key())
    # Only the .env.default of a Reflex project lists the key.
    if default.exists() and KEY in default.read_text(encoding="utf-8"):
        updated = with_secret_key(updated, secrets.token_urlsafe(48))
    if not exists or updated != text:
        env.touch(mode=0o600)
        env.write_text(updated, encoding="utf-8")
        print(f"{'Updated' if exists else 'Created'} .env")
    Path(__file__).unlink()


if __name__ == "__main__":
    main()
