# 🔭 CodeScout — Utility Architecture & Reuse Taxonomy

This guide defines how to structure, name, and centralize utilities to avoid code duplication across the codebase.

---

## 1. 🗂️ Canonical Utility Directories

Never bury generic logic inside localized UI or route files. Use these standard directory locations:

| Directory | Purpose | Example Utilities |
|---|---|---|
| `src/utils/` or `lib/utils/` | Pure, stateless functions with zero side-effects | `formatDate`, `formatCurrency`, `slugify` |
| `src/helpers/` | Context-aware helper logic | `authHeaderHelper`, `formValidationHelper` |
| `src/services/` | Stateful clients or database connectors | `apiClient`, `databaseService` |
| `src/hooks/` (React) | Reusable stateful UI lifecycle logic | `useDebounce`, `useMediaQuery` |

---

## 2. 🏷️ Function Naming Conventions

Consistent function naming ensures that CodeScout's fuzzy matcher can immediately pair agent intents with existing utilities:

| Operation | Canonical Prefix | Examples |
|---|---|---|
| Transformation | `format*` | `formatDate`, `formatCompactNumber`, `formatPhone` |
| Parsing | `parse*` | `parseQueryString`, `parseIsoDate`, `parseJsonSafe` |
| Boolean Checks | `is*` or `has*` | `isValidEmail`, `isExpired`, `hasPermission` |
| Mathematical | `calculate*` | `calculateDiscount`, `calculateOdometerDelta` |
| Network / I/O | `fetch*` / `send*` | `fetchUserProfile`, `sendTelemetryEvent` |

---

## 3. 🚫 The 3 Sins of AI Code Duplication

1. **The Private Helper Sin**: Writing a private `function formatDate(...)` inside `ProfileScreen.tsx` because you didn't check `src/utils/date.ts`.
2. **The Near-Duplicate Sin**: Creating `formatDateString()` with identical regex when `formatDate()` already existed in the repo.
3. **The Embedded Logic Sin**: Inlining complex date/currency formatting logic directly into JSX expressions.
