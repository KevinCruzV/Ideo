import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { WATERMARK_FRAMES, WATERMARK_OPACITY, WATERMARK_SIZE, WATERMARK_TOP, watermarkOpacity } from "./Watermark";

describe("filigrane", () => {
  test("visible au début puis disparaît", () => {
    expect(watermarkOpacity(0)).toBeGreaterThan(0);
    expect(watermarkOpacity(60)).toBeCloseTo(WATERMARK_OPACITY);
    expect(watermarkOpacity(WATERMARK_FRAMES)).toBe(0);
    expect(watermarkOpacity(2000)).toBe(0);
  });

  test("sous les sous-titres, sans toucher le bas de l'écran", () => {
    expect(WATERMARK_TOP).toBeGreaterThan(layout.captionBottom);
    expect(WATERMARK_TOP + WATERMARK_SIZE * 1.2).toBeLessThan(layout.height - 300);
  });
});
