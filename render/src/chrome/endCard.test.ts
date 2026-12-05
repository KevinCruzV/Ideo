import { describe, expect, test } from "vitest";
import { unboundedEm } from "../text/unbounded";
import { END_CARD, END_CARD_ROOM, MONO_EM, PART_SHARE, cardLength, endCardOpacity, endCardSize, partIndent, TYPED_ROOM, typedCount, typedSize, typedSplit } from "./EndCard";
import { endFade, END_FADE } from "../Short";

describe("carte de fin", () => {
  test("elle arrive une fois l'écran noir et reste jusqu'à la fin", () => {
    const total = 600;
    expect(endCardOpacity(total - END_CARD - 1, total)).toBe(0);
    expect(endFade(total - END_CARD, total)).toBe(1);
    expect(endFade(total - END_CARD - END_FADE, total)).toBe(0);
    expect(endCardOpacity(total - 1, total)).toBe(1);
  });

  test("le texte tient dans la largeur", () => {
    ["Abonnez-vous", "Abonnez-vous pour plus de complots"].forEach((t) => expect(unboundedEm(t) * endCardSize(t)).toBeLessThanOrEqual(END_CARD_ROOM));
  });
});

describe("carton de fin d'une série", () => {
  const text = "L'affaire des Panama Papers";
  const part = "Partie 1";
  test("le titre se tape d'abord, puis la partie", () => {
    const keys = Array.from({ length: text.length + part.length }, (_, i) => 10 + 3 * i);
    expect(typedSplit(text, part, typedCount(9, keys))).toEqual({ title: "", part: "" });
    expect(typedSplit(text, part, typedCount(10 + 3 * 4, keys)).title).toBe("L'aff");
    expect(typedSplit(text, part, keys.length)).toEqual({ title: text, part });
  });
  test("le titre tient sur une ligne et la partie, plus petite, finit sous la fin du titre", () => {
    const size = typedSize(text);
    expect(MONO_EM * text.length * size).toBeLessThanOrEqual(TYPED_ROOM);
    expect((1080 - MONO_EM * text.length * size) / 2).toBeGreaterThanOrEqual(130);
    const partSize = Math.round(size * PART_SHARE);
    expect(partSize).toBeLessThan(size);
    expect(partIndent(text, part) + MONO_EM * part.length * partSize).toBeCloseTo(MONO_EM * text.length * size, 5);
  });
  test("l'écran noir et le carton durent ce que dit la timeline", () => {
    expect(cardLength({ keys: [1, 2], length: 150 })).toBe(150);
    expect(cardLength(undefined)).toBe(END_CARD);
    const total = 900;
    expect(endFade(total - 150, total, 150)).toBe(1);
    expect(endFade(total - 150 - END_FADE, total, 150)).toBe(0);
  });
});
