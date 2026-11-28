import { describe, expect, test } from "vitest";
import { layout, visibleStageTop } from "../theme";
import { IMAGE_FRAME } from "./ImageScene";

describe("photo de lieu", () => {
  test("elle est horizontale et ne prend pas tout l'écran", () => {
    expect(IMAGE_FRAME.width).toBeGreaterThan(IMAGE_FRAME.height * 1.6);
    expect(IMAGE_FRAME.width * IMAGE_FRAME.height).toBeLessThan(layout.width * layout.height * 0.3);
  });

  test("elle reste sous le surtitre, au-dessus des sous-titres et loin des boutons de TikTok", () => {
    expect(IMAGE_FRAME.top).toBeGreaterThan(visibleStageTop + 40);
    expect(IMAGE_FRAME.top + IMAGE_FRAME.height + 120).toBeLessThan(layout.captionTop);
    expect(IMAGE_FRAME.left + IMAGE_FRAME.width).toBeLessThanOrEqual(900);
  });
});
