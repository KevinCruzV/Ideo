import { describe, expect, it } from "vitest";
import { BACKDROP_FADE, BACKDROP_FILTER, BACKDROP_SCALE, backdropMotion } from "./Backdrop";
import { drift, overhang } from "./Photo";

describe("fond d'acte", () => {
  it("assombrit, désature et floute l'image", () => {
    expect(BACKDROP_FILTER).toBe("grayscale(.6) brightness(.32) blur(2px)");
  });

  it("agrandit légèrement l'image pour cacher les bords du flou", () => {
    expect(BACKDROP_SCALE).toBe(1.04);
  });
});

describe("fond qui glisse", () => {
  it("entre en fondu sur les 8 premières images", () => {
    expect(BACKDROP_FADE).toBe(8);
    expect(backdropMotion(0, 100, 0).opacity).toBe(0);
    expect(backdropMotion(2, 100, 0).opacity).toBeCloseTo(0.25, 6);
    expect(backdropMotion(8, 100, 0).opacity).toBe(1);
    expect(backdropMotion(60, 100, 0).opacity).toBe(1);
  });

  it("suit drift à demi-amplitude sur la durée de la scène", () => {
    for (const frame of [0, 30, 100]) {
      for (const seed of [0, 1]) {
        const motion = backdropMotion(frame, 100, seed);
        const base = drift(frame, 100, seed, 0.5);
        expect(motion.x).toBeCloseTo(base.x, 9);
        expect(motion.scale).toBeCloseTo(base.scale * BACKDROP_SCALE, 9);
      }
    }
    expect(backdropMotion(100, 100, 0).x).toBeCloseTo(-backdropMotion(100, 100, 1).x, 9);
  });

  it("garde les bords couverts", () => {
    for (const frame of [0, 50, 100]) {
      for (const seed of [0, 1]) {
        const motion = backdropMotion(frame, 100, seed);
        expect(Math.abs(motion.x)).toBeLessThanOrEqual(overhang(motion.scale, 0.5));
      }
    }
  });
});
