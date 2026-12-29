import sys

if sys.version_info < (3, 11):
    sys.exit('error: Python 3.11 or newer is required; try python3.11 -m playbook')

import argparse
import difflib
import hashlib
import tempfile
import json
import os
import shutil
from pathlib import Path
import string

ROOT = Path(__file__).resolve().parent.parent


PROFILE_NAMES = {'lean', 'standard', 'business-critical'}
GATE_NAMES = {'requirements', 'code', 'security', 'qa', 'operations', 'release'}


def require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{field} must be a nonempty string')


def validate_manifest(manifest):
    if not isinstance(manifest, dict) or type(manifest.get('schema_version')) is not int or manifest['schema_version'] != 1:
        raise ValueError('Invalid or unsupported project manifest schema version')
    schema = json.loads((ROOT / 'standards/schemas/project-v1.json').read_text())
    if schema.get('schema_version') != 1:
        raise ValueError('Unsupported project schema version')
    for field in schema['required']:
        if field not in manifest:
            raise ValueError(f'Missing project manifest field: {field}')
    for field, rules in schema['properties'].items():
        if field not in manifest:
            continue
        value = manifest[field]
        if rules['type'] == 'string' and not isinstance(value, str):
            raise ValueError(f'Invalid project manifest {field}: expected string')
        if rules['type'] == 'integer' and type(value) is not int:
            raise ValueError(f'Invalid project manifest {field}: expected integer')
        if rules.get('min_length') and not value.strip():
            raise ValueError(f'Invalid project manifest {field}: empty string')
        if 'enum' in rules and value not in rules['enum']:
            raise ValueError(f'Invalid project manifest {field}')


def load_policy():
    profiles = json.loads((ROOT / 'standards/profiles.yaml').read_text())
    gates = json.loads((ROOT / 'standards/quality-gates.yaml').read_text())
    prompts = json.loads((ROOT / 'standards/document-prompts.yaml').read_text())
    contract = json.loads((ROOT / 'standards/schemas/policies-v1.json').read_text())
    if contract.get('schema_version') != 1:
        raise ValueError('Unsupported policy schema version')
    types = {'integer': int, 'string': str, 'object': dict, 'array': list}
    for name, policy in (('profiles', profiles), ('quality_gates', gates), ('document_prompts', prompts)):
        if not isinstance(policy, dict) or type(policy.get('schema_version')) is not int or policy['schema_version'] != 1:
            raise ValueError(f'Invalid {name} schema version')
        rules = contract['policies'][name]
        for field in rules['required']:
            if field not in policy:
                raise ValueError(f'Missing {name} field: {field}')
        for field, kind in rules['properties'].items():
            if field in policy and type(policy[field]) is not types[kind]:
                raise ValueError(f'Invalid {name} field: {field}')
    if not isinstance(profiles.get('profiles'), dict) or set(profiles['profiles']) != PROFILE_NAMES:
        raise ValueError('Invalid profile definitions')
    if profiles.get('default_profile') not in PROFILE_NAMES:
        raise ValueError('Invalid default profile')
    factors = profiles.get('escalation_factors')
    if not isinstance(factors, list) or not factors:
        raise ValueError('Escalation factors must be a nonempty list')
    for factor in factors:
        require_text(factor, 'escalation factor')
    if not isinstance(gates.get('profiles'), dict) or set(gates['profiles']) != PROFILE_NAMES:
        raise ValueError('Invalid quality gate profiles')
    for name, profile_gates in gates['profiles'].items():
        if not isinstance(profile_gates, dict) or set(profile_gates) != GATE_NAMES:
            raise ValueError(f'Invalid quality gates for {name}')
        for gate, value in profile_gates.items():
            require_text(value, f'{name} {gate} gate')
    documents = prompts.get('documents')
    if not isinstance(documents, dict):
        raise ValueError('Invalid document prompts')
    for name, sections in documents.items():
        safe_relative(name)
        if not isinstance(sections, list) or not sections:
            raise ValueError(f'Invalid prompts for {name}')
        for section in sections:
            require_text(section, f'prompt for {name}')
    scaffold_files = profiles.get('scaffold_files', {})
    if not isinstance(scaffold_files, dict):
        raise ValueError('Invalid scaffold files')
    for target, source in scaffold_files.items():
        safe_relative(target)
        if not isinstance(source, str):
            raise ValueError('Invalid scaffold file template')
        relative_source = safe_relative(source)
        if relative_source.parts[:2] != ('templates', 'project'):
            raise ValueError('Scaffold templates must live under templates/project')
        if not (ROOT / relative_source).is_file():
            raise ValueError(f'Missing scaffold template: {source}')
    for name, profile in profiles['profiles'].items():
        if not isinstance(profile, dict):
            raise ValueError(f'Invalid profile: {name}')
        all_paths = []
        for key in ('artifacts', 'conditional_artifacts'):
            paths = profile.get(key)
            if not isinstance(paths, list) or not all(isinstance(x, str) for x in paths):
                raise ValueError(f'Invalid artifact list: {name} {key}')
            for item in paths:
                safe_relative(item)
                if item.startswith('docs/') and item not in documents:
                    raise ValueError(f'Missing document prompts: {item}')
            all_paths.extend(paths)
        if len(all_paths) != len(set(all_paths)):
            raise ValueError(f'Duplicate artifact: {name}')
    return profiles, prompts


