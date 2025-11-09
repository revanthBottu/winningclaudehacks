#!/usr/bin/env node
import { rmSync, mkdirSync, cpSync, existsSync } from 'fs';
import { join } from 'path';

const root = process.cwd();
const dist = join(root, 'dist');
const dest = join(root, 'extension', 'app');

if (!existsSync(dist)) {
  console.error('No dist directory found. Run `npm run build` first.');
  process.exit(1);
}

try {
  // remove destination if exists
  rmSync(dest, { recursive: true, force: true });
  mkdirSync(dest, { recursive: true });
  // copy dist -> dest
  cpSync(dist, dest, { recursive: true });
  console.log('Copied', dist, '->', dest);
  process.exit(0);
} catch (err) {
  console.error('Failed to copy dist to extension/app:', err);
  process.exit(2);
}
