import { mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const PNG_SIGNATURE = [137, 80, 78, 71, 13, 10, 26, 10];

const crcTable = new Uint32Array(256);
for (let n = 0; n < 256; n += 1) {
  let c = n;
  for (let k = 0; k < 8; k += 1) {
    c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  }
  crcTable[n] = c >>> 0;
}

function crc32(bytes: Uint8Array): number {
  let crc = 0xffffffff;
  for (const byte of bytes) {
    crc = crcTable[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function readU32(bytes: Uint8Array, offset: number): number {
  return ((bytes[offset] << 24) | (bytes[offset + 1] << 16) | (bytes[offset + 2] << 8) | bytes[offset + 3]) >>> 0;
}

function validatePng(bytes: Uint8Array): void {
  if (bytes.length > MAX_BYTES) {
    throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
  }
  if (bytes.length < PNG_SIGNATURE.length) {
    throw new Error("entry.png is too short to be a PNG");
  }
  for (let i = 0; i < PNG_SIGNATURE.length; i += 1) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      throw new Error("entry.png does not start with the PNG signature");
    }
  }

  let offset = PNG_SIGNATURE.length;
  let sawIhdr = false;
  let sawIdat = false;
  let sawIend = false;
  while (offset < bytes.length) {
    if (offset + 12 > bytes.length) {
      throw new Error("entry.png ends inside a PNG chunk header");
    }
    const length = readU32(bytes, offset);
    const typeStart = offset + 4;
    const dataStart = typeStart + 4;
    const dataEnd = dataStart + length;
    const crcEnd = dataEnd + 4;
    if (crcEnd > bytes.length) {
      throw new Error("entry.png ends inside a PNG chunk");
    }
    const type = String.fromCharCode(bytes[typeStart], bytes[typeStart + 1], bytes[typeStart + 2], bytes[typeStart + 3]);
    const expectedCrc = readU32(bytes, dataEnd);
    const actualCrc = crc32(bytes.subarray(typeStart, dataEnd));
    if (actualCrc !== expectedCrc) {
      throw new Error(`entry.png has a bad CRC in chunk ${type}`);
    }
    if (!sawIhdr) {
      if (type !== "IHDR" || length !== 13) {
        throw new Error("entry.png does not start with a valid IHDR chunk");
      }
      const width = readU32(bytes, dataStart);
      const height = readU32(bytes, dataStart + 4);
      if (width !== 1024 || height !== 1024) {
        throw new Error(`entry.png is ${width}x${height}, not 1024x1024`);
      }
      const bitDepth = bytes[dataStart + 8];
      const colorType = bytes[dataStart + 9];
      const compression = bytes[dataStart + 10];
      const filter = bytes[dataStart + 11];
      const interlace = bytes[dataStart + 12];
      if (![1, 2, 4, 8, 16].includes(bitDepth) || ![0, 2, 3, 4, 6].includes(colorType) || compression !== 0 || filter !== 0 || interlace > 1) {
        throw new Error("entry.png has invalid IHDR fields");
      }
      sawIhdr = true;
    }
    if (type === "IDAT") {
      sawIdat = true;
    }
    if (type === "IEND") {
      sawIend = true;
      offset = crcEnd;
      break;
    }
    offset = crcEnd;
  }
  if (!sawIhdr || !sawIdat || !sawIend) {
    throw new Error("entry.png is missing IHDR, IDAT or IEND");
  }
  if (offset !== bytes.length) {
    throw new Error("entry.png has trailing bytes after IEND");
  }
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const bytes = readFileSync(source);
validatePng(bytes);

const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(outputDir, { recursive: true });
const tempPath = join(outputDir, `.entry-${process.pid}.tmp`);
try {
  writeFileSync(tempPath, bytes);
  renameSync(tempPath, join(outputDir, "entry.png"));
} catch (error) {
  rmSync(tempPath, { force: true });
  throw error;
}
