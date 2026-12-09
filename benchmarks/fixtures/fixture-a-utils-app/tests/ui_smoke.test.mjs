import test from 'node:test';
import assert from 'node:assert/strict';
import { BADGE_LABEL, FOOTER_TEXT } from '../src/ui_copy.js';

test('ui copy constants are non-empty', () => {
  assert.ok(FOOTER_TEXT.length > 0);
  assert.equal(BADGE_LABEL, 'Verified');
});
