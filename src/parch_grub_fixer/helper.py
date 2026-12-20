"""Privileged worker entry point used by the GTK frontend through pkexec.

The helper exposes a deliberately small JSON interface. It never accepts
arbitrary commands or shell fragments from the unprivileged frontend.
"""

import json
import os
import stat
import sys
from contextlib import redirect_stdout, redirect_stderr

from .actions import ACTION_BOTH, ACTION_REPAIR, ACTION_UPGRADE, run_workflow
from .system import detect_parch
from .utils import check_root

ACTIONS = {
    "upgrade": ACTION_UPGRADE,
    "repair": ACTION_REPAIR,
    "both": ACTION_BOTH,
}


def _emit(payload, exit_code=0):
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return exit_code


def _validate_device(device):
    if not isinstance(device, str) or not device.startswith("/dev/"):
        raise ValueError("Invalid target device.")
    resolved = os.path.realpath(device)
    if not resolved.startswith("/dev/") or not stat.S_ISBLK(os.stat(resolved).st_mode):
        raise ValueError("The selected target is not a block device.")
    return resolved


def main(argv=None):
    import argparse

    parser = argparse.ArgumentParser(prog="parch-grub-fixer-helper")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("scan", help="Scan disks for Parch installations")

    run_parser = subparsers.add_parser("run", help="Run an operation on an installation")
    run_parser.add_argument("--device", required=True)
    run_parser.add_argument("--fstype", required=True)
    run_parser.add_argument("--action", choices=tuple(ACTIONS), required=True)

    args = parser.parse_args(argv)
    if os.geteuid() != 0:
        return _emit({"ok": False, "error": "The privileged helper must run as root."}, 1)

    try:
        # Keep the stdout channel machine-readable. Existing Rich output and
        # subprocess output remain visible to the caller on stderr.
        with redirect_stdout(sys.stderr), redirect_stderr(sys.stderr):
            if args.command == "scan":
                systems = detect_parch()
                result = [
                    {"device": item["device"], "fstype": item["fstype"]}
                    for item in systems
                ]
            else:
                device = _validate_device(args.device)
                if args.fstype not in {"ext2", "ext3", "ext4", "btrfs", "xfs", "f2fs"}:
                    raise ValueError("Unsupported filesystem type.")
                run_workflow(
                    {"device": device, "fstype": args.fstype},
                    ACTIONS[args.action],
                )
                result = {"device": device, "action": args.action}

        return _emit({"ok": True, "result": result})
    except Exception as exc:
        return _emit({"ok": False, "error": str(exc)}, 1)


if __name__ == "__main__":
    raise SystemExit(main())
