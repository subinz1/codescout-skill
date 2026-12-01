# 🔭 CodeScout — The Anti-Duplication & Reuse-First Codebase Scout

**CodeScout** is an open-standard Agent Skill (`SKILL.md`) that eliminates the **8x code duplication explosion** in AI-assisted development. It forces coding agents to explore and index existing utilities, formatters, and wrappers before authoring new functions.

---

## 🚨 The Bottleneck CodeScout Solves

A recent GitClear study analyzing 211M lines of code revealed that **duplicate code lines have surged by over 800%** since the widespread adoption of AI coding tools:
* **Session Amnesia**: Because agents work on localized tasks, they are blind to existing helpers living in sibling directories.
* **The Reinvention Trap**: When an agent needs to format a date, currency, slug, or handle a JWT token, it writes a brand new helper function from scratch. Over a few months, teams end up with 14 slightly different date formatters and 6 HTTP client wrappers scattered across the repository.
* **Maintenance Nightmare**: When a business rule changes (e.g. a date format or currency symbol), bugs appear because half the code uses `formatDate` from `utils/date.ts` and the other half uses a private copy from `feature-x/helper.ts`.

---

## ⚡ How CodeScout Works

1. **Mandatory "Scout Before Coding" Protocol**:
   - Before writing any new utility function, the agent is required to run CodeScout.
2. **Instant Semantic Function Indexing**:
   - Analyzes TypeScript, JavaScript, Python, Dart, and Go files to index all exported functions, methods, and classes.
3. **Similarity Search & Reuse Recommendation**:
   - Compares the proposed function name/purpose against the project's utility index.
   - If a matching helper exists, CodeScout provides the exact import path and signature, forcing the agent to import rather than reinvent.


---

## 🚀 Quick Install & Usage

### 1. Claude Code
Install into your project's local skills directory:
```bash
git clone https://github.com/subinz1/codescout-skill.git .claude/skills/codescout
```

### 2. Cursor / Codex CLI / Cline
Copy `SKILL.md` into your project's `.cursor/rules/`, `.cursor/skills/`, or root directory.

### 3. Standalone Codebase Scout
Search for existing functions before coding:
```bash
python3 scripts/codescout.py --search "formatDate"
```
Audit the repository for duplicate function definitions:
```bash
python3 scripts/codescout.py --audit
```

---

## 📄 License
MIT © [Subin George](https://github.com/subinz1)

