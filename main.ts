// Entry program for make.fun bounty news-image-20261127.
// Copies the pre-rendered entry.png into the output directory and
// verifies it is a whole PNG within the size gates (<= 1 MiB,
// <= 1024x1024). Node standard library only; no network.
// Deterministic: the same bytes are written on every run.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

const png = readFileSync(join(here, "entry.png"));

// Gate 1: PNG magic bytes.
const MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
for (let i = 0; i < MAGIC.length; i++) {
  if (png[i] !== MAGIC[i]) throw new Error("entry.png is not a PNG");
}

// Gate 2: size limit.
if (png.length > MAX_BYTES) {
  throw new Error(`entry.png is ${png.length} bytes, over ${MAX_BYTES}`);
}

// Gate 3: IHDR dimensions (big-endian uint32 at offsets 16 and 20).
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width > MAX_DIM || height > MAX_DIM) {
  throw new Error(`entry.png is ${width}x${height}, over ${MAX_DIM}x${MAX_DIM}`);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, "entry.png"), png);
console.log(`entry.png ok: ${width}x${height}, ${png.length} bytes -> ${outDir}`);
