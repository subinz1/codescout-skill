# 🔭 CodeScout — The Anti-Duplication & Reuse-First Codebase Scout

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Standard: SKILL.md](https://img.shields.io/badge/Standard-SKILL.md-purple.svg)](https://agentskills.io)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero-emerald.svg)](#zero-dependencies)
[![Compatible: Claude Code | Cursor | Codex | Cline](https://img.shields.io/badge/Agents-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Cline-black.svg)](#-universal-agent-installation)

**CodeScout** is an Agent Skill (`SKILL.md`) and name-based indexer that helps find existing utilities before adding similar functionality.

---

## 🚨 The Bottleneck

Similar helpers can be difficult to discover in a large project. CodeScout
searches indexed declaration names and identifies repeated names as candidates
for review. Similar names do not necessarily mean equivalent behavior.

---

## 💻 Quickstart & Terminal Scout

Scout existing utilities before authoring duplicate code with zero configuration:

```bash
# 1. Scout for an existing function or concept
$ codescout "formatDate"

# 2. Scout inside a specific folder
$ codescout "currency" src/utils/

# 3. Interactive scout mode (indexes repository and prompts for queries)
$ codescout

# 4. Audit entire repository for duplicated function declarations
$ codescout --audit

# 5. Install automated pre-commit hook
$ codescout --install-hook
```

```
🔭 CodeScout: Searching for 'formatDate' across 128 indexed functions...
============================================================
  Found 2 matching candidate(s):

  • [95% Match] formatRelativeDate(date: Date)
    Source: src/utils/format.ts:8
    Import: import { formatRelativeDate } from './src/utils/format';

  • [80% Match] parseIsoDateString(iso: string)
    Source: src/utils/date.ts:14
    Import: import { parseIsoDateString } from './src/utils/date';
  • 'formatRelativeDate' defined 2 times:
    - src/utils/format.ts:8
    - src/screens/UserProfile.tsx:42
```

---

## 🔭 The CodeScout Protocol

1. **Scout**: Search the project index for a relevant name or concept.
2. **Inspect**: Compare candidate behavior, tests, and dependencies; a score is not proof of equivalence.
3. **Choose**: Reuse suitable code or follow the project's conventions for a new helper.

---

## 🚀 Universal Agent Installation

### 1. Claude Code
Install directly into your project's skills directory:
```bash
git clone https://github.com/subinz1/codescout-skill.git .claude/skills/codescout
```

### 2. Cursor
Copy `SKILL.md` into `.cursor/rules/` or add to project rules.

### 3. Codex CLI & Cline
Clone into `.codex/skills/` or reference `SKILL.md` in your agent prompt.

### 4. Git Pre-Commit Hook
From the target repository, install a hook with the path to the skill:
```bash
python3 /path/to/codescout/scripts/codescout.py --install-hook
```
The installer leaves an existing hook unchanged.

### 5. GitHub Actions CI
```yaml
name: CodeScout Duplication Audit
on: [pull_request]
jobs:
  codescout:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/checkout@v4
        with:
          repository: subinz1/codescout-skill
          path: .codescout-skill
      - run: python3 .codescout-skill/scripts/codescout.py --audit --dir src/
```

---

## ⚡ Zero Dependencies

CodeScout uses the Python standard library and regular expressions to index
declarations. It is not a full AST parser and can miss declarations or return
false matches.

---

## 📂 Repository Structure

```
codescout-skill/
├── SKILL.md                      # Universal Agent Skill specification
├── scripts/
│   └── codescout.py              # Zero-dependency function indexer & fuzzy scout
├── references/
│   └── REUSE_TAXONOMY.md         # Canonical utility directory patterns & DRY guide
├── fixtures/
│   ├── existing_utils.ts         # Shared canonical utilities
│   └── reinvented_code.ts        # Duplicate function reinvention example
├── tests/
│   └── test_codescout.py         # Automated unit test suite
├── package.json
├── LICENSE                       # MIT License
└── TODO.md                       # Phase 2 roadmap (vector embedding cache, auto-merge)
```

---

## 📄 License
MIT © [Subin George](https://github.com/subinz1)


