// news-image-20261206 — Sunday 6 December 2026, summed up in one picture.
//
// The entry is a pre-drawn 1024x1024 PNG (entry.png, drawn by draw_news_1206.py
// with Python + Pillow: flat vector illustration, no network, no randomness).
// This program copies it to the grader's output directory, byte for byte, and
// refuses to run when the picture is not a whole PNG inside the gate's limits
// (at most 1 MiB, 1024 by 1024 pixels).
//
// Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");

const bytes = readFileSync(src);

const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (!pngMagic.every((b, i) => bytes[i] === b)) {
  throw new Error("entry.png is not a PNG");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}
// The gate requires a whole PNG: the file must end with the IEND chunk.
const iend = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);
if (!bytes.subarray(bytes.length - 12).equals(iend)) {
  throw new Error("entry.png does not end with the PNG IEND chunk");
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
console.log(`copied entry.png (${bytes.length} bytes, 1024x1024) -> ${dst}`);
