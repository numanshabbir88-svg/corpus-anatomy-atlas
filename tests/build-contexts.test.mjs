import test from 'node:test';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

test('preview and production metadata policies', () => {
  const root = fileURLToPath(new URL('..', import.meta.url));
  execFileSync('python3', ['tests/test_build_contexts.py'], { cwd: root, stdio: 'pipe' });
});
