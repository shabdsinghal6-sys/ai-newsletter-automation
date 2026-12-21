"""Heuristic credential and dependency check for release files. Never print matches."""
import ast
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
PATTERN = re.compile(
    r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|'
    r'\b(?:gh[pousr]_|github_pat_|sk-|AKIA)[a-zA-Z0-9_-]{16,}|'
    r'(?i:\b(?:api[_-]?key|password|secret|token)\s*[:=]\s*["\x27]?[\w/+.-]{10,})'
)


def inspect(path):
    if path.is_symlink() or path.stat().st_size > 500000:
        raise ValueError('unsafe release entry')
    text=path.read_text(encoding='utf-8')
    if PATTERN.search(text):
        raise ValueError('possible credential')
    if path.suffix=='.py':
        for node in ast.walk(ast.parse(text)):
            if isinstance(node,ast.Import):
                modules=[name.name for name in node.names]
            elif isinstance(node,ast.ImportFrom) and not node.level:
                modules=[node.module]
            else:
                continue
            for name in modules:
                if name.split('.')[0] not in sys.stdlib_module_names | {'newsletter','audit','doctor'}:
                    raise ValueError('unreviewed import')


def main():
    paths=[]
    for path in ROOT.rglob('*'):
        relative=path.relative_to(ROOT)
        if set(relative.parts) & {'.git','runtime','__pycache__'}:
            continue
        if path.is_symlink():
            raise ValueError('symlink')
        if path.is_dir() or relative.as_posix()=='history.bundle':
            continue
        if path.suffix not in ('.py','.md','.json','.txt') and path.name!='.gitignore':
            raise ValueError('unexpected file')
        inspect(path)
        paths.append(path)
    print(f'Checked {len(paths)} text files. No pattern hits or unreviewed absolute imports.')


if __name__=='__main__':
    main()
