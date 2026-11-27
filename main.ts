// The World in One Day — Friday, 27 November 2026.
//
// The entry is one image that sums up the day's world news: a newspaper
// front page with the lead story (Houthis strike Saudi Arabia's Ras Tanura
// refinery as oil tops $95) and six more verified stories from the day.
// The finished image is committed in this repo as entry.png; the program
// copies it byte-for-byte to the output directory, so both runs write
// identical bytes. No network, no randomness.
//
// Usage: node main.ts
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);
// Fail loudly if the copy is not byte-complete: the gate rejects a
// truncated image, and a silent short write would waste the entry.
const srcBytes = statSync(src).size;
const dstBytes = statSync(dst).size;
if (srcBytes !== dstBytes) {
  throw new Error(`entry.png copy incomplete: ${dstBytes} of ${srcBytes} bytes`);
}
console.log(`wrote entry.png (${dstBytes} bytes)`);
