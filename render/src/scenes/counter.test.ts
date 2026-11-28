import { describe, expect, test } from "vitest";
import { BRAND_WIDE, layout } from "../theme";
import { textWidth } from "../text/fit";
import { counterLayout, formatCount, numberIn } from "./Counter";

describe("compteur", () => {
  test("le chiffre est déjà visible à la première image, même quand le compte part de 0", () => {
    expect(numberIn(0)).toBeGreaterThan(0);
    expect(numberIn(0)).toBeLessThan(1);
  });

  test("le chiffre entre en fondu et est complet après quelques images", () => {
    expect(numberIn(-3)).toBe(0);
    expect(numberIn(1)).toBeGreaterThan(numberIn(0));
    expect(numberIn(3)).toBe(1);
    expect(numberIn(30)).toBe(1);
  });
});

describe("mise en page du compteur", () => {
  const usable = (layout.width - layout.safeLeft - layout.safeRight) / layout.safeScale;

  test.each([
    ["717 500 €", 717500],
    ["10 140 000 €", 10140000],
  ])("le nombre %s tient sur une ligne dans la largeur utile, sans dépasser 200 px", (text) => {
    const { size, width } = counterLayout(text);
    expect(size).toBeLessThanOrEqual(200);
    expect(size).toBeGreaterThan(60);
    expect(width).toBeLessThanOrEqual(usable);
    expect(textWidth(text, size) * BRAND_WIDE).toBeLessThanOrEqual(usable);
  });

  test("un nombre court prend 200 px", () => {
    expect(counterLayout("12").size).toBe(200);
  });

  test("le bloc est centré sur toute la largeur utile", () => {
    const { left, width } = counterLayout("42");
    const center = layout.safeCenterX + (left + width / 2 - (layout.contentLeft + layout.contentRight) / 2) * layout.safeScale;
    expect(Math.abs(center - (layout.safeLeft + layout.width - layout.safeRight) / 2)).toBeLessThanOrEqual(6);
  });

  test("le format français garde les espaces entre les milliers", () => {
    expect(formatCount(717500, 0)).toMatch(/^717\s500$/);
  });
});