def safe_relative(name):
    path = Path(name)
    if path.is_absolute() or not path.parts or any(p in ('.', '..') for p in path.parts):
        raise ValueError(f'Unsafe artifact path: {name}')
    return path


def destination(base, name):
    rel = safe_relative(name)
    path = base
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f'Symlink in destination: {path}')
    return path


def title(path):
    return Path(path).stem.replace('-', ' ').title()



def project_base(path):
    requested = Path(path).absolute()
    if requested.is_symlink():
        raise ValueError('Project path must not be a symlink')
    base = requested.resolve()
    print(f'effective project path: {base}')
    return base


def validate_standards_location(base, manifest):
    selected = Path(manifest['standards_path'])
    if not selected.is_absolute():
        selected = base / selected
    if not selected.is_dir():
        raise ValueError(f'Project standards directory is missing: {selected}')
    if selected.resolve() != (ROOT / 'standards').resolve():
        raise ValueError(f'Project standards directory differs from this toolkit: {selected}')


def render_document(name, prompts):
    source = ROOT / 'templates/project' / name if name in ('README.md', 'AGENTS.md', 'CLAUDE.md') else ROOT / 'templates/project/document.md'
    canonical = {
        'docs/01-requirements/ui-ux.md': 'ui-ux-template.md',
        'docs/03-delivery/plan.md': 'implementation-plan-template.md',
        'docs/04-quality/security-review.md': 'security-review-template.md',
        'docs/05-operations/runbook.md': 'operations-runbook-template.md',
    }
    if name in canonical:
        source = ROOT / 'skills/software-engineering-playbook/templates' / canonical[name]
    sections = '\n'.join(f'## {section}\n\nTBD.\n' for section in prompts['documents'].get(name, []))
    return source, sections


