import { describe, expect, it } from "vitest";
import { INTRO_FADE, introOpacity } from "./Short";

describe("opening cover", () => {
  it("covers the first frames, then fades into the video before it ends", () => {
    expect(introOpacity(0, 40)).toBe(1);
    expect(introOpacity(40 - INTRO_FADE, 40)).toBe(1);
    expect(introOpacity(40 - INTRO_FADE / 2, 40)).toBeCloseTo(0.5);
    expect(introOpacity(40, 40)).toBe(0);
  });

  it("fades in when it comes after the recap", () => {
    expect(introOpacity(0, 50, true)).toBeCloseTo(1 / INTRO_FADE);
    expect(introOpacity(INTRO_FADE - 1, 50, true)).toBe(1);
    expect(introOpacity(0, 50)).toBe(1);
  });
});
