"""Read-only project-scoped toolkit plan and diagnostics."""
import sys
if sys.version_info < (3, 11):
    sys.exit('error: Python 3.11 or newer is required; try python3.11 -B -m manager')

import argparse
import json
from . import content, core, lock


def main():
    parser = argparse.ArgumentParser(description='Inspect project toolkit state and report an incomplete, blocked installation plan')
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('plan', 'doctor'):
        command = sub.add_parser(name)
        command.add_argument('--path', required=True, help='Existing project directory')
        command.add_argument('--agent', required=True, help='codex, claude, or codex,claude')
        command.add_argument('--profile', required=True, choices=('lean', 'standard', 'business-critical'))
        command.add_argument('--scope', default='project', choices=('project',))
        command.add_argument('--check-lock', action='store_true', help='Include offline lockfile checks; blocks if evidence is unverified')
    check = sub.add_parser('check-lock', help='Inspect project lockfile offline')
    check.add_argument('--path', required=True, help='Existing project directory')
    compare = sub.add_parser('check-content', help='Compare bounded local content with a supplied digest')
    compare.add_argument('--path', required=True, help='Existing project directory')
    compare.add_argument('--content', required=True, help='Directory relative to project root')
    compare.add_argument('--expected-sha256', required=True, help='Expected tree digest')
    locked = sub.add_parser('check-locked-content', help='Compare content against a selected lock entry')
    locked.add_argument('--path', required=True, help='Existing project directory')
    locked.add_argument('--content', required=True, help='Directory relative to project root')
    locked.add_argument('--provider', required=True, help='Provider ID in the lockfile')
    locked.add_argument('--agent', required=True, choices=('codex', 'claude'))
    args = parser.parse_args()
    try:
        if args.command == 'check-lock':
            result = lock.check(args.path)
        elif args.command == 'check-content':
            result = content.check(args.path, args.content, args.expected_sha256)
        elif args.command == 'check-locked-content':
            result = lock.check_content(args.path, args.content, args.provider, args.agent)
        else:
            hosts = args.agent.split(',')
            result = core.plan(args.path, hosts, args.profile) if args.command == 'plan' else core.doctor(args.path, hosts, args.profile)
            if args.check_lock:
                result['lockfile'] = lock.check(args.path, core.CANDIDATES, hosts)
                result['decision'] = 'BLOCKED'
        print(json.dumps(result, indent=2))
        return 1 if result['decision'] == 'BLOCKED' else 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
