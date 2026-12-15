#!/usr/bin/env python3
"""Exercise offline installation and rollback on inert copies in a new directory."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import stat

import patch_manifest as pm


@contextmanager
def locked(directory):
    pm.private_dir(directory)
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def initialize(directory, source):
    pm.private_dir(directory.parent)
    original = pm.read_regular(source)
    if len(original) != pm.SIZE or pm.digest(original) != pm.INPUT:
        raise ValueError('Unsupported baseline')
    directory.mkdir(mode=0o700)
    with locked(directory):
        pm.write_new(directory / 'baseline.copy', original)
        pm.write_new(directory / 'active.copy', original)
    pm.sync_dir(directory.parent)


def read_copy(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_uid != os.getuid() or info.st_mode & 0o177):
        raise ValueError('Unexpected permissions or link')
    return pm.read_regular(path)


def inspect_state(directory):
    baseline = read_copy(directory / 'baseline.copy')
    current = read_copy(directory / 'active.copy')
    if len(baseline) != pm.SIZE or pm.digest(baseline) != pm.INPUT:
        raise ValueError('Backup verification failed')
    if current == baseline:
        return baseline, 'baseline'
    if len(current) == pm.SIZE and pm.digest(current) == pm.OUTPUT:
        return baseline, 'modified'
    raise ValueError('Unrecognized state')


def simulate(directory, action, *, manifest=None, opt_in=False):
    with locked(directory):
        baseline, state = inspect_state(directory)
        if action == 'status':
            return state
        if action == 'activate':
            if opt_in is not True or state != 'baseline' or manifest is None:
                raise ValueError('Expected opt-in, manifest and baseline state')
            data = pm.apply(baseline, pm.load_profile(manifest))
            expected = 'modified'
        elif action == 'rollback':
            if state == 'baseline':
                return state
            # Recovery does not depend on the availability of the manifest.
            data = baseline
            expected = 'baseline'
        else:
            raise ValueError('Unknown action')
        pm.publish(directory / 'active.copy', data, replace_active=True)
        if inspect_state(directory)[1] != expected:
            raise ValueError('State verification failed')
        return expected


def main():
    parser = pm.SafeParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_subparsers(dest='action', required=True)
    for action in ('init', 'status', 'activate', 'rollback'):
        sub = modes.add_parser(action, allow_abbrev=False)
        sub.add_argument('directory', type=Path)
        if action == 'init':
            sub.add_argument('source', type=Path)
        if action == 'activate':
            sub.add_argument('manifest', type=Path)
            sub.add_argument('--opt-in', action='store_true', required=True,
                             help='Simulate activation. OTA security updates may be missed.')
    args = parser.parse_args()
    try:
        if args.action == 'init':
            initialize(args.directory, args.source)
            print('baseline')
        elif args.action == 'activate':
            print(simulate(args.directory, 'activate', manifest=args.manifest, opt_in=args.opt_in))
        else:
            print(simulate(args.directory, args.action))
    except BlockingIOError:
        parser.exit(1, 'Simulation busy. Recheck status before retrying.\n')
    except (OSError, ValueError, RecursionError):
        parser.exit(1, 'Simulation failed. Verify the profile, copies and directory. Check status.\n')


if __name__ == '__main__':
    main()
