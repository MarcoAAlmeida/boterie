"""Reads and changes values in .env at the root of this repo (gitignored). For our scripts, not run by itself. Never print a value.

  env.get("NAME")          the environment's value, or the one in .env, or None
  env.need("NAME")         the same, but stops if it is missing
  env.put("NAME", value)   changes that line only, or adds it
"""
import os
import re
import sys
import time
from pathlib import Path

FILE = Path(os.environ.get("BOTERIE_ENV", Path(__file__).resolve().parents[2] / ".env"))  # another file only for tests


def get(name):
    text = FILE.read_text("utf-8") if FILE.is_file() else ""
    m = re.search(rf"(?m)^{name}=[\"']?([^\"'\s]+)", text)
    return os.environ.get(name) or (m and m[1]) or None


def need(name):
    return get(name) or sys.exit(f"{name} is missing (.env)")


def put(name, value):
    if not re.fullmatch(r"[^\s\"']+", value):
        raise ValueError(f"{name} can't be kept in .env: it has a space or a quote")
    text = FILE.read_bytes().decode("utf-8") if FILE.is_file() else ""
    line = f"{name}={value}"
    new, n = re.subn(rf"(?m)^{name}=[^\r\n]*", lambda _: line, text)
    if not n:
        end = "\r\n" if "\r\n" in text else "\n"
        new = text + ("" if not text or text.endswith("\n") else end) + line + end
    part = FILE.with_name(".env.new")  # never leave half a file; .gitignore has it
    part.write_bytes(new.encode("utf-8"))
    for tries in range(5):
        try:
            return part.replace(FILE)
        except PermissionError:  # another program is reading it
            if tries == 4:
                raise
            time.sleep(0.2)
