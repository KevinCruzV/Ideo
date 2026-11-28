import { describe, expect, test } from "vitest";
import { BRAND_WIDE, layout } from "../theme";
import { textWidth } from "../text/fit";
import { compareLayout, compareView } from "./ShapeDiagram";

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

  test("les valeurs tiennent sur une ligne, au plus 170 px, dans le cadre rouge", () => {
    const room = (layout.width - layout.safeLeft - layout.safeRight) / layout.safeScale;
    const { size, left, width } = compareLayout(["22 000 €", "500 000 €"]);
    expect(size).toBeLessThanOrEqual(170);
    expect(size).toBeGreaterThan(80);
    expect(width).toBeLessThanOrEqual(room);
    expect(textWidth("500 000 €", size) * BRAND_WIDE + 66).toBeLessThanOrEqual(width);
    expect(left).toBeGreaterThan(0);
  });

  test("de grands nombres réduisent la taille", () => {
    expect(compareLayout(["10 140 000 €", "717 500 000 €"]).size).toBeLessThan(compareLayout(["2 €", "9 €"]).size);
  });
});
