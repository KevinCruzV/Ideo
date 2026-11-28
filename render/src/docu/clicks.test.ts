import { describe, expect, test } from "vitest";
import { CLICK_SCALES, clickLevel, clickScale, flashOpacity } from "./Clicks";

describe("clic façon appareil photo", () => {
  const clicks = [0, 7, 14, 89];

  test("chaque clic resserre le cadre jusqu'au plan voulu", () => {
    expect(clickLevel(0, clicks)).toBe(0);
    expect(clickLevel(6, clicks)).toBe(0);
    expect(clickLevel(7, clicks)).toBe(1);
    expect(clickLevel(20, clicks)).toBe(2);
    expect(clickLevel(90, clicks)).toBe(3);
    expect(clickScale(0, clicks)).toBe(1);
    expect(clickScale(20, clicks)).toBeGreaterThan(clickScale(8, clicks));
    expect(clickScale(90, clicks)).not.toBe(clickScale(20, clicks));
  });

  test("sans clic, la photo garde son cadre", () => {
    expect(clickScale(50, [])).toBe(1);
    expect(flashOpacity(50, [])).toBe(0);
  });

  test("le flash blanc ne dure que quelques images", () => {
    expect(flashOpacity(7, clicks)).toBeGreaterThan(0.7);
    expect(flashOpacity(8, clicks)).toBeLessThan(flashOpacity(7, clicks));
    expect(flashOpacity(11, clicks)).toBe(0);
    expect(CLICK_SCALES.length).toBeGreaterThanOrEqual(4);
  });
});
