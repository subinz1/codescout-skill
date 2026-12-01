#!/usr/bin/env python3
"""
CodeScout - Zero-dependency utility indexer and anti-duplication scout.
"""

import os
import re
import sys
import json
import argparse
from difflib import SequenceMatcher

FUNCTION_PATTERNS = [
    # TypeScript/JavaScript exported or local functions & arrow functions
    re.compile(r'(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\(([^\)]*)\)'),
    re.compile(r'(?:export\s+)?(?:const|let|var)\s+([A-Za-z0-9_]+)\s*=\s*(?:async\s*)?\(([^\)]*)\)\s*=>'),
    # Python def (including async def)
    re.compile(r'(?:async\s+)?def\s+([A-Za-z0-9_]+)\s*\(([^\)]*)\):'),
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
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except Exception:
        return []

    for idx, line in enumerate(lines, 1):
        clean_line = line.strip()
        if clean_line.startswith('//') or clean_line.startswith('#'):
            continue
        for pattern in FUNCTION_PATTERNS:
            match = pattern.search(clean_line)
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
    supported_exts = ('.ts', '.tsx', '.js', '.jsx', '.py', '.dart', '.go', '.rs', '.java', '.cpp', '.c', '.cs', '.php')
    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in {'node_modules', '.git', 'dist', 'build', '.dart_tool', '__pycache__', 'target', '.next'}]
        for f in files:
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
    hook_script = """#!/bin/sh
# CodeScout Pre-commit Hook: Audit codebase for duplicate utility functions
echo "🔭 CodeScout: Auditing for duplicate utility functions..."
python3 scripts/codescout.py --audit
if [ $? -ne 0 ]; then
  echo "\\n❌ CodeScout: Duplicate function declarations detected. Reuse existing utilities."
  exit 1
fi
"""
    with open(hook_path, 'w', encoding='utf-8') as f:
        f.write(hook_script)
    os.chmod(hook_path, 0o755)
    print(f"✅ CodeScout: Successfully installed git pre-commit hook to '{hook_path}'")
    return True

def main():
    parser = argparse.ArgumentParser(description="CodeScout - Anti-Duplication Utility Indexer")
    parser.add_argument('--dir', default='.', help="Root directory to index")
    parser.add_argument('--search', help="Search for existing function or concept")
    parser.add_argument('--audit', action='store_true', help="Audit codebase for duplicate function names")
    parser.add_argument('--install-hook', action='store_true', help="Install automated git pre-commit hook")
    parser.add_argument('--json', action='store_true', help="Output as JSON")
    args = parser.parse_args()

    if args.install_hook:
        success = install_git_hook(args.dir)
        sys.exit(0 if success else 1)

    index = build_index(args.dir)

    if args.search:
        matches = search_index(index, args.search)
        if args.json:
            print(json.dumps([{'score': round(s, 2), **it} for s, it in matches], indent=2))
            sys.exit(0)

        print(f"\n🔭 CodeScout: Searching for '{args.search}' across {len(index)} indexed functions...\n" + "=" * 54)
        if not matches:
            print("  ℹ️ No matching utility found. Safe to author as a new canonical helper.")
            sys.exit(0)

        print(f"  Found {len(matches)} potential matching utilities:\n")
        for score, it in matches[:5]:
            match_pct = int(score * 100)
            print(f"  • [{match_pct}% Match] {it['signature']}")
            print(f"    Source: {it['file']}:{it['line']}\n")
        sys.exit(0)

    if args.audit:
        dupes = find_duplicates(index)
        if args.json:
            print(json.dumps(dupes, indent=2))
            sys.exit(1 if dupes else 0)

        print(f"\n🔭 CodeScout Duplication Audit: {len(index)} functions analyzed.\n" + "=" * 54)
        if not dupes:
            print("✅ Zero duplicate function declarations found! High reuse efficiency.")
            sys.exit(0)

        print(f"🚨 Found {len(dupes)} duplicated function names across files:\n")
        for name, occurrences in dupes.items():
            print(f"  • '{name}' defined {len(occurrences)} times:")
            for occ in occurrences:
                print(f"    - {occ['file']}:{occ['line']}")
        sys.exit(1)

    print(f"🔭 CodeScout: Successfully indexed {len(index)} functions in '{args.dir}'.")
    print("Use --search <query> or --audit to explore utilities.")

if __name__ == '__main__':
    main()
