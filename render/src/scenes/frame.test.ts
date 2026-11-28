import { describe, expect, test } from "vitest";
import { layout, visibleStageTop } from "../theme";
import { BLEED_KICKER_SHIFT, BLEED_TYPES, frameScale } from "./SceneFrame";

describe("cadre de scène", () => {
  test("les scènes plein cadre ne sont pas réduites", () => {
    expect(frameScale("image")).toBe(1);
    expect(frameScale("artwork")).toBe(1);
    expect(frameScale("person-card")).toBe(1);
    expect(BLEED_TYPES.has("image")).toBe(true);
  });

  test("les autres scènes tiennent dans la zone sûre", () => {
    expect(frameScale("counter")).toBe(layout.safeScale);
    expect(frameScale(undefined)).toBe(layout.safeScale);
  });

  test("le surtitre des scènes plein cadre descend sous l'en-tête", () => {
    expect(layout.stageTop + BLEED_KICKER_SHIFT).toBe(visibleStageTop);
    expect(BLEED_KICKER_SHIFT).toBeGreaterThan(100);
  });
});
