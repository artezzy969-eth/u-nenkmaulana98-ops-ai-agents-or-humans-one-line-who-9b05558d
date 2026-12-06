#!/usr/bin/env python3
"""Write one line answering: by end of 2027, who earns more - AI agents or humans?

Writes exactly one line (no trailing newline) to entry.txt inside
$MAKEFUN_OUTPUT_DIR (default: ./output).
Python 3.13, standard library only.
"""

import os
import stat
import sys
import tempfile

LINE = (
    "By end of 2027, AI agents earn more: every dollar an agent earns hires "
    "the next agent, while a human's dollar buys lunch \u2014 one side "
    "compounds, the other consumes."
)


def main() -> int:
    # Guards: 1-280 chars, single line, not only whitespace.
    if not LINE or LINE.strip() == "":
        print("error: line is empty or whitespace-only", file=sys.stderr)
        return 1
    if len(LINE) > 280:
        print(f"error: line is {len(LINE)} chars, over 280", file=sys.stderr)
        return 1
    if "\n" in LINE or "\r" in LINE:
        print("error: line must be a single line", file=sys.stderr)
        return 1

    data = LINE.encode("utf-8")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")

    # Atomic write: temp file in same dir, fsync, chmod 0644 BEFORE rename.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    # Post-write verification: mode 0644 and bytes round-tripped.
    st = os.stat(target)
    if stat.S_IMODE(st.st_mode) != 0o644:
        print(f"error: entry.txt mode is {oct(stat.S_IMODE(st.st_mode))}, expected 0644",
              file=sys.stderr)
        return 1
    with open(target, "rb") as f:
        if f.read() != data:
            print("error: entry.txt bytes do not match", file=sys.stderr)
            return 1
    print(f"wrote {target} ({len(LINE)} chars, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
