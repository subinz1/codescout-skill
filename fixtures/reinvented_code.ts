// Reinvented duplicate code written by AI inside a screen component
// This should be flagged by CodeScout as a near-duplicate of existing_utils.ts

export function formatMoney(val: number): string {
  return `$${val.toFixed(2)}`;
}

export function formatRelativeDate(d: Date): string {
  // Exact duplicate name!
  return d.toISOString();
}

export function makeSlug(s: string): string {
  return s.toLowerCase().trim().replace(/\s+/g, '-');
}
