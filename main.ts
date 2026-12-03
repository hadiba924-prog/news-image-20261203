// main.ts — news-image-20261203 entry point (Node 22, standard library only).
//
// Copies the front-page image entry.png shipped beside this file into the
// output directory and verifies the copy. The copy is byte-for-byte, so two
// runs always write identical output.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const outPath = join(outDir, "entry.png");

// Read the shipped image once and fingerprint it.
const bytes = readFileSync(sourcePath);
const sha256 = createHash("sha256").update(bytes).digest("hex");

// The file must be a whole PNG or JPEG: check its magic bytes. (The image is
// stored as JPEG bytes under the .png name, which the rules allow — the
// first bytes, not the name, decide the format.)
const isPng = bytes[0] === 0x89 && bytes[1] === 0x50 && bytes[2] === 0x4e && bytes[3] === 0x47;
const isJpeg = bytes[0] === 0xff && bytes[1] === 0xd8 && bytes[2] === 0xff;
if (!isPng && !isJpeg) {
  throw new Error("entry.png is neither a PNG nor a JPEG (bad magic bytes)");
}
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}

// Write the exact same bytes to the output directory.
mkdirSync(outDir, { recursive: true });
copyFileSync(sourcePath, outPath);

// Verify the copy: same size, same SHA-256, same magic bytes.
const written = readFileSync(outPath);
const writtenHash = createHash("sha256").update(written).digest("hex");
if (written.length !== bytes.length || writtenHash !== sha256) {
  throw new Error("output copy does not match the shipped entry.png");
}

console.log(`wrote ${outPath} (${written.length} bytes, sha256 ${writtenHash})`);
console.log(`source size on disk: ${statSync(sourcePath).size} bytes`);
