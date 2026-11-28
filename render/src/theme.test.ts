import { describe, expect, test } from "vitest";
import { content, layout, safeWindow, visibleStageTop } from "./theme";

describe("mise en page", () => {
  test("la fenêtre sûre est celle de la grille de profil", () => {
    expect(safeWindow).toEqual({ left: layout.safeLeft, right: layout.width - layout.safeRight });
  });

  test("la zone de contenu tient dans la fenêtre sûre", () => {
    expect(content.width).toBe(content.right - content.left);
    expect(content.center).toBe((content.left + content.right) / 2);
    expect(content.left).toBeGreaterThanOrEqual(0);
    expect(content.right).toBeLessThanOrEqual(layout.width);
  });

  test("le haut visible de la scène est sous le haut de la scène", () => {
    expect(visibleStageTop).toBeGreaterThanOrEqual(layout.stageTop);
    expect(visibleStageTop).toBeLessThan(layout.stageBottom);
  });
});
