// news-image-20261205 entrypoint (Node 22, standard library only).
//
// The entry is the PNG sitting next to this file (entry.png, rendered by
// render.py). This program copies it into the output directory the grader
// reads from: /output by default, or $MAKEFUN_OUTPUT_DIR when set.
// Local check:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Before copying, the picture is measured against the gate limits
// (at most 1 MiB, at most 1024 by 1024 pixels). Anything past a limit is
// named on stderr and the copy does not happen, so a bad picture fails
// loudly here instead of silently scoring zero in the gate.

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

const bytes = readFileSync(source);

// PNG dimensions live in the IHDR chunk: width at offset 16, height at 20,
// both big-endian 32-bit values.
function pngSize(buf: Buffer): { width: number; height: number } | null {
  if (buf.length < 24) return null;
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (!magic.every((v, i) => buf[i] === v)) return null;
  if (buf.toString('ascii', 12, 16) !== 'IHDR') return null;
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

const size = pngSize(bytes);
const problems: string[] = [];
if (bytes.length > MAX_BYTES) problems.push(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
if (size === null) problems.push('entry.png is not a PNG whose size can be read');
else if (size.width > MAX_SIDE || size.height > MAX_SIDE) problems.push(`entry.png is ${size.width}x${size.height} (max ${MAX_SIDE}x${MAX_SIDE})`);
if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: refusing to copy: ${p}`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
// The copy is byte-for-byte the shipped PNG, so two runs of this program
// always write identical bytes (the grader runs it twice and compares).
const written = readFileSync(target);
if (!written.equals(bytes)) {
  console.error('main.ts: copied bytes differ from entry.png');
  process.exit(1);
}
console.log(`main.ts: copied entry.png (${bytes.length} bytes, ${size!.width}x${size!.height}) to ${target}`);
