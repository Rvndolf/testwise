import test from 'node:test';
import assert from 'node:assert/strict';
import { formatCurrency, formatIsoDate, formatPercent } from '../src/formatters.js';

test('formatCurrency formats cents', () => {
  assert.equal(formatCurrency(1250), '$12.50');
  assert.equal(formatCurrency(0), '$0.00');
});

test('formatIsoDate formats UTC date', () => {
  assert.equal(formatIsoDate(new Date('2026-03-05T12:00:00Z')), '2026-03-05');
});

test('formatPercent rounds percentage', () => {
  assert.equal(formatPercent(0.156), '16%');
});
