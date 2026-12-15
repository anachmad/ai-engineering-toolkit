"""Read-only Phase 3 planning: no vendor execution or project mutation."""
import errno
import os
import stat
from pathlib import Path

from orchestration import core as orchestration

CANDIDATES = ('superpowers', 'gstack')
OBSERVED_PATHS = {'.engineering/toolkit': 'directory', '.engineering/project.yaml': 'file', '.agents/skills': 'directory', '.claude/skills': 'directory'}


def _observe(root_fd, relative, expected):
    """Inspect project-local path components without following symlinks."""
    if root_fd is None:
        return {'status': 'NOT_VERIFIED', 'scope': 'no safe directory-descriptor support'}
    current_fd = os.dup(root_fd)
    parts = Path(relative).parts
    try:
        for index, part in enumerate(parts):
            try:
                info = os.stat(part, dir_fd=current_fd, follow_symlinks=False)
            except FileNotFoundError:
                return {'status': 'ABSENT', 'scope': 'project-local path metadata only'}
            if stat.S_ISLNK(info.st_mode):
                return {'status': 'SYMLINK_BLOCKED', 'scope': 'project-local path metadata only'}
            if index < len(parts) - 1:
                if not stat.S_ISDIR(info.st_mode):
                    return {'status': 'CONFLICT', 'scope': 'project-local path metadata only'}
                try:
                    next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current_fd)
                except OSError as exc:
                    if exc.errno in (errno.ELOOP, errno.ENOTDIR, errno.ENOENT):
                        return {'status': 'CONFLICT', 'scope': 'path changed during inspection'}
                    raise
                os.close(current_fd)
                current_fd = next_fd
            else:
                kind = 'directory' if stat.S_ISDIR(info.st_mode) else 'file' if stat.S_ISREG(info.st_mode) else 'other'
                return {'status': 'PRESENT' if kind == expected else 'CONFLICT', 'kind': kind, 'scope': 'project-local path metadata only'}
    finally:
        os.close(current_fd)


def inspect(project, hosts, profile):
    """Return observed project metadata and unverified candidate status."""
    supplied = Path(project).expanduser()
    if supplied.is_symlink():
        raise ValueError('Project root must not be a symlink')
    root = supplied.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Project path must be an existing directory')
    if not hosts or len(hosts) != len(set(hosts)) or any(h not in ('codex', 'claude') for h in hosts):
        raise ValueError('Select unique hosts: codex and/or claude')
    policy = orchestration.policy()
    if profile not in policy['security']['profile_minimum_risk']:
        raise ValueError('Unknown project profile')
    skills = []
    for name in CANDIDATES:
        entry = policy['skills'].get(name)
        if not isinstance(entry, dict):
            raise ValueError(f'Candidate missing from registry: {name}')
        host_status = {}
        for host in hosts:
            host_status[host] = {key: 'NOT_VERIFIED' for key in ('installed', 'loadable', 'invocable', 'hook_trusted', 'workflow_tested', 'compatibility')}
            host_status[host]['registry_host_declaration'] = entry['supported_hosts'][host]
        skills.append({'id': name, 'registry_configured': True, 'project_configuration': 'NOT_VERIFIED', 'enabled': entry['enabled'], 'provider': entry['provider'], 'registry_source': entry['source'], 'registry_approved_commit': entry.get('approved_commit'), 'registry_approved_tree_sha256': entry.get('approved_tree_sha256'), 'source_assurance': 'NOT_VERIFIED', 'hosts': host_status})
    root_fd = None
    if hasattr(os, 'O_DIRECTORY') and hasattr(os, 'O_NOFOLLOW') and os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd and os.stat in os.supports_follow_symlinks:
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        observations = {name: _observe(root_fd, name, expected) for name, expected in OBSERVED_PATHS.items()}
    finally:
        if root_fd is not None:
            os.close(root_fd)
    return {'schema_version': 1, 'scope': 'project', 'project': os.fspath(root), 'profile': profile, 'profile_assurance': 'USER_SELECTED_NOT_VERIFIED', 'hosts': hosts,
            'project_paths': observations, 'skills': skills,
            'network_activity': 'NOT_PERFORMED', 'vendor_execution': 'NOT_PERFORMED',
            'limitations': ['Project path observations do not establish installation, ownership, compatibility or host invocation', 'Provider commands, target files, hooks, dependencies, network effects and source approval remain unverified']}


def plan(project, hosts, profile):
    result = inspect(project, hosts, profile)
    result.update({'command': 'plan', 'decision': 'BLOCKED', 'installation_authorized': False, 'plan_complete': False,
                   'effects': {name: {'status': 'NOT_VERIFIED', 'items': []} for name in ('commands', 'file_changes', 'network', 'hooks')},
                   'blockers': ['Provider adapters, immutable pins, installer effects and approval are not verified', 'Installation and apply are not implemented'],
                   'note': 'Empty effect lists are unknown, not evidence that no effects exist.'})
    return result


def doctor(project, hosts, profile):
    result = inspect(project, hosts, profile)
    result.update({'command': 'doctor', 'decision': 'REVIEW_REQUIRED', 'installation_authorized': False})
    return result
