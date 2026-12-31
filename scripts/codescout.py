#!/usr/bin/env python3
"""
CodeScout - Zero-dependency utility indexer and anti-duplication scout.
"""

import os
import re
import sys
import json
import argparse
import shlex
import io
import tokenize
from difflib import SequenceMatcher

FUNCTION_PATTERNS = [
    # TypeScript/JavaScript exported or local functions & arrow functions
    re.compile(r'(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\(([^\)]*)\)'),
    re.compile(r'(?:export\s+)?(?:const|let|var)\s+([A-Za-z0-9_]+)\s*=\s*(?:async\s*)?\(([^\)]*)\)\s*=>'),
    re.compile(r'(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s+)?([A-Za-z_$][A-Za-z0-9_$]*)\s*=>'),
    # Python def (including async def)
    re.compile(r'(?:async\s+)?def\s+([A-Za-z0-9_]+)\s*\(([^\)]*)\)\s*(?:->\s*[^:]+)?\s*:'),
    # Rust fn
    re.compile(r'(?:pub\s+)?fn\s+([A-Za-z0-9_]+)\s*(?:<[^>]*>)?\s*\(([^\)]*)\)'),
    # Go func
    re.compile(r'func\s+(?:(?:\([^\)]*\)\s+)?([A-Za-z0-9_]+))\s*\(([^\)]*)\)'),
    # Dart / Java / C++ / C# methods
    re.compile(r'(?:static\s+|public\s+|private\s+|protected\s+)?(?:[A-Za-z0-9_<>]+\s+)+([A-Za-z0-9_]+)\s*\(([^\)]*)\)\s*(?:async\s*)?\{'),
]

def index_file(file_path: str):
    items = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except (OSError, UnicodeError) as exc:
        raise ValueError(f'Cannot index {file_path}: {exc}') from exc

    python_definitions = None
    if file_path.endswith('.py'):
        python_definitions = {}
        try:
            tokens = tokenize.generate_tokens(io.StringIO(''.join(lines)).readline)
            for token in tokens:
                if token.type == tokenize.NAME and token.string == 'def':
                    python_definitions.setdefault(token.start[0], []).append(token.start[1])
        except (tokenize.TokenError, IndentationError) as exc:
            raise ValueError(f'Cannot index {file_path}: {exc}') from exc

    in_block_comment = False
    for idx, line in enumerate(lines, 1):
        clean_line = line.strip()
        if in_block_comment:
            if '*/' not in clean_line:
                continue
            clean_line = clean_line.split('*/', 1)[1].strip()
            in_block_comment = False
        if clean_line.startswith('/*'):
            if '*/' not in clean_line:
                in_block_comment = True
                continue
            clean_line = clean_line.split('*/', 1)[1].strip()
        if clean_line.startswith('//') or clean_line.startswith('#'):
            continue
        candidates = (
            [FUNCTION_PATTERNS[3].match(line[column:])
             for column in python_definitions.get(idx, [])]
            if python_definitions is not None
            else [pattern.search(clean_line) for pattern in FUNCTION_PATTERNS]
        )
        for match in candidates:
            if match:
                func_name = match.group(1)
                # Ignore test blocks like it, describe, test
                if func_name in {'describe', 'it', 'test', 'expect', 'beforeEach', 'afterEach'}:
                    continue
                params = match.group(2).strip() if len(match.groups()) > 1 else ''
                items.append({
                    'name': func_name,
                    'file': file_path,
                    'line': idx,
                    'signature': f"{func_name}({params})",
                })
                break
    return items

def build_index(root_dir: str):
    index = []
    supported_exts = ('.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.py', '.dart', '.go', '.rs', '.java', '.cpp', '.c', '.cs', '.php')
    for root, dirs, files in os.walk(root_dir):
        dirs[:] = sorted(d for d in dirs if d not in {'node_modules', '.git', '.venv', 'venv', '.tox', 'dist', 'build', '.dart_tool', '__pycache__', 'target', '.next', 'coverage'})
        for f in sorted(files):
            if f.endswith(supported_exts):
                file_path = os.path.join(root, f)
                index.extend(index_file(file_path))
    return index

def tokenize_words(name: str):
    # Splits camelCase, snake_case, and kebab-case into lowercase words
    s1 = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', name)
    words = [w.lower() for w in re.split(r'[-_\s]+', s1) if w]
    return set(words)

