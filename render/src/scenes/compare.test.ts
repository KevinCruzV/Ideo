import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { brandEm } from "./Counter";
import { compareLayout, compareView, perRowLabels } from "./ShapeDiagram";

describe("comparaison de deux valeurs", () => {
  test("deux valeurs donnent la comparaison et désignent la plus grande", () => {
    expect(compareView([22000, 500000])).toEqual({ view: "compare", biggest: 1 });
    expect(compareView([9, 3])).toEqual({ view: "compare", biggest: 0 });
  });

  test("une autre quantité de valeurs garde les barres", () => {
    expect(compareView([5]).view).toBe("bars");
    expect(compareView([1, 2, 3]).view).toBe("bars");
    expect(compareView([1, 2, 3]).biggest).toBe(2);
  });

  test("les valeurs tiennent sur une ligne, au plus 260 px, dans le cadre rouge", () => {
    const room = (layout.width - layout.safeLeft - layout.safeRight) / layout.safeScale;
    const { size, left, width } = compareLayout(["22 000 €", "500 000 €"]);
    expect(size).toBeLessThanOrEqual(260);
    expect(size).toBeGreaterThan(80);
    expect(width).toBeLessThanOrEqual(room);
    expect(brandEm("500 000 €") * size + 66).toBeLessThanOrEqual(width);
    expect(left).toBeGreaterThan(0);
  });

  test("la plus grande valeur remplit presque le cadre", () => {
    const { size, width } = compareLayout(["22 000 €", "500 000 €"]);
    expect((brandEm("500 000 €") * size + 66) / width).toBeGreaterThanOrEqual(0.85);
  });

  test("de grands nombres réduisent la taille", () => {
    expect(compareLayout(["10 140 000 €", "717 500 000 €"]).size).toBeLessThan(compareLayout(["2 €", "9 €"]).size);
  });

  test("les labels vont sur chaque ligne seulement s'il y en a exactement deux", () => {
    expect(perRowLabels(["a", "b"])).toBe(true);
    expect(perRowLabels(["a"])).toBe(false);
    expect(perRowLabels([])).toBe(false);
    expect(perRowLabels(["a", "b", "c"])).toBe(false);
  });
});
