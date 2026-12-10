import { describe, expect, test } from "vitest";
import { unboundedEm } from "../text/unbounded";
import { END_CARD, END_CARD_ROOM, endCardOpacity, endCardSize } from "./EndCard";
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
    ["Abonnez-vous", "Abonnez-vous pour plus de complots", "Suite partie 2", "Next: part 12"].forEach((t) => expect(unboundedEm(t) * endCardSize(t)).toBeLessThanOrEqual(END_CARD_ROOM));
  });
});
