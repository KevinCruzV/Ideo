import { describe, expect, it } from "vitest";
import { INTRO_FADE, introOpacity } from "./Short";

describe("opening cover", () => {
  it("covers the first frames, then fades into the video before it ends", () => {
    expect(introOpacity(0, 40)).toBe(1);
    expect(introOpacity(40 - INTRO_FADE, 40)).toBe(1);
    expect(introOpacity(40 - INTRO_FADE / 2, 40)).toBeCloseTo(0.5);
    expect(introOpacity(40, 40)).toBe(0);
  });
});
