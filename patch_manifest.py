#!/usr/bin/env python3
"""Validate the CC2 Dual Trust profile offline. Never execute either copy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

LIMIT = 4096
KEYS = {'version', 'size', 'input_sha256', 'output_sha256', 'changed_bytes', 'edits'}
INPUT = '83433b14e49d1e8aa9523282ead03618378573f4b66de1ad8f7f3c444b11aada'
OUTPUT = '36d1e4a61d17eccb4630e484272c44b9f60eea64419d6d4d8ba13cc0e802c5d7'
SIZE = 1377048
CHANGED = 16
MANIFEST_LIMIT = 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_digest(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9a-f]{64}', value):
        raise ValueError('Invalid SHA-256')
    return value


def strict_int(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError('Invalid integer field')
    return value


def derive(original, modified, input_sha, output_sha, expected_changed):
    strict_int(expected_changed, 1, LIMIT)
    if digest(original) != checked_digest(input_sha) or digest(modified) != checked_digest(output_sha):
        raise ValueError('Binary SHA-256 mismatch')
    if len(original) != len(modified):
        raise ValueError('Size-changing delta')
    edits = []
    i = count = 0
    while i < len(original):
        if original[i] == modified[i]:
            i += 1
            continue
        start = i
        while i < len(original) and original[i] != modified[i]:
            i += 1
            count += 1
            if count > expected_changed:
                raise ValueError('Unexpected changed-byte count')
        edits.append({'offset': start, 'before': original[start:i].hex(), 'after': modified[start:i].hex()})
    if count != expected_changed:
        raise ValueError('Unexpected changed-byte count')
    return {'version': 1, 'size': len(original), 'input_sha256': input_sha,
            'output_sha256': output_sha, 'changed_bytes': count, 'edits': edits}


def decode_hex(value):
    if not isinstance(value, str) or not re.fullmatch(r'(?:[0-9a-f]{2}){1,4096}', value):
        raise ValueError('Invalid edit bytes')
    return bytes.fromhex(value)


def validate(manifest):
    if not isinstance(manifest, dict) or set(manifest) != KEYS:
        raise ValueError('Invalid manifest schema')
    strict_int(manifest['version'], 1, 1)
    size = strict_int(manifest['size'], 1, 2**63-1)
    count = strict_int(manifest['changed_bytes'], 1, LIMIT)
    checked_digest(manifest['input_sha256'])
    checked_digest(manifest['output_sha256'])
    edits = manifest['edits']
    if not isinstance(edits, list) or not 1 <= len(edits) <= count:
        raise ValueError('Invalid edits list')
    last_end = total = 0
    result = []
    for edit in edits:
        if not isinstance(edit, dict) or set(edit) != {'offset', 'before', 'after'}:
            raise ValueError('Invalid edit schema')
        offset = strict_int(edit['offset'], last_end, size-1)
        before, after = decode_hex(edit['before']), decode_hex(edit['after'])
        if len(before) != len(after) or offset + len(before) > size or any(a == b for a,b in zip(before, after)):
            raise ValueError('Invalid delta range or unchanged byte')
        last_end = offset + len(before)
        total += len(before)
        if total > count:
            raise ValueError('Changed-byte count mismatch')
        result.append((offset, before, after))
    if total != count:
        raise ValueError('Changed-byte count mismatch')
    return result


def apply(original, manifest, reverse=False):
    edits = validate(manifest)
    source, target = 'input_sha256', 'output_sha256'
    if reverse:
        source, target = target, source
    if len(original) != manifest['size'] or digest(original) != manifest[source]:
        raise ValueError('Input does not match manifest')
    output = bytearray(original)
    for offset, before, after in edits:
        if reverse:
            before, after = after, before
        end = offset + len(before)
        if original[offset:end] != before:
            raise ValueError('Unexpected original bytes')
        output[offset:end] = after
    result = bytes(output)
    if digest(result) != manifest[target]:
        raise ValueError('Output SHA-256 mismatch')
    return result


def private_dir(path):
    """Require a private local working directory outside conventional Git trees."""
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError('Use an owner-only directory')
    root = path.resolve(strict=True)
    if any((p / '.git').exists() or p.name == '.git' for p in (root, *root.parents)):
        raise ValueError('Use a directory outside Git')


def read_regular(path, limit=SIZE):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError('Expected a regular file')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise ValueError('Invalid type or excessive size')
        data = stream.read(limit + 1)
        if len(data) != info.st_size:
            raise ValueError('Input size changed')
        return data


def sync_dir(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish(path, data, *, replace_active=False):
    """Stage a complete file before exposing it under its final name."""
    private_dir(path.parent)
    fd, stage = tempfile.mkstemp(dir=path.parent, prefix='.cc2-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if read_regular(Path(stage), len(data)) != data:
            raise ValueError('Staged file verification failed')
        if replace_active:
            if path.name != 'active.copy':
                raise ValueError('Only the simulation can be replaced')
            os.replace(stage, path)
        else:
            # link(2) fails if the destination (including a symlink) exists.
            os.link(stage, path)
    finally:
        Path(stage).unlink(missing_ok=True)
    sync_dir(path.parent)


def write_new(path, data):
    publish(Path(path), data)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def load_profile(path):
    data = read_regular(path, MANIFEST_LIMIT)
    manifest = json.loads(data.decode('utf-8'), object_pairs_hook=unique_pairs)
    validate(manifest)
    if (manifest['input_sha256'], manifest['output_sha256'], manifest['size'],
            manifest['changed_bytes']) != (INPUT, OUTPUT, SIZE, CHANGED):
        raise ValueError('Unsupported profile')
    return manifest


def run(args):
    source = read_regular(args.original)
    if args.mode == 'derive':
        result = derive(source, read_regular(args.modified), INPUT, OUTPUT, CHANGED)
        if len(source) != SIZE:
            raise ValueError('Unsupported size')
        write_new(args.manifest, (json.dumps(result, indent=2) + '\n').encode())
    else:
        result = apply(source, load_profile(args.manifest), reverse=args.mode == 'reverse')
        write_new(args.output, result)
        print(digest(result))


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        # Avoid echoing invalid arguments or local filenames.
        super().error('Invalid arguments. See --help for the required syntax.')


def main():
    parser = SafeParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_subparsers(dest='mode', required=True)
    d = modes.add_parser('derive')
    for name in ('original', 'modified', 'manifest'):
        d.add_argument(name, type=Path)
    for mode in ('apply', 'reverse'):
        a = modes.add_parser(mode, allow_abbrev=False)
        if mode == 'apply':
            a.add_argument('--opt-in', action='store_true', required=True,
                           help='Reconstruct an offline copy. OTA security fixes may be missed.')
        for name in ('original', 'manifest', 'output'):
            a.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        run(args)
    except (OSError, ValueError, RecursionError):
        parser.exit(1, 'Verification failed. Check profile, inputs and private output location.\n')


if __name__ == '__main__':
    main()
