import { describe, expect, it } from "vitest";
import { bottomGradient, PHOTO_FILTER, TOP_SCRIM_END, topGradient } from "./Photo";

describe("voiles de photo", () => {
  it("le voile du haut assombrit l'en-tête puis s'efface avant le quart de la hauteur", () => {
    expect(topGradient()).toBe("linear-gradient(to bottom, rgba(13,15,18,0.85) 0%, transparent 22%)");
    expect(TOP_SCRIM_END).toBeLessThanOrEqual(25);
  });

  it("le dégradé du bas commence plus tôt sur la couverture", () => {
    expect(bottomGradient()).toBe("linear-gradient(to bottom, transparent 55%, #0d0f12 100%)");
    expect(bottomGradient(40)).toBe("linear-gradient(to bottom, transparent 40%, #0d0f12 100%)");
  });
});

describe("traitement de la photo", () => {
  it("passe la photo en gris contrasté et sombre", () => {
    expect(PHOTO_FILTER).toBe("grayscale(.65) contrast(1.08) brightness(.82)");
  });
});