def similarity_ratio(a: str, b: str):
    # 1. Exact or normalized string similarity
    norm_a = re.sub(r'([a-z])([A-Z])', r'\1_\2', a).lower().replace('-', '_')
    norm_b = re.sub(r'([a-z])([A-Z])', r'\1_\2', b).lower().replace('-', '_')
    if norm_a == norm_b:
        return 1.0

    seq_score = SequenceMatcher(None, norm_a, norm_b).ratio()

    # 2. Token overlap similarity (e.g. "format date" in "formatRelativeDate")
    tokens_a = tokenize_words(a)
    tokens_b = tokenize_words(b)
    if tokens_a and tokens_b:
        intersection = tokens_a.intersection(tokens_b)
        overlap_score = len(intersection) / len(tokens_a)
        return max(seq_score, overlap_score * 0.95)

    return seq_score

def search_index(index, query: str, threshold: float = 0.5):
    query = query.strip()
    if not query:
        return []
    results = []
    for item in index:
        ratio = similarity_ratio(query, item['name'])
        if query.lower() in item['name'].lower():
            ratio = max(ratio, 0.85)
        if ratio >= threshold:
            results.append((ratio, item))
    results.sort(key=lambda x: x[0], reverse=True)
    return results

def find_duplicates(index):
    by_name = {}
    for item in index:
        by_name.setdefault(item['name'], []).append(item)
    return {name: items for name, items in by_name.items() if len(items) > 1}

def install_git_hook(repo_dir: str = '.'):
    hook_dir = os.path.join(repo_dir, '.git', 'hooks')
    if not os.path.isdir(hook_dir):
        print(f"Error: '.git/hooks' directory not found in '{repo_dir}'. Is this a git repository?")
        return False

    hook_path = os.path.join(hook_dir, 'pre-commit')
    hook_script = f"""#!/bin/sh
# CodeScout Pre-commit Hook: Audit codebase for duplicate utility functions
echo "🔭 CodeScout: Auditing for duplicate utility functions..."
python3 {shlex.quote(os.path.abspath(__file__))} --audit
if [ $? -ne 0 ]; then
  echo "\\n❌ CodeScout: Duplicate function declarations detected. Reuse existing utilities."
  exit 1
fi
"""
    try:
        with open(hook_path, 'x', encoding='utf-8') as f:
            f.write(hook_script)
    except FileExistsError:
        print(f"Error: '{hook_path}' already exists; leaving it unchanged.")
        return False
    os.chmod(hook_path, 0o755)
    print(f"✅ CodeScout: Successfully installed git pre-commit hook to '{hook_path}'")
    return True

class Style:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