def init(args, policy, prompts):
    base = project_base(args.path)
    base.mkdir(parents=True, exist_ok=True)
    manifest_path = destination(base, '.engineering/project.yaml')
    # An existing manifest determines project policy; never mix scaffolds from different profiles.
    old = None
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text())
        validate_manifest(old)
        validate_standards_location(base, old)
        if old.get('profile') != args.profile or (args.ui and old.get('ui') != 'yes'):
            raise ValueError('Existing project manifest conflicts with requested profile or UI selection; audit and review it first')
    requested_mode = args.sad_mode
    if args.profile == 'lean' and requested_mode not in (None, 'concise'):
        raise ValueError('Lean requires concise SAD')
    if args.profile == 'business-critical' and requested_mode not in (None, 'full'):
        raise ValueError('Business Critical requires full SAD')
    if old and args.profile == 'standard' and requested_mode and old.get('sad_mode') != requested_mode:
        raise ValueError('Existing manifest SAD mode differs or is absent; update the manifest through reviewed project configuration first')
    selected_mode = ('concise' if args.profile == 'lean' else 'full' if args.profile == 'business-critical' else (old.get('sad_mode') if old else requested_mode))
    profile = policy['profiles'][args.profile]
    selected_ui = old['ui'] if old else ('yes' if args.ui else 'unknown')
    paths = profile['artifacts'] + (profile['conditional_artifacts'] if selected_ui == 'yes' else [])
    standards_path = '.engineering/toolkit/standards' if ROOT == base / '.engineering/toolkit' else str(ROOT / 'standards')
    manifest = {'schema_version': 1, 'name': args.name, 'profile': args.profile, 'ui': selected_ui, 'standards_path': standards_path, 'status': 'draft'}
    if args.profile == 'standard' and selected_mode:
        manifest['sad_mode'] = selected_mode
    planned = {'.engineering/project.yaml': json.dumps(manifest, indent=2) + '\n'}
    for name in paths:
        source, sections = render_document(name, prompts)
        if name == 'docs/02-architecture/architecture.md':
            if not selected_mode:
                if destination(base, name).is_file():
                    print(f'preserved: {name}')
                else:
                    print('review: Standard SAD mode not selected; architecture draft not generated (REVIEW_REQUIRED)')
                continue
            template_name = 'sad-concise-template.md' if selected_mode == 'concise' else 'sad-template.md'
            source = ROOT / 'skills/software-engineering-playbook/templates' / template_name
        if name == 'docs/01-requirements/business-requirements.md':
            source = ROOT / 'skills/software-engineering-playbook/templates/brd-template.md'
        if name == 'docs/01-requirements/product-requirements.md':
            source = ROOT / 'skills/software-engineering-playbook/templates/prd-template.md'
        if name == 'docs/01-requirements/system-requirements.md':
            source = ROOT / 'skills/software-engineering-playbook/templates/srs-template.md'
        sections = '\n'.join(f'## {section}\n\nTBD.\n' for section in prompts['documents'].get(name, []))
        template = source.read_text().replace('{{project_name}}', '${project_name}').replace('{{title}}', '${title}').replace('{{sections}}', '${sections}')
        planned[name] = string.Template(template).substitute(project_name=args.name, title=title(name), sections=sections)
    for name, source in policy.get('scaffold_files', {}).items():
        if name in planned:
            raise ValueError(f'Duplicate scaffold target: {name}')
        planned[name] = (ROOT / safe_relative(source)).read_text(encoding='utf-8')
    # Preflight all paths before writing anything.
    for name in planned:
        target = destination(base, name)
        if target.exists() and not target.is_file():
            raise ValueError(f'Expected file but found another object: {target}')
    for name, content in planned.items():
        target = destination(base, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            with target.open('x', encoding='utf-8') as f:
                f.write(content)
            print(f'created: {name}')
        except FileExistsError:
            if target.is_symlink() or not target.is_file():
                raise ValueError(f'Expected file but found another object: {target}')
            print(f'preserved: {name}')
    print('Review drafts, applicability, escalation, approvals and evidence with the project owner.')


def audit(args, policy):
    base = project_base(args.path)
    manifest_path = destination(base, '.engineering/project.yaml')
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        validate_manifest(manifest)
        validate_standards_location(base, manifest)
        if args.profile and args.profile != manifest.get('profile'):
            raise ValueError('Requested profile conflicts with existing manifest')
    elif args.profile:
        manifest = {'schema_version': 1, 'profile': args.profile, 'ui': 'unknown'}
        print('missing: .engineering/project.yaml')
    else:
        raise ValueError('Manifest missing; supply --profile to audit an existing repository')
    profile = policy['profiles'][manifest['profile']]
    paths = profile['artifacts'] + (profile['conditional_artifacts'] if manifest['ui'] == 'yes' else [])
    missing = [] if manifest_path.exists() else ['.engineering/project.yaml']
    for name in paths:
        path = destination(base, name)
        present = path.is_file()
        print(f'{"present" if present else "missing"}: {name}')
        if not present:
            missing.append(name)
    if manifest['profile'] == 'standard' and 'sad_mode' not in manifest:
        print('review: Standard SAD mode not selected (REVIEW_REQUIRED)')
    if manifest['ui'] == 'unknown':
        print('review: UI applicability is unknown')
    print('review: content, risk escalation, approvals, traceability and gate evidence require human assessment; presence is not compliance')
    return 1 if missing else 0


def set_ui(args, policy, prompts):
    base = project_base(args.path)
    manifest_path = destination(base, '.engineering/project.yaml')
    original_bytes = manifest_path.read_bytes()
    original = original_bytes.decode('utf-8')
    manifest = json.loads(original)
    validate_manifest(manifest)
    validate_standards_location(base, manifest)
    digest = hashlib.sha256(original_bytes).hexdigest()
    print(f'manifest sha256: {digest}')
    if args.apply and args.expected_sha256 != digest:
        raise ValueError('Manifest hash differs from preview (or --expected-sha256 is missing); review again')
    updated = dict(manifest)
    updated['ui'] = args.ui
    replacement = json.dumps(updated, indent=2, ensure_ascii=False) + '\n'
    ui_name = 'docs/01-requirements/ui-ux.md'
    ui_path = destination(base, ui_name)
    if ui_path.exists() and not ui_path.is_file():
        raise ValueError(f'Expected file but found another object: {ui_path}')
    print(''.join(difflib.unified_diff(original.splitlines(keepends=True), replacement.splitlines(keepends=True), fromfile='current project manifest', tofile='proposed project manifest')), end='')
    if args.ui == 'yes':
        print(f'{"preserve" if ui_path.is_file() else "create"}: {ui_name}')
    if not args.apply:
        print('Preview only. Review and authorize before running with --apply.')
        return
    # Apply is an explicit request to update this manifest; check for concurrent edits.
    if manifest_path.read_bytes() != original_bytes:
        raise ValueError('Manifest changed since preview; review again')
    if args.ui == 'yes' and not ui_path.exists():
        source, sections = render_document(ui_name, prompts)
        template = source.read_text().replace('{{title}}', '${title}').replace('{{sections}}', '${sections}')
        content = string.Template(template).substitute(title=title(ui_name), sections=sections)
        ui_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with ui_path.open('x', encoding='utf-8') as f:
                f.write(content)
        except FileExistsError:
            raise ValueError('UI document appeared during update; review and retry')
    if manifest_path.read_bytes() != original_bytes:
        raise ValueError('Manifest changed during update; UI draft may have been created; review before retry')
    if updated == manifest:
        print('Project manifest already has the requested UI value; preserved unchanged.')
        return
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=manifest_path.parent, delete=False) as f:
            temp_path = Path(f.name)
            f.write(replacement)
        os.chmod(temp_path, manifest_path.stat().st_mode & 0o777)
        os.replace(temp_path, manifest_path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
    print('Updated project manifest. Review and commit the changes.')



def set_sad_mode(args):
    base = project_base(args.path)
    path = destination(base, '.engineering/project.yaml')
    original = path.read_bytes()
    manifest = json.loads(original)
    validate_manifest(manifest)
    validate_standards_location(base, manifest)
    if manifest['profile'] != 'standard':
        raise ValueError('SAD mode selection is only available for Standard projects')
    digest = hashlib.sha256(original).hexdigest()
    print(f'manifest sha256: {digest}')
    updated = dict(manifest, sad_mode=args.sad_mode)
    replacement = json.dumps(updated, indent=2, ensure_ascii=False) + '\n'
    print(''.join(difflib.unified_diff(original.decode('utf-8').splitlines(keepends=True), replacement.splitlines(keepends=True), fromfile='current project manifest', tofile='proposed project manifest')), end='')
    if not args.apply:
        print('Preview only. Run with --apply and --expected-sha256 after review.')
        return
    if args.expected_sha256 != digest or path.read_bytes() != original:
        raise ValueError('Manifest hash differs from preview (or --expected-sha256 is missing); review again')
    if updated == manifest:
        print('SAD mode already selected; manifest preserved.')
        return
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False) as f:
            temp_path = Path(f.name)
            f.write(replacement)
        os.chmod(temp_path, path.stat().st_mode & 0o777)
        if path.read_bytes() != original:
            raise ValueError('Manifest changed during update; review again')
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
    print('Updated SAD mode; run init again to create a missing architecture draft.')


