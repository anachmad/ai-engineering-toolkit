"""Bounded, read-only local content comparison; never proof of origin."""
import hashlib
import os
import re
import stat
from pathlib import Path

MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_ITEMS = 1024
MAX_DEPTH = 32


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _open_dir(parent, name):
    return os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)


def _walk(fd, prefix, device, items, files):
    before = _identity(os.fstat(fd))
    names = []
    with os.scandir(fd) as entries:
        for entry in entries:
            names.append(entry.name)
            if len(names) + len(items) > MAX_ITEMS:
                raise ValueError('Content exceeds item limit')
    for name in sorted(names):
        parts = prefix + (name,)
        if len(parts) > MAX_DEPTH:
            raise ValueError('Content exceeds depth limit')
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if info.st_dev != device:
            raise ValueError('Content crosses a filesystem boundary')
        items[parts] = _identity(info)
        if len(items) > MAX_ITEMS:
            raise ValueError('Content exceeds item limit')
        if stat.S_ISDIR(info.st_mode):
            child = _open_dir(fd, name)
            try:
                if _identity(os.fstat(child)) != items[parts]:
                    raise ValueError('Directory changed during inspection')
                _walk(child, parts, device, items, files)
            finally:
                os.close(child)
        elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
            if info.st_size > MAX_FILE_BYTES:
                raise ValueError('File exceeds size limit')
            files.append(parts)
        else:
            raise ValueError('Symlinks, hardlinks and special files are not supported')
    if _identity(os.fstat(fd)) != before:
        raise ValueError('Directory changed during inspection')


def _file(root_fd, parts, expected, digest):
    fds = [os.dup(root_fd)]
    try:
        for part in parts[:-1]:
            fds.append(_open_dir(fds[-1], part))
        fds.append(os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fds[-1]))
        info = os.fstat(fds[-1])
        if _identity(info) != expected or not stat.S_ISREG(info.st_mode):
            raise ValueError('File changed during inspection')
        name = '/'.join(parts).encode('utf-8')
        digest.update(len(name).to_bytes(8, 'big'))
        digest.update(name)
        digest.update(info.st_size.to_bytes(8, 'big'))
        remaining = info.st_size
        while remaining:
            chunk = os.read(fds[-1], min(remaining, 65536))
            if not chunk:
                raise ValueError('File changed during inspection')
            digest.update(chunk)
            remaining -= len(chunk)
        if _identity(os.fstat(fds[-1])) != expected:
            raise ValueError('File changed during inspection')
    finally:
        for fd in reversed(fds):
            os.close(fd)


def check(project, relative, expected):
    result = {'command': 'check-content', 'decision': 'BLOCKED', 'installation_authorized': False,
              'content_comparison': 'NOT_VERIFIED', 'expected_digest_source': 'USER_SUPPLIED',
              'publisher_identity': 'NOT_VERIFIED', 'commit_identity': 'NOT_VERIFIED', 'blockers': []}
    fds = []
    links = []
    try:
        if not re.fullmatch(r'[0-9a-f]{64}', expected):
            raise ValueError('Expected digest must be 64 lowercase hexadecimal characters')
        if not (hasattr(os, 'O_DIRECTORY') and hasattr(os, 'O_NOFOLLOW') and os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd and os.stat in os.supports_follow_symlinks and os.scandir in os.supports_fd):
            raise ValueError('Safe directory descriptor operations unavailable')
        path = Path(relative)
        if not relative or path.is_absolute() or any(p in ('.', '..') for p in relative.split('/')):
            raise ValueError('Content path must be a project-relative directory without dot segments')
        project_path = Path(os.path.abspath(os.path.expanduser(str(project))))
        if len(path.parts) > MAX_DEPTH or len(project_path.parts) > MAX_DEPTH:
            raise ValueError('Project or content path exceeds depth limit')
        fds.append(os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))
        for part in project_path.parts[1:]:
            parent = fds[-1]
            fds.append(_open_dir(fds[-1], part))
            links.append((parent, part, fds[-1]))
        device = os.fstat(fds[-1]).st_dev
        for part in path.parts:
            parent = fds[-1]
            fds.append(_open_dir(fds[-1], part))
            links.append((parent, part, fds[-1]))
            if os.fstat(fds[-1]).st_dev != device:
                raise ValueError('Content crosses a filesystem boundary')
        root_fd = fds[-1]
        root_identity = _identity(os.fstat(root_fd))
        items, files = {}, []
        _walk(root_fd, (), device, items, files)
        if sum(items[p][4] for p in files) > MAX_TOTAL_BYTES:
            raise ValueError('Content exceeds total size limit')
        digest = hashlib.sha256()
        for parts in sorted(files):
            _file(root_fd, parts, items[parts], digest)
        after, after_files = {}, []
        _walk(root_fd, (), device, after, after_files)
        if items != after or root_identity != _identity(os.fstat(root_fd)):
            raise ValueError('Content changed during inspection')
        for parent, name, child in links:
            path_info = os.stat(name, dir_fd=parent, follow_symlinks=False)
            open_info = os.fstat(child)
            if not stat.S_ISDIR(path_info.st_mode) or (path_info.st_dev, path_info.st_ino) != (open_info.st_dev, open_info.st_ino):
                raise ValueError('Path changed during inspection')
        result['content_comparison'] = 'MATCH' if digest.hexdigest() == expected else 'MISMATCH'
        result['blockers'].append('A digest comparison is not source verification or installation approval')
    except (OSError, ValueError, UnicodeError) as exc:
        result['blockers'].append(str(exc))
    finally:
        for fd in reversed(fds):
            os.close(fd)
    return result