def color(text: str, *styles: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    return "".join(styles) + text + Style.RESET

def generate_import_snippet(item: dict, base_dir: str = '.') -> str:
    fpath = item['file'].replace('\\', '/')
    fname = item['name']

    try:
        rel = os.path.relpath(fpath, base_dir).replace('\\', '/')
    except Exception:
        rel = fpath

    if not rel.startswith('.'):
        rel = f"./{rel}"

    if fpath.endswith(('.ts', '.tsx', '.js', '.jsx')):
        clean_path = re.sub(r'\.[tj]sx?$', '', rel)
        return f"import {{ {fname} }} from '{clean_path}';"
    elif fpath.endswith('.py'):
        mod = re.sub(r'^\./', '', rel)
        mod = re.sub(r'\.py$', '', mod).replace('/', '.')
        return f"from {mod} import {fname}"
    elif fpath.endswith('.dart'):
        clean = re.sub(r'^\./', '', rel)
        return f"import '{clean}';"
    return f"// Call {fname} from {rel}"


def parse_args():
    parser = argparse.ArgumentParser(description="CodeScout - Anti-Duplication Utility Indexer")
    parser.add_argument('query', nargs='?', default=None, help="Search query (function name, concept, or keyword)")
    parser.add_argument('path', nargs='?', default=None, help="Directory to index (default: current directory)")
    parser.add_argument('--dir', default='.', help="Alternative flag for root directory to index")
    parser.add_argument('--search', help="Alternative flag for search query")
    parser.add_argument('--audit', action='store_true', help="Audit codebase for duplicate function names")
    parser.add_argument('--install-hook', action='store_true', help="Install automated git pre-commit hook")
    parser.add_argument('--no-color', action='store_true', help="Disable colored output")
    parser.add_argument('--json', action='store_true', help="Output as JSON")
    return parser.parse_args()

def main():
    args = parse_args()
    target_dir = args.path or args.dir
    use_color = not args.no_color and sys.stdout.isatty() and 'NO_COLOR' not in os.environ

    if args.install_hook:
        success = install_git_hook(target_dir)
        sys.exit(0 if success else 1)

    if not os.path.isdir(target_dir):
        print(f"Error: directory does not exist: {target_dir}", file=sys.stderr)
        sys.exit(2)

    try:
        index = build_index(target_dir)
    except ValueError as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(2)
    search_query = args.search or args.query

    if search_query:
        matches = search_index(index, search_query)
        if args.json:
            print(json.dumps([{'score': round(s, 2), **it, 'import_snippet': generate_import_snippet(it, base_dir=target_dir)} for s, it in matches], indent=2))
            sys.exit(0)

        banner = color(f"🔭 CodeScout: Searching for '{search_query}' across {len(index)} indexed functions...", Style.BOLD, Style.CYAN, enabled=use_color)
        print(f"\n{banner}\n" + "=" * 60)

        if not matches:
            msg = color("  ℹ️ No matching indexed utility found. Check the project before adding a helper.\n", Style.GREEN, enabled=use_color)
            print(msg)
            sys.exit(0)

        print(color(f"  Found {len(matches)} matching candidate(s):\n", Style.BOLD, enabled=use_color))
        for score, it in matches[:5]:
            match_pct = int(score * 100)
            score_color = Style.GREEN if match_pct >= 80 else (Style.YELLOW if match_pct >= 60 else Style.CYAN)
            score_badge = color(f"[{match_pct}% Match]", Style.BOLD, score_color, enabled=use_color)
            sig = color(it['signature'], Style.BOLD, Style.WHITE, enabled=use_color)
            source = color(f"{it['file']}:{it['line']}", Style.CYAN, enabled=use_color)
            snippet = color(generate_import_snippet(it, base_dir=target_dir), Style.DIM, enabled=use_color)

            print(f"  • {score_badge} {sig}")
            print(f"    Source: {source}")
            print(f"    Import: {snippet}\n")
        sys.exit(0)

    if args.audit:
        dupes = find_duplicates(index)
        if args.json:
            print(json.dumps(dupes, indent=2))
            sys.exit(1 if dupes else 0)

        banner = color(f"🔭 CodeScout Duplication Audit: {len(index)} functions analyzed.", Style.BOLD, Style.CYAN, enabled=use_color)
        print(f"\n{banner}\n" + "=" * 60)

        if not dupes:
            print(color("✅ Zero duplicate function declarations found! High reuse efficiency.\n", Style.BOLD, Style.GREEN, enabled=use_color))
            sys.exit(0)

        print(color(f"🚨 Found {len(dupes)} duplicated function names across files:\n", Style.BOLD, Style.RED, enabled=use_color))
        for name, occurrences in dupes.items():
            print(f"  • {color(name, Style.BOLD, Style.WHITE, enabled=use_color)} defined {len(occurrences)} times:")
            for occ in occurrences:
                loc_str = f"{occ['file']}:{occ['line']}"
                print(f"    - {color(loc_str, Style.CYAN, enabled=use_color)}")
        print()
        sys.exit(1)

    # Interactive / Zero-arg helper
    if sys.stdout.isatty() and not args.json:
        dupes = find_duplicates(index)
        banner = color(f"🔭 CodeScout: Indexed {len(index)} functions in '{target_dir}'", Style.BOLD, Style.CYAN, enabled=use_color)
        print(f"\n{banner}")
        if dupes:
            print(color(f"⚠️ Note: {len(dupes)} duplicate function names found. Run `codescout --audit` to inspect.", Style.YELLOW, enabled=use_color))
        else:
            print(color("✅ No duplicate names found in indexed declarations.", Style.GREEN, enabled=use_color))
        
        prompt = color("\nEnter a function name or concept to scout (or press Enter to exit): ", Style.BOLD, Style.WHITE, enabled=use_color)
        try:
            user_input = input(prompt).strip()
            if user_input:
                matches = search_index(index, user_input)
                print()
                if not matches:
                    print(color("  ℹ️ No matching indexed utility found. Check the project before adding a helper.\n", Style.GREEN, enabled=use_color))
                else:
                    for score, it in matches[:5]:
                        match_pct = int(score * 100)
                        score_color = Style.GREEN if match_pct >= 80 else Style.YELLOW
                        print(f"  • {color(f'[{match_pct}% Match]', Style.BOLD, score_color, enabled=use_color)} {it['signature']}")
                        print(f"    Source: {it['file']}:{it['line']}")
                        print(f"    Import: {generate_import_snippet(it, base_dir=target_dir)}\n")
        except (EOFError, KeyboardInterrupt):
            print()
    else:
        print(f"🔭 CodeScout: Successfully indexed {len(index)} functions in '{target_dir}'.")
        print("Usage: codescout <query> or codescout --audit")
    sys.exit(0)

if __name__ == '__main__':
    main()

