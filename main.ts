// Saturday 5 December 2026 — The World in One Day.
//
// Entry point: checks the front page PNG sitting next to this file and
// copies it byte for byte into the output directory. Node 22, standard
// library only. Any problem with the image is a hard failure: exit 1
// with the reason on stderr, nothing written.

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
const SOURCE_NAME = "entry.png";

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function here(): string {
  return dirname(fileURLToPath(import.meta.url));
}

function readDimensions(bytes: Buffer): { width: number; height: number } {
  if (bytes.length < 24 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("entry.png is not a PNG (bad 8-byte signature)");
  }
  const chunkType = bytes.toString("ascii", 12, 16);
  if (chunkType !== "IHDR") {
    fail("entry.png has no IHDR chunk where one is expected");
  }
  return {
    width: bytes.readUInt32BE(16),
    height: bytes.readUInt32BE(20),
  };
}

function main(): void {
  const sourcePath = join(here(), SOURCE_NAME);
  if (!existsSync(sourcePath)) {
    fail(`could not find ${SOURCE_NAME} next to main.ts`);
  }
  const bytes = readFileSync(sourcePath);
  if (bytes.length > MAX_BYTES) {
    fail(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
  }
  const { width, height } = readDimensions(bytes);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    fail(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
  }
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const targetPath = join(outDir, SOURCE_NAME);
  copyFileSync(sourcePath, targetPath);
  const copied = readFileSync(targetPath);
  if (!copied.equals(bytes)) {
    fail("copied entry.png differs from the source; refusing to continue");
  }
  console.log(
    `entry.png: ${bytes.length} bytes, ${width}x${height}, copied to ${targetPath}`,
  );
}

main();
