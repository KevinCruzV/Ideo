import { describe, expect, test } from "vitest";
import { layout, visibleStageTop } from "../theme";
import * as sceneFrame from "./SceneFrame";
import { BLEED_KICKER_SHIFT, BLEED_TYPES, frameScale, frameShift } from "./SceneFrame";
import { BOX_CX, BOX_W } from "./Stage";

describe("cadre de scène", () => {
  test("les coupes sont franches, sans fondu de sortie", () => {
    expect("EXIT_FRAMES" in sceneFrame).toBe(false);
  });

  test("le texte reste immobile : ni zoom lent ni saut de cadrage", () => {
    expect("DRIFT_SCALE" in sceneFrame).toBe(false);
  });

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

  test("un texte seul est centré sur l'axe des sous-titres, comme les autres écrans", () => {
    ["key-title", "stamp", "counter", "quote"].forEach((type) => {
      expect(BOX_CX + frameShift(type)).toBe(layout.safeCenterX);
      expect(BOX_CX + frameShift(type) + (BOX_W / 2) * frameScale(type)).toBeLessThanOrEqual(layout.width - layout.safeRight);
      expect(BOX_CX + frameShift(type) - (BOX_W / 2) * frameScale(type)).toBeGreaterThanOrEqual(layout.safeLeft - 12);
    });
  });

  test("le surtitre des scènes plein cadre descend sous l'en-tête", () => {
    expect(layout.stageTop + BLEED_KICKER_SHIFT).toBe(visibleStageTop);
    expect(BLEED_KICKER_SHIFT).toBeGreaterThan(100);
  });
});
