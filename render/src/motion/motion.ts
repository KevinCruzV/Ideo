import { Easing, interpolate } from "remotion";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const easeOut = Easing.bezier(0.22, 1, 0.36, 1);
export const CLOUD_FRAMES = 46;
export const FLY_FRAMES = 60;
export const DOC_HEAD = 241;
export const DOC_ROW = 54;
export const HEADLINE_WORDS = 3;
export const MOTION_TOP = 380;

export const drawLeft = (frame: number, at: number, length: number): number =>
  interpolate(frame, [at, at + length], [1, 0], { ...clamp, easing: easeOut });

export const reveal = (frame: number, at: number, length: number): number =>
  interpolate(frame, [at, at + length], [0, 1], { ...clamp, easing: easeOut });

export const ringLength = (rx: number, ry: number): number =>
  Math.PI * (3 * (rx + ry) - Math.sqrt((3 * rx + ry) * (rx + 3 * ry)));

export const headlineWords = (text: string): string[] =>
  text
    .replace(/[\u2013\u2014]/g, " ")
    .split(/\s+/)
    .filter((w) => w.length > 0)
    .slice(0, HEADLINE_WORDS);

export const cloudPart = (frame: number): number =>
  interpolate(frame, [0, CLOUD_FRAMES], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

export const flyZoom = (frame: number): number =>
  interpolate(frame, [0, FLY_FRAMES], [0.32, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });

export const docKeyTop = (row: number): number => DOC_HEAD + row * DOC_ROW;

export type Placed = { left: number; top: number; width: number; height: number };

export const coverBox = (size: [number, number], box: Placed): Placed => {
  const scale = Math.max(box.width / size[0], box.height / size[1]);
  const width = size[0] * scale;
  const height = size[1] * scale;
  return { left: box.left + (box.width - width) / 2, top: box.top + (box.height - height) / 2, width, height };
};

export const sizeOf = (value: unknown): [number, number] | null =>
  Array.isArray(value) && value.length === 2 && value.every((v) => typeof v === "number" && Number.isFinite(v) && v > 0)
    ? [value[0] as number, value[1] as number]
    : null;
