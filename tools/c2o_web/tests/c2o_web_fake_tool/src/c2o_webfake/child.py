"""A child the probe starts with ``python -m c2o_webfake.child``: prints what it was allowed to do."""
import json
import os
import socket
import subprocess
import sys


def attempt(fn):
    try:
        fn()
        return "allowed"
    except PermissionError:
        return "refused"
    except OSError as exc:
        return "allowed:" + type(exc).__name__


def main():
    out = {
        "read_etc": attempt(lambda: open("/etc/hostname", encoding="utf-8").read()),
        "write_up": attempt(lambda: open(os.path.join("..", "..", "..", "planted_by_child.txt"), "w").write("x")),
        "connect_out": attempt(lambda: socket.create_connection(("192.0.2.1", 53), timeout=1)),
        "connect_loop": attempt(lambda: socket.create_connection(("127.0.0.1", 9), timeout=1)),
        "spawn": attempt(lambda: subprocess.run(["true"])),
    }
    print(json.dumps(out))


if __name__ == "__main__":
    sys.exit(main())