def share(args):
    """Create a project-owned copy and native links, without modifying existing paths."""
    base = project_base(args.path)
    if not base.is_dir():
        raise ValueError('Project path must be an existing directory')
    toolkit = destination(base, '.engineering/toolkit')
    links = {f'{directory}/skills/{skill}': (host, skill)
             for directory, host in (('.agents', 'codex'), ('.claude', 'claude'))
             for skill in ('software-engineering-playbook', 'secure-engineering', 'engineering-workflow-router')}
    # Reserve planned short names without creating aliases or changing registry IDs.
    short_names = tuple(f'{directory}/skills/{skill}'
                        for directory in ('.agents', '.claude')
                        for skill in ('aet-work', 'aet-docs', 'aet-route', 'aet-sec'))
    for name in ('.engineering/toolkit', *links, *short_names):
        target = destination(base, name)
        for parent in target.parents:
            if parent == base:
                break
            if parent.exists() and not parent.is_dir():
                raise ValueError(f'Expected directory but found another object: {parent}')
        if target.exists() or target.is_symlink():
            raise ValueError(f'Path already exists; no files changed: {target}')
    # Check source symlinks before copying; never follow unexpected links.
    sources = ('standards', 'skills', 'adapters', 'templates', 'playbook', 'orchestration')
    for name in sources:
        source = ROOT / name
        if not source.is_dir() or source.is_symlink() or any(p.is_symlink() for p in source.rglob('*')):
            raise ValueError(f'Invalid toolkit source: {source}')
    for host, skill in links.values():
        adapter = ROOT / 'adapters' / host / skill
        if not adapter.is_dir() or not (adapter / 'SKILL.md').is_file():
            raise ValueError(f'Missing toolkit skill adapter: {adapter}')
    created_links = {}
    created_dirs = {}
    step = 'creating snapshot directory'
    def make_parent(relative):
        current = base
        for part in Path(relative).parts:
            current = current / part
            if current.is_symlink():
                raise ValueError(f'Symlink in destination: {current}')
            if not current.exists():
                current.mkdir()  # Exclusive: never claim a directory created by another process.
                created_dirs[str(current.relative_to(base))] = None
                info = current.stat()
                created_dirs[str(current.relative_to(base))] = (info.st_dev, info.st_ino)
            elif not current.is_dir():
                raise ValueError(f'Expected directory but found another object: {current}')
    def check_targets():
        snapshot = destination(base, '.engineering/toolkit')
        info = snapshot.stat()
        if not snapshot.is_dir() or (info.st_dev, info.st_ino) != snapshot_identity:
            raise ValueError(f'Snapshot directory changed: {snapshot}')
        for name, identity in created_dirs.items():
            parent = destination(base, name)
            info = parent.stat()
            if not parent.is_dir() or (info.st_dev, info.st_ino) != identity:
                raise ValueError(f'Created directory changed: {parent}')
        for name in (*links, *short_names):
            path = Path(name)
            parent = destination(base, str(path.parent))
            if parent.exists() and not parent.is_dir():
                raise ValueError(f'Expected directory but found another object: {parent}')
            target = parent / path.name
            if name in created_links:
                if not target.is_symlink() or os.readlink(target) != created_links[name]:
                    raise ValueError(f'Created link changed: {target}')
                host, skill = links[name]
                adapter = destination(base, f'.engineering/toolkit/adapters/{host}/{skill}')
                if not adapter.is_dir() or not (adapter / 'SKILL.md').is_file():
                    raise ValueError(f'Skill adapter missing: {adapter}')
            elif target.exists() or target.is_symlink():
                raise ValueError(f'Skill target changed after preflight: {target}')
    try:
        make_parent('.engineering')
        toolkit.mkdir()  # Exclusive creation; never replace an existing toolkit.
        info = toolkit.stat()
        snapshot_identity = (info.st_dev, info.st_ino)
        step = 'copying toolkit files'
        for name in sources:
            shutil.copytree(ROOT / name, toolkit / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.pyo'))
            check_targets()
        hashes = {p.relative_to(toolkit).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(toolkit.rglob('*')) if p.is_file()}
        provenance = {'schema_version': 1, 'description': 'SHA-256 of copied files, including any uncommitted source changes; not a release or approval record.', 'files': hashes}
        step = 'writing provenance'
        with (toolkit / 'provenance.json').open('x', encoding='utf-8') as output:
            output.write(json.dumps(provenance, indent=2) + '\n')
        provenance_bytes = (json.dumps(provenance, indent=2) + '\n').encode('utf-8')
        for name, (host, skill) in links.items():
            check_targets()
            step = f'creating {name}'
            target = destination(base, name)
            make_parent(str(Path(name).parent))
            relative = os.path.relpath(toolkit / 'adapters' / host / skill, target.parent)
            target.symlink_to(relative, target_is_directory=True)
            created_links[name] = relative
            print(f'created: {name} -> {relative}')
        check_targets()
        provenance_path = destination(base, '.engineering/toolkit/provenance.json')
        if provenance_path.read_bytes() != provenance_bytes:
            raise ValueError(f'Provenance changed: {provenance_path}')
    except (OSError, ValueError) as exc:
        recorded = ', '.join(created_links) if created_links else 'none recorded'
        directories = ', '.join(created_dirs) if created_dirs else 'none recorded'
        raise OSError(f'Shared setup incomplete during {step}; snapshot {toolkit} may be partial; created directories: {directories}; created links: {recorded}. Inspect before retrying; no automatic cleanup: {exc}') from exc
    print(f'created: {toolkit}')
    print('Review and commit the project-owned toolkit and links together; update them through project review.')


def main():
    parser = argparse.ArgumentParser(description='Generate and audit engineering documentation')
    sub = parser.add_subparsers(dest='command', required=True)
    create = sub.add_parser('init')
    create.add_argument('--path', required=True)
    create.add_argument('--profile', required=True, choices=('lean', 'standard', 'business-critical'))
    create.add_argument('--name', required=True)
    create.add_argument('--ui', action='store_true')
    create.add_argument('--sad-mode', choices=('concise', 'full'), help='Owner-selected SAD mode for Standard projects')
    ui = sub.add_parser('set-ui', help='Preview or apply an explicit UI applicability change')
    ui.add_argument('--path', required=True)
    ui.add_argument('--ui', required=True, choices=('yes', 'no', 'unknown'))
    ui.add_argument('--apply', action='store_true')
    ui.add_argument('--expected-sha256', help='Manifest SHA-256 from the reviewed preview; required with --apply')
    sad = sub.add_parser('set-sad-mode', help='Preview or apply a Standard project SAD mode')
    sad.add_argument('--path', required=True)
    sad.add_argument('--sad-mode', required=True, choices=('concise', 'full'))
    sad.add_argument('--apply', action='store_true')
    sad.add_argument('--expected-sha256')
    shared = sub.add_parser('share', help='Add a project-owned toolkit and agent skill links')
    shared.add_argument('--path', required=True)
    check = sub.add_parser('audit')
    check.add_argument('--path', required=True)
    check.add_argument('--profile', choices=('lean', 'standard', 'business-critical'))
    brd = sub.add_parser('validate-brd', help='Validate a BRD against the shared BRD contract')
    brd.add_argument('--path', required=True)
    artifact = sub.add_parser('validate-artifact', help='Validate an approved artifact against a selected standard version')
    artifact.add_argument('--path', required=True)
    artifact.add_argument('--artifact', required=True)
    artifact.add_argument('--standard-version', required=True)
    artifact.add_argument('--profile', required=True, choices=('lean', 'standard', 'business-critical'))
    artifact.add_argument('--id-formats', help='Explicit project ID formats JSON file')
    artifact.add_argument('--brd-source', help='BRD to check for referenced business requirement IDs')
    artifact.add_argument('--srs-priorities', help='JSON file containing project-specific SRS priority values')
    artifact.add_argument('--prd-source', help='PRD to check for referenced product requirement IDs')
    artifact.add_argument('--project-root', help='Project root for SAD manifest and local reference checks')
    artifact.add_argument('--sad-id-sources', help='JSON mapping of BR/PR to project-relative source documents')
    args = parser.parse_args()
    try:
        if args.command == 'validate-artifact':
            if __package__:
                from .artifacts import validate_artifact
            else:
                # Direct directory execution places the package parent outside sys.path.
                sys.path.insert(0, str(ROOT))
                from playbook.artifacts import validate_artifact
            result = validate_artifact(args.path, args.artifact, args.standard_version, args.profile, args.id_formats, args.brd_source, args.srs_priorities, args.prd_source, args.project_root, args.sad_id_sources)
            print(json.dumps(result, indent=2))
            return 1 if result['outcome'] == 'FAIL' else 0
        if args.command == 'validate-brd':
            if __package__:
                from .brd import run
            else:
                sys.path.insert(0, str(ROOT))
                from playbook.brd import run
            return run(args.path)
        policy, prompts = load_policy()
        if args.command == 'init':
            return init(args, policy, prompts) or 0
        if args.command == 'set-ui':
            return set_ui(args, policy, prompts) or 0
        if args.command == 'set-sad-mode':
            return set_sad_mode(args) or 0
        if args.command == 'share':
            return share(args) or 0
        return audit(args, policy)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
