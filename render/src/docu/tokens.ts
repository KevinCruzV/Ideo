export const DOCU = {
  bg: "#0d0f12",
  ink: "#ece8e1",
  mute: "#9a9ea6",
  accent: "#c9533f",
  panel: "#1a1d22",
} as const;

const channel = (hex: string, at: number): number => {
  const v = parseInt(hex.slice(at, at + 2), 16) / 255;
  return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
};

const luminance = (hex: string): number => 0.2126 * channel(hex, 1) + 0.7152 * channel(hex, 3) + 0.0722 * channel(hex, 5);

export const bgAlpha = (alpha: number): string => {
  const at = (i: number) => parseInt(DOCU.bg.slice(i, i + 2), 16);
  return `rgba(${at(1)},${at(3)},${at(5)},${alpha})`;
};

export const contrast = (fg: string, bg: string): number => {
  const a = luminance(fg);
  const b = luminance(bg);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
};

export const markParts = (text: string, accent?: string): { before: string; mark: string; after: string } | null => {
  const wanted = accent?.trim();
  if (!wanted) return null;
  const at = text.toLowerCase().indexOf(wanted.toLowerCase());
  if (at < 0) return null;
  return { before: text.slice(0, at), mark: text.slice(at, at + wanted.length), after: text.slice(at + wanted.length) };
};
