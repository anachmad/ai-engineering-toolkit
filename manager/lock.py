"""Offline, fail-closed inspection of the project-local lockfile."""
import json
import os
import re
import stat
from pathlib import Path

from orchestration import core as orchestration

MAX_BYTES = 131072


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def _read(project):
    if not (hasattr(os, 'O_DIRECTORY') and hasattr(os, 'O_NOFOLLOW') and os.open in os.supports_dir_fd):
        raise ValueError('Safe path inspection is unavailable on this platform')
    root = Path(project).expanduser()
    if root.is_symlink():
        raise ValueError('Project root cannot be a symlink')
    root = root.resolve(strict=True)
    fds = []
    try:
        fds.append(os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))
        fds.append(os.open('.engineering', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fds[-1]))
        fds.append(os.open('toolchain.lock.json', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fds[-1]))
        info = os.fstat(fds[-1])
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
            raise ValueError('Lockfile must be a regular file of at most 131072 bytes')
        with os.fdopen(os.dup(fds[-1]), 'rb') as stream:
            contents = stream.read(MAX_BYTES + 1)
        if len(contents) > MAX_BYTES:
            raise ValueError('Lockfile exceeds size limit')
        after = os.fstat(fds[-1])
        if (info.st_size, info.st_mtime_ns, info.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise ValueError('Lockfile changed during inspection')
        return json.loads(contents.decode('utf-8'), object_pairs_hook=_object, parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Invalid JSON constant')))
    finally:
        for fd in reversed(fds):
            os.close(fd)


def check(project, candidates=None, hosts=None, *, _data=None, _policy=None):
    result = {'command': 'check-lock', 'decision': 'BLOCKED', 'installation_authorized': False,
              'format_status': 'INVALID', 'source_assurance': 'NOT_VERIFIED',
              'host_compatibility': 'NOT_VERIFIED', 'review_assurance': 'NOT_VERIFIED',
              'network_activity': 'NOT_PERFORMED', 'blockers': []}
    if candidates is not None and hosts is not None:
        result['coverage'] = {name: {host: 'NOT_VERIFIED' for host in hosts} for name in candidates}
    try:
        data = _read(project) if _data is None else _data
        if not isinstance(data, dict) or set(data) != {'schema_version', 'entries'} or type(data['schema_version']) is not int or data['schema_version'] != 1:
            raise ValueError('Expected lock schema version 1 and entries')
        if not isinstance(data['entries'], list) or not data['entries']:
            raise ValueError('At least one entry is required')
        policy = orchestration.policy() if _policy is None else _policy
        seen = set()
        pin_evidence = []
        for entry in data['entries']:
            fields = {'provider_id', 'host', 'scope', 'source', 'resolved_commit', 'tree_sha256'}
            if not isinstance(entry, dict) or not fields.issubset(entry) or set(entry) - fields - {'review'} or any(not isinstance(entry[k], str) for k in fields):
                raise ValueError('Entry must contain the six required string fields and optional review')
            review = entry.get('review')
            review_fields = {'reviewer', 'publisher', 'instructions', 'executables', 'dependencies', 'permissions', 'network', 'hooks', 'license'}
            if review is not None and (not isinstance(review, dict) or set(review) != review_fields or any(not isinstance(value, str) or not value.strip() or len(value) > 1024 for value in review.values())):
                raise ValueError('Review evidence must contain all required nonempty references')
            if 'review' in entry and review is None:
                raise ValueError('Review evidence must be an object')
            provider = policy['skills'].get(entry['provider_id'])
            if not isinstance(provider, dict) or provider.get('source') is None or entry['source'] != provider['source']:
                raise ValueError('Provider or source does not match the canonical registry')
            if entry['host'] not in ('codex', 'claude') or entry['scope'] != 'project':
                raise ValueError('Unsupported host or scope')
            key = (entry['provider_id'], entry['host'], entry['scope'])
            if key in seen:
                raise ValueError('Duplicate provider, host and scope')
            seen.add(key)
            if not re.fullmatch(r'[0-9a-f]{40}', entry['resolved_commit']) or not re.fullmatch(r'[0-9a-f]{64}', entry['tree_sha256']):
                raise ValueError('Commit or tree digest has invalid format')
            for field, registry_field in (('resolved_commit', 'approved_commit'), ('tree_sha256', 'approved_tree_sha256')):
                if provider.get(registry_field) and entry[field] != provider[registry_field]:
                    raise ValueError('Lock pin differs from registry approved pin')
            pin_evidence.append({'provider_id': entry['provider_id'], 'host': entry['host'],
                                 'commit_registry_comparison': 'MATCHES_REGISTRY' if provider.get('approved_commit') else 'NO_APPROVED_PIN',
                                 'tree_registry_comparison': 'MATCHES_REGISTRY' if provider.get('approved_tree_sha256') else 'NO_APPROVED_PIN',
                                 'review_evidence': 'SELF_ATTESTED' if review is not None else 'NOT_PROVIDED',
                                 'local_content': 'NOT_VERIFIED', 'publisher_identity': 'NOT_VERIFIED'})
        result['format_status'] = 'VALID'
        result['pin_evidence'] = pin_evidence
        if 'coverage' in result:
            for name in candidates:
                for host in hosts:
                    result['coverage'][name][host] = 'PRESENT_UNVERIFIED' if (name, host, 'project') in seen else 'MISSING'
        result['blockers'].append('Offline format validation cannot verify pins, source, review, host or approval')
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
        result['blockers'].append(str(exc))
    return result


def check_content(project, relative, provider, host):
    """Compare against one validated lock entry; never authorize installation."""
    from . import content

    result = {'command': 'check-locked-content', 'decision': 'BLOCKED',
              'installation_authorized': False, 'content_comparison': 'NOT_VERIFIED',
              'expected_digest_source': 'PROJECT_LOCKFILE_UNVERIFIED',
              'publisher_identity': 'NOT_VERIFIED', 'commit_identity': 'NOT_VERIFIED',
              'host_compatibility': 'NOT_VERIFIED', 'review_assurance': 'NOT_VERIFIED',
              'blockers': []}
    try:
        snapshot = _read(project)
        policy = orchestration.policy()
        inspection = check(project, _data=snapshot, _policy=policy)
        if inspection['format_status'] != 'VALID':
            result['blockers'].extend(inspection['blockers'])
            return result
        matching = [entry for entry in snapshot['entries'] if entry['provider_id'] == provider and entry['host'] == host and entry['scope'] == 'project']
        if len(matching) != 1:
            raise ValueError('No unique lock entry for selected provider and host')
        comparison = content.check(project, relative, matching[0]['tree_sha256'])
        if _read(project) != snapshot or orchestration.policy() != policy:
            raise ValueError('Lockfile or policy changed during content inspection')
        result['content_comparison'] = comparison['content_comparison']
        evidence = next(item for item in inspection['pin_evidence'] if item['provider_id'] == provider and item['host'] == host)
        result['registry_pin_evidence'] = {key: evidence[key] for key in ('commit_registry_comparison', 'tree_registry_comparison', 'review_evidence')}
        result['blockers'].extend(comparison['blockers'])
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
        result['blockers'].append(str(exc))
    return result
