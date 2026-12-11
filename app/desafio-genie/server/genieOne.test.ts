import { describe, expect, it } from 'vitest';
import { mesBrasilia } from './genieOne';

describe('mesBrasilia', () => {
  it('keeps the evening of the last day in its own month (UTC-3)', () => {
    expect(mesBrasilia(Date.parse('2026-12-01T01:30:00Z'))).toBe('2026-11');
    expect(mesBrasilia(Date.parse('2026-12-01T03:30:00Z'))).toBe('2026-12');
  });
});
