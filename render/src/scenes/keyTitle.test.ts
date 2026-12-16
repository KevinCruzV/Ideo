import { describe, expect, test } from "vitest";
import { unboundedEm } from "../text/unbounded";
import { KEY_TITLE_LINE, KEY_TITLE_MAX, keyTitleSize } from "./KeyTitle";
import { BOX_W } from "./Stage";

describe("titre clé", () => {
  test("le mot le plus long tient sur une ligne, jamais coupé", () => {
    for (const text of ["Mis en examen pour blanchiment", "Anticonstitutionnellement", "Dirigé par un ami de Djouhri"]) {
      const size = keyTitleSize(text);
      const longest = text.split(" ").reduce((a, b) => (unboundedEm(b) > unboundedEm(a) ? b : a));
      expect(unboundedEm(longest) * size, text).toBeLessThanOrEqual(BOX_W);
    }
  });

  test("le mot surligné tient avec son padding, mesuré sur Unbounded 700", () => {
    const blanchiment = 7.938;
    const size = keyTitleSize("Mis en examen pour blanchiment", BOX_W, "blanchiment");
    expect((blanchiment + 2 * 0.14) * size).toBeLessThanOrEqual(BOX_W);
    expect(size).toBeGreaterThanOrEqual(96);
  });

  test("la mesure locale suit les avances réelles d'Unbounded 700", () => {
    expect(unboundedEm("blanchiment")).toBeCloseTo(7.938, 2);
    expect(unboundedEm("Anticonstitutionnellement")).toBeCloseTo(16.783, 2);
    expect(unboundedEm("Djouhri")).toBeCloseTo(4.461, 2);
    expect(unboundedEm("élément")).toBeCloseTo(unboundedEm("element"), 6);
    expect(unboundedEm("字")).toBeGreaterThanOrEqual(1);
  });

  test("un mot hors du surlignage n'a pas de padding", () => {
    expect(keyTitleSize("Mis en examen pour blanchiment", BOX_W, "Mis")).toBeGreaterThanOrEqual(keyTitleSize("Mis en examen pour blanchiment", BOX_W, "blanchiment"));
  });

  test("un titre court garde la grande taille", () => {
    expect(keyTitleSize("89 m² dans le 16e")).toBe(KEY_TITLE_MAX);
    expect(KEY_TITLE_MAX).toBeGreaterThanOrEqual(128);
  });

  test("deux lignes surlignées ne se chevauchent pas : l'interligne dépasse la hauteur du bandeau", () => {
    expect(KEY_TITLE_LINE).toBeGreaterThanOrEqual(1.32);
  });
});
