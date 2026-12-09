import test from 'node:test';
import assert from 'node:assert/strict';
import { calculateDiscount, calculateTotal } from '../src/pricing.js';

test('calculateDiscount applies 10% at $100.00 boundary and above', () => {
  assert.equal(calculateDiscount(9999), 0);
  assert.equal(calculateDiscount(10000), 1000);
  assert.equal(calculateTotal(10000), 9000);
});
