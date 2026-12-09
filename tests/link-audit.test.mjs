// The link auditor must stay runnable and must be wired into the production build.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const root = new URL('..', import.meta.url).pathname;

test('netlify build runs the internal-link audit', () => {
  const toml = readFileSync(join(root, 'netlify.toml'), 'utf8');
  assert.match(toml, /scripts\/audit_links\.py/, 'audit_links.py must run in the build');
});

test('audit script and visual-pending manifest exist', () => {
  assert.ok(existsSync(join(root, 'scripts', 'audit_links.py')));
  assert.ok(existsSync(join(root, 'content', 'visual-pending.json')),
    'visual-pending.json records assets deferred to the image phase');
});
