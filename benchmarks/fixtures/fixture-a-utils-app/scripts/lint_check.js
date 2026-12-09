import { execFileSync } from 'node:child_process';
import { readdirSync } from 'node:fs';
import { join } from 'node:path';

const roots = ['src', 'tests', 'scripts'];
for (const dir of roots) {
  for (const name of readdirSync(dir)) {
    if (name.endsWith('.js') || name.endsWith('.mjs')) {
      execFileSync(process.execPath, ['--check', join(dir, name)], { stdio: 'inherit' });
    }
  }
}
console.log('lint_check: OK');
