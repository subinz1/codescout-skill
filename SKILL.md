---
name: codescout
description: Enforce reuse-first codebase exploration to prevent duplicate functions and utilities.
version: 1.0.0
author: Subin George
tags:
  - anti-duplication
  - code-reuse
  - dry
  - refactoring
  - architecture
  - quality
---

# CodeScout: The Anti-Duplication & Reuse-First Codebase Scout

## 🎯 Purpose & Scope
AI agents working in localized contexts repeatedly reinvent common utilities (date formatters, currency parsers, HTTP fetchers, regex matchers) because they don't inspect existing codebase assets. This has caused an 800% spike in code duplication across enterprise repositories.

CodeScout enforces the **"Scout First, Code Second"** discipline.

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
python3 scripts/codescout.py --search "<function-name-or-concept>"
```
*Example*:
`python3 scripts/codescout.py --search "formatDate"`
`python3 scripts/codescout.py --search "currency"`

### Step 2: The Decision Fork
* **Scenario A: Matching Utility Exists (Similarity >= 60%)**
  - **MANDATORY**: Import the existing utility.
  - Do NOT write a private duplicate in your current file.
  - If the existing utility lacks a slight edge-case feature, extend the canonical utility rather than creating a competing copy.

* **Scenario B: No Utility Exists**
  - Do NOT bury generic logic inline inside deep component or handler files.
  - Place the new function in the project's canonical utility folder (`src/utils/`, `lib/utils/`, or `helpers/`).
  - Export it with clean documentation and TypeScript/type annotations so future agent sessions discover it.

---

## 🛠️ Verification & Pre-Commit Commands
Run CodeScout to verify repository utility health or install automated prevention:
```bash
# 1. Search for existing utilities before authoring duplicates
python3 scripts/codescout.py --search "<function-or-concept>"

# 2. Audit codebase for duplicated function declarations
python3 scripts/codescout.py --audit

# 3. Install automated git pre-commit hook into your repo
python3 scripts/codescout.py --install-hook
```
If duplicates are discovered, merge them into the canonical source of truth.
