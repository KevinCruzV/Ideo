import { Fit, fitText, glue } from "../text/fit";

export const CAR_W = 1080;
export const CAR_H = 1350;
export const SAFE_X = 60;
export const MARGIN_X = 96;
export const TEXT_W = CAR_W - 2 * MARGIN_X;
export const TOP = 72;
export const FOOT = 64;
export const COVER_TITLE_BOTTOM = 1190;
export const COVER_TITLE_MAX = 88;
export const COVER_TITLE_MIN = 48;
export const COVER_TITLE_LINE = 1.08;
export const SERIF_EM = 0.92;

export const coverTitleFit = (title: string): Fit =>
  fitText(title, { maxWidth: TEXT_W * SERIF_EM, maxLines: 3, max: COVER_TITLE_MAX, min: COVER_TITLE_MIN });

export const bannerFit = (title: string): Fit =>
  fitText(title.toUpperCase(), { maxWidth: (TEXT_W - 40) * 0.82, maxLines: 4, max: 84, min: 44 });

export type Run = { text: string; mark: boolean };

export const markedRuns = (text: string): Run[] => {
  const parts = glue(text).split("**");
  if (parts.length % 2 === 0) return [{ text: parts.join(""), mark: false }];
  return parts.map((part, i) => ({ text: part, mark: i % 2 === 1 })).filter((run) => run.text.length > 0);
};

export const pagePhoto = (value: unknown): string | null =>
  typeof value === "string" && /^[\w-]+(\/[\w-]+)*\.(jpe?g|png|webp)$/i.test(value) ? value : null;
