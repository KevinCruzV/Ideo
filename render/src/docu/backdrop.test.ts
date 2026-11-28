import { describe, expect, it } from "vitest";
import { BACKDROP_FILTER, BACKDROP_SCALE } from "./Backdrop";

describe("fond d'acte", () => {
  it("assombrit, désature et floute l'image", () => {
    expect(BACKDROP_FILTER).toBe("grayscale(.6) brightness(.32) blur(2px)");
  });

  it("agrandit légèrement l'image pour cacher les bords du flou", () => {
    expect(BACKDROP_SCALE).toBe(1.04);
  });
});
