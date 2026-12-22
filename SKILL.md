---
name: codescout
description: Find existing project utilities when implementing or reviewing potentially duplicated functionality.
license: MIT
metadata:
  author: Subin George
  version: "1.0.0"
  tags: anti-duplication, code-reuse, dry, refactoring, architecture, quality
---

# CodeScout: The Anti-Duplication & Reuse-First Codebase Scout

## 🎯 Purpose & Scope
CodeScout helps find existing utilities before adding similar functionality.
Its name-based search is heuristic and may miss a match or return an unrelated
one; inspect signatures, behavior, and tests before deciding to reuse code.

---

## ⚡ Activation Triggers
Activate this skill whenever:
- Planning to author a new helper function, calculation, formatter, or utility.
- Writing data parsing, date manipulation, string transformations, or API client logic.
- Refactoring or reviewing code for DRY (Don't Repeat Yourself) compliance.

---

## 🔭 The CodeScout Protocol

### Step 1: Scout Before Coding
Before writing any function that performs common logic, search the project index:
```bash
python3 /path/to/codescout/scripts/codescout.py --search "<function-name-or-concept>" --dir <project-path>
```
*Example*:
For example, search for `formatDate` or `currency`.

### Step 2: The Decision Fork
* **Scenario A: A candidate exists**
  - Check its contract, dependencies, and suitability. Reuse or extend it only
    when it serves the requested behavior and preserves the project's design.

* **Scenario B: No Utility Exists**
  - Follow the project's existing conventions. A small helper used once may
    belong beside its caller instead of in a shared utilities directory.

---

## 🛠️ Verification & Pre-Commit Commands
Run CodeScout to verify repository utility health or install automated prevention:
```bash
# 1. Search for existing utilities before authoring duplicates
python3 /path/to/codescout/scripts/codescout.py --search "<function-or-concept>" --dir <project-path>

# 2. Audit codebase for duplicated function declarations
python3 /path/to/codescout/scripts/codescout.py --audit --dir <project-path>
```
Duplicate names do not necessarily mean duplicate behavior. Review candidates
before changing them. Install a Git hook only when requested; the installer
leaves an existing hook untouched.
