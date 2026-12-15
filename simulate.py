#!/usr/bin/env python3
"""Exercise offline installation and rollback on inert copies in a new directory."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path

import patch_manifest as pm


@contextmanager
def locked(directory):
    with pm.open_private_directory(directory) as fd:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        pm.check_directory(directory, fd)
        yield fd


def initialize(directory, source):
    original = pm.read_regular(source)
    if len(original) != pm.SIZE or pm.digest(original) != pm.INPUT:
        raise ValueError('Unsupported baseline')
    with pm.open_private_directory(directory.parent) as parent_fd:
        os.mkdir(directory.name, mode=0o700, dir_fd=parent_fd)
        pm.check_directory(directory.parent, parent_fd)
        with locked(directory) as fd:
            created = os.stat(directory.name, dir_fd=parent_fd, follow_symlinks=False)
            opened = os.fstat(fd)
            if (created.st_dev, created.st_ino) != (opened.st_dev, opened.st_ino):
                raise ValueError('Simulation directory changed')
            pm.publish(directory / 'baseline.copy', original, directory_fd=fd)
            pm.publish(directory / 'active.copy', original, directory_fd=fd)
        pm.sync_dir(parent_fd)


def inspect_state(directory, directory_fd):
    pm.check_directory(directory, directory_fd)
    baseline = pm.read_regular('baseline.copy', dir_fd=directory_fd, private_copy=True)
    current = pm.read_regular('active.copy', dir_fd=directory_fd, private_copy=True)
    pm.check_directory(directory, directory_fd)
    if len(baseline) != pm.SIZE or pm.digest(baseline) != pm.INPUT:
        raise ValueError('Backup verification failed')
    if current == baseline:
        return baseline, 'baseline'
    if len(current) == pm.SIZE and pm.digest(current) == pm.OUTPUT:
        return baseline, 'modified'
    raise ValueError('Unrecognized state')


def simulate(directory, action, *, manifest=None, opt_in=False):
    with locked(directory) as fd:
        baseline, state = inspect_state(directory, fd)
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
        pm.publish(directory / 'active.copy', data, replace_active=True, directory_fd=fd)
        if inspect_state(directory, fd)[1] != expected:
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
