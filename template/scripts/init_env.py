"""Create .env and give it a REFLEX_SECRET_KEY. Run by `task init`.

A missing .env is copied from .env.default. The key is written once: a key that is
already set is never replaced, so browser sessions survive restarts.

The script is only needed once, so it deletes itself after it succeeded.
"""

import re
import secrets
from pathlib import Path

KEY = "REFLEX_SECRET_KEY"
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


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    env, default = root / ".env", root / ".env.default"
    exists = env.exists()
    source = env if exists else default
    text = source.read_text(encoding="utf-8") if source.exists() else ""
    updated = with_secret_key(text, secrets.token_urlsafe(48))
    if not exists or updated != text:
        env.touch(mode=0o600)
        env.write_text(updated, encoding="utf-8")
        print(f"{'Updated' if exists else 'Created'} .env with a new {KEY}")
    Path(__file__).unlink()


if __name__ == "__main__":
    main()
