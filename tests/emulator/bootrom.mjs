// Fetches the RP2040 boot ROM once and caches it in build/. It is not stored in this repository because parts of it
// carry their own licence. The checksum means a changed or tampered download is refused.
import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';

const URL_B1 = 'https://github.com/raspberrypi/pico-bootrom-rp2040/releases/download/b1/b1.elf';
const SHA256 = '53b2723b590207c678c5a52c095e9150d2afa60e7f66a1c26d188ff59d29c778';
const CACHE = new URL('../../build/bootrom-b1.elf', import.meta.url);
const ROM_BYTES = 16 * 1024;
const ELF_LOADABLE = 1;

const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

async function cachedElf() {
  const cached = await readFile(CACHE).catch(() => null);
  if (cached && sha256(cached) === SHA256) return cached;

  const response = await fetch(URL_B1);
  if (!response.ok) throw new Error(`Could not download the RP2040 boot ROM (${response.status}) from ${URL_B1}`);
  const fresh = Buffer.from(await response.arrayBuffer());
  if (sha256(fresh) !== SHA256) throw new Error('The downloaded boot ROM does not match its known checksum');
  await mkdir(new URL('.', CACHE), { recursive: true });
  await writeFile(CACHE, fresh);
  return fresh;
}

// The ROM image is whatever the ELF file loads into the first 16 KB of memory.
function imageFromElf(elf) {
  const view = new DataView(elf.buffer, elf.byteOffset, elf.byteLength);
  const [tableAt, entrySize, entries] = [view.getUint32(28, true), view.getUint16(42, true), view.getUint16(44, true)];
  const rom = new Uint8Array(ROM_BYTES);
  for (let i = 0; i < entries; i++) {
    const entry = tableAt + i * entrySize;
    const [type, offset, address, size] = [0, 4, 12, 16].map((at) => view.getUint32(entry + at, true));
    if (type === ELF_LOADABLE && address + size <= ROM_BYTES) rom.set(elf.subarray(offset, offset + size), address);
  }
  return new Uint32Array(rom.buffer);
}

export async function loadBootrom() {
  return imageFromElf(await cachedElf());
}
