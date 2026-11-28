import { describe, expect, test } from "vitest";
import { textWidth } from "../text/fit";
import { BRAND_WIDE } from "../theme";
import { keyTitleSize } from "./KeyTitle";
import { BOX_W } from "./Stage";

describe("titre clé", () => {
  test("le mot le plus long tient sur une ligne, jamais coupé", () => {
    for (const text of ["Mis en examen pour blanchiment", "Anticonstitutionnellement", "Dirigé par un ami de Djouhri"]) {
      const size = keyTitleSize(text);
      const longest = text.split(" ").reduce((a, b) => (textWidth(b, size) > textWidth(a, size) ? b : a));
      expect(textWidth(longest, size) * BRAND_WIDE, text).toBeLessThanOrEqual(BOX_W);
    }
  });

  test("un titre court garde la grande taille", () => {
    expect(keyTitleSize("89 m² dans le 16e")).toBe(108);
  });
});
