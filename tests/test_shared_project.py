import json
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent


def run(toolkit, cwd, *args):
    return subprocess.run([sys.executable, str(toolkit / 'playbook'), *map(str, args)], cwd=cwd, text=True, capture_output=True)


class SharedProjectTests(unittest.TestCase):
    def test_changed_provenance_after_link_creation_is_not_success(self):
        from playbook import __main__ as playbook
        for action in ('remove', 'modify'):
            with self.subTest(action=action), tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp)
                provenance = project / '.engineering/toolkit/provenance.json'
                original = Path.symlink_to
                def change_provenance(path, *args, **kwargs):
                    result = original(path, *args, **kwargs)
                    if path == project / '.claude/skills/engineering-workflow-router':
                        if action == 'remove':
                            provenance.unlink()
                        else:
                            provenance.write_text('changed')
                    return result
                with patch.object(Path, 'symlink_to', change_provenance):
                    with self.assertRaises(OSError):
                        playbook.share(SimpleNamespace(path=project))
                if action == 'modify':
                    self.assertEqual(provenance.read_text(), 'changed')

    def test_missing_source_adapter_blocks_before_writing(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'source'
            project = root / 'project'
            project.mkdir()
            for name in ('standards', 'skills', 'adapters', 'templates', 'playbook', 'orchestration'):
                (source / name).mkdir(parents=True)
            adapter = source / 'adapters/codex/software-engineering-playbook'
            with patch.object(playbook, 'ROOT', source):
                for missing in ('directory', 'SKILL.md'):
                    with self.subTest(missing=missing):
                        if missing == 'SKILL.md':
                            adapter.mkdir(parents=True)
                        with self.assertRaisesRegex(ValueError, 'Missing toolkit skill adapter'):
                            playbook.share(SimpleNamespace(path=project))
                        self.assertEqual(list(project.iterdir()), [])

    def test_missing_adapter_after_link_creation_is_not_success(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            adapter = project / '.engineering/toolkit/adapters/claude/engineering-workflow-router'
            original = Path.symlink_to
            def remove_adapter(path, *args, **kwargs):
                result = original(path, *args, **kwargs)
                if path == project / '.claude/skills/engineering-workflow-router':
                    adapter.rename(adapter.with_name('moved-router'))
                return result
            with patch.object(Path, 'symlink_to', remove_adapter):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertIn('adapter', str(error.exception).lower())

    def test_existing_provenance_during_copy_is_preserved(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            provenance = project / '.engineering/toolkit/provenance.json'
            original = shutil.copytree
            def add_provenance(src, dst, *args, **kwargs):
                result = original(src, dst, *args, **kwargs)
                if Path(dst).name == 'standards':
                    provenance.write_text('user-owned')
                return result
            with patch.object(playbook.shutil, 'copytree', side_effect=add_provenance):
                with self.assertRaises(OSError):
                    playbook.share(SimpleNamespace(path=project))
            self.assertEqual(provenance.read_text(), 'user-owned')

    def test_replaced_snapshot_stops_before_writing_to_replacement(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            snapshot = project / '.engineering/toolkit'
            original = shutil.copytree
            def replace_snapshot(src, dst, *args, **kwargs):
                result = original(src, dst, *args, **kwargs)
                if Path(dst) == snapshot / 'standards':
                    snapshot.rename(project / '.engineering/original-toolkit')
                    snapshot.mkdir()
                    (snapshot / 'provenance.json').write_text('user-owned')
                return result
            with patch.object(playbook.shutil, 'copytree', side_effect=replace_snapshot):
                with self.assertRaises(OSError):
                    playbook.share(SimpleNamespace(path=project))
            self.assertEqual((snapshot / 'provenance.json').read_text(), 'user-owned')
            self.assertFalse((snapshot / 'skills').exists())

    def test_created_directory_is_reported_if_stat_fails(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            original_stat = Path.stat
            original_mkdir = Path.mkdir
            created = []
            def record_mkdir(path, *args, **kwargs):
                result = original_mkdir(path, *args, **kwargs)
                if path == project / '.engineering':
                    created.append(True)
                return result
            def stat_after_mkdir(path, *args, **kwargs):
                if path == project / '.engineering' and created:
                    raise OSError('simulated stat failure')
                return original_stat(path, *args, **kwargs)
            with patch.object(Path, 'mkdir', record_mkdir), patch.object(Path, 'stat', stat_after_mkdir):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertIn('created directories: .engineering', str(error.exception))
    def test_legacy_conflict_after_preflight_stops_before_next_copy(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            conflict = project / '.claude/skills/engineering-workflow-router/SKILL.md'
            original = shutil.copytree
            copied = []
            def copy_and_conflict(src, dst, *args, **kwargs):
                result = original(src, dst, *args, **kwargs)
                if Path(dst).parent == project / '.engineering/toolkit':
                    copied.append(Path(dst).name)
                    if Path(dst).name == 'standards':
                        conflict.parent.mkdir(parents=True)
                        conflict.write_text('user-owned')
                return result
            with patch.object(playbook.shutil, 'copytree', side_effect=copy_and_conflict):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertEqual(copied, ['standards'])
            self.assertIn('engineering-workflow-router', str(error.exception))
            self.assertEqual(conflict.read_text(), 'user-owned')

    def test_replaced_parent_after_last_link_is_not_success(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            original = Path.symlink_to
            def replace_parent(path, *args, **kwargs):
                result = original(path, *args, **kwargs)
                if path == project / '.claude/skills/engineering-workflow-router':
                    parent = project / '.claude/skills'
                    parent.rename(project / '.claude/skills-moved')
                    parent.write_text('user-owned')
                return result
            with patch.object(Path, 'symlink_to', replace_parent):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertIn('incomplete', str(error.exception).lower())
            self.assertEqual((project / '.claude/skills').read_text(), 'user-owned')

    def test_partial_failure_reports_created_parent_directories(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            with patch.object(Path, 'symlink_to', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertTrue((project / '.agents/skills').is_dir())
            self.assertIn('created directories: .engineering, .agents, .agents/skills', str(error.exception))

    def test_short_name_created_after_preflight_stops_partial_setup(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            alias = project / '.agents/skills/aet-sec/SKILL.md'
            original = shutil.copytree
            injected = []
            def copy_and_add_conflict(src, dst, *args, **kwargs):
                result = original(src, dst, *args, **kwargs)
                if Path(dst).name == 'standards' and not injected:
                    alias.parent.mkdir(parents=True)
                    alias.write_text('user-owned concurrent content')
                    injected.append(True)
                return result
            with patch.object(playbook.shutil, 'copytree', side_effect=copy_and_add_conflict):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertTrue(injected)
            self.assertIn('aet-sec', str(error.exception))
            self.assertIn('incomplete', str(error.exception).lower())
            self.assertEqual(alias.read_text(), 'user-owned concurrent content')
            self.assertFalse((project / '.agents/skills/software-engineering-playbook').exists())
            self.assertTrue((project / '.engineering/toolkit').exists())

    def test_short_name_created_after_last_link_prevents_success_report(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            alias = project / '.claude/skills/aet-docs/SKILL.md'
            original = Path.symlink_to
            def link_and_add_conflict(path, *args, **kwargs):
                result = original(path, *args, **kwargs)
                if path == project / '.claude/skills/engineering-workflow-router':
                    alias.parent.mkdir(parents=True)
                    alias.write_text('user-owned')
                return result
            with patch.object(Path, 'symlink_to', link_and_add_conflict):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            self.assertIn('aet-docs', str(error.exception))
            self.assertIn('.claude/skills/engineering-workflow-router', str(error.exception))
            self.assertEqual(alias.read_text(), 'user-owned')

    def test_non_directory_ancestor_blocks_before_snapshot(self):
        for folder in ('.agents', '.claude'):
            for ancestor in (folder, f'{folder}/skills'):
                with self.subTest(ancestor=ancestor), tempfile.TemporaryDirectory() as tmp:
                    project = Path(tmp)
                    conflict = project / ancestor
                    conflict.parent.mkdir(parents=True, exist_ok=True)
                    conflict.write_text('user-owned ancestor')
                    result = run(ROOT, tmp, 'share', '--path', project)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertEqual(conflict.read_text(), 'user-owned ancestor')
                    self.assertFalse((project / '.engineering/toolkit').exists())

    def test_short_name_conflicts_block_before_any_snapshot(self):
        for folder in ('.agents', '.claude'):
            for name in ('aet-work', 'aet-docs', 'aet-route', 'aet-sec'):
                for kind in ('file', 'directory', 'broken-symlink'):
                    with self.subTest(folder=folder, name=name, kind=kind), tempfile.TemporaryDirectory() as tmp:
                        project = Path(tmp)
                        target = project / folder / 'skills' / name
                        target.parent.mkdir(parents=True)
                        if kind == 'file':
                            target.write_text('user-owned')
                        elif kind == 'directory':
                            target.mkdir()
                            (target / 'marker').write_text('user-owned')
                        else:
                            target.symlink_to('missing-target')
                        result = run(ROOT, tmp, 'share', '--path', project)
                        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                        self.assertIn(name, result.stderr)
                        self.assertFalse((project / '.engineering/toolkit').exists())
                        if kind == 'file':
                            self.assertEqual(target.read_text(), 'user-owned')
                        elif kind == 'directory':
                            self.assertEqual((target / 'marker').read_text(), 'user-owned')
                        else:
                            self.assertTrue(target.is_symlink())

    def test_partial_failure_reports_created_links_without_deleting_them(self):
        from playbook import __main__ as playbook
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            original = Path.symlink_to
            def fail_second_link(path, *args, **kwargs):
                if path.name == 'secure-engineering':
                    raise OSError('simulated link failure')
                return original(path, *args, **kwargs)
            with patch.object(Path, 'symlink_to', fail_second_link):
                with self.assertRaises(OSError) as error:
                    playbook.share(SimpleNamespace(path=project))
            message = str(error.exception)
            self.assertIn('incomplete', message.lower())
            self.assertIn('.engineering/toolkit', message)
            self.assertIn('.agents/skills/software-engineering-playbook', message)
            self.assertTrue((project / '.engineering/toolkit').is_dir())
            self.assertTrue((project / '.agents/skills/software-engineering-playbook').is_symlink())

    def test_shared_project_can_move_and_scaffold(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / 'original'
            old.mkdir()
            result = run(ROOT, tmp, 'share', '--path', old)
            self.assertEqual(result.returncode, 0, result.stderr)
            moved = Path(tmp) / 'moved'
            shutil.move(old, moved)
            toolkit = moved / '.engineering/toolkit'
            provenance = json.loads((toolkit / 'provenance.json').read_text())
            path = 'standards/profiles.yaml'
            self.assertEqual(provenance['files'][path], hashlib.sha256((toolkit / path).read_bytes()).hexdigest())
            for host, folder in [('codex', '.agents'), ('claude', '.claude')]:
                link = moved / folder / 'skills/software-engineering-playbook'
                self.assertEqual(link.resolve(), toolkit / 'adapters' / host / 'software-engineering-playbook')
                self.assertFalse(Path(link.readlink()).is_absolute())
                for skill in ('secure-engineering', 'engineering-workflow-router'):
                    installed = moved / folder / 'skills' / skill
                    self.assertEqual(installed.resolve(), toolkit / 'adapters' / host / skill)
                    self.assertTrue((installed / 'SKILL.md').is_file())
            result = run(toolkit, moved, 'init', '--path', moved, '--profile', 'standard', '--name', 'Shared example', '--sad-mode', 'concise')
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads((moved / '.engineering/project.yaml').read_text())
            self.assertEqual(manifest['standards_path'], '.engineering/toolkit/standards')
            moved_again = Path(tmp) / 'moved-again'
            shutil.move(moved, moved_again)
            result = run(moved_again / '.engineering/toolkit', moved_again, 'audit', '--path', moved_again)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((moved_again / manifest['standards_path']).is_dir())

    def test_existing_skill_is_preserved_and_no_toolkit_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            skill = project / '.claude/skills/software-engineering-playbook/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('existing skill')
            result = run(ROOT, tmp, 'share', '--path', project)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(skill.read_text(), 'existing skill')
            self.assertFalse((project / '.engineering/toolkit').exists())
            self.assertFalse((project / '.agents').exists())

    def test_repeated_share_preserves_project_toolkit(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.assertEqual(run(ROOT, tmp, 'share', '--path', project).returncode, 0)
            marker = project / '.engineering/toolkit/standards/documentation-standard.md'
            contents = marker.read_bytes()
            self.assertEqual(run(ROOT, tmp, 'share', '--path', project).returncode, 2)
            self.assertEqual(marker.read_bytes(), contents)


if __name__ == '__main__':
    unittest.main()
