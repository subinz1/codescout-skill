# 📋 CodeScout — Roadmap & Tomorrow's Action Items

## ✅ Phase 1: Core Architecture (Today)
- [x] Initial project setup & directory structure
- [x] Universal `SKILL.md` specification compliant with Claude Code, Cursor, and Cline
- [x] Zero-dependency AST/Regex function indexer and fuzzy matcher (`scripts/codescout.py`)
- [x] Code reuse taxonomy and canonical directory conventions (`references/REUSE_TAXONOMY.md`)
- [x] Real-world fixtures: `fixtures/existing_utils.ts` vs `fixtures/reinvented_code.ts`
- [x] Automated unit test suite verifying utility indexing and similarity matching (`tests/test_codescout.py`)

## 🚀 Phase 2: Advanced Features (Tomorrow's Sprint)
- [ ] Embedding-based semantic similarity search using on-device local vector cache
- [ ] Git pre-commit hook that warns when a PR adds a function with 90%+ similarity to an existing utility
- [ ] Automated deduplication refactorer (`codescout merge --source A --target B`)
- [ ] VS Code language server extension for live "Existing Utility Found" tooltip hints
