import { describe, expect, it } from "vitest";
import { BLEED_TYPES } from "./SceneFrame";
import { ARCHIVE_DRIFT, archiveHold, archiveRate, videoSource } from "./ArchiveScene";
import { DRIFT_SCALE_TO } from "../docu/Photo";
import { SCENES } from "./registry";

describe("scène archive", () => {
  it("ralentit sans descendre sous 0,6", () => {
    expect(archiveRate(6, 5)).toBe(1);
    expect(archiveRate(5, 6.25)).toBeCloseTo(0.8);
    expect(archiveRate(4, 10)).toBe(0.6);
  });

  it("sans durée d'extrait, vitesse normale et jamais figée", () => {
    expect(archiveRate(0, 5)).toBe(1);
    expect(archiveRate(-2, 5)).toBe(1);
    expect(archiveRate(Number.NaN, 5)).toBe(1);
    expect(archiveHold(0, 1, 30)).toBeNull();
    expect(archiveHold(Number.NaN, 1, 30)).toBeNull();
  });

  it("se fige juste avant la dernière image de l'extrait", () => {
    expect(archiveHold(4, 0.6, 30)).toBe(196);
    expect(archiveHold(5, 1, 30)).toBe(148);
    expect((archiveHold(4, 0.6, 30) ?? 0) * 0.6).toBeLessThan(4 * 30);
  });

  it("zoome au plus de 4 %", () => {
    expect(1 + ARCHIVE_DRIFT * DRIFT_SCALE_TO).toBeLessThanOrEqual(1.04 + 1e-9);
  });

  it("n'accepte que les extraits d'archive", () => {
    expect(videoSource("archive-levitation.mp4")).toBe("archive-levitation.mp4");
    expect(videoSource("../archive-x.mp4")).toBeNull();
    expect(videoSource("photo-x.jpg")).toBeNull();
    expect(videoSource(undefined)).toBeNull();
  });

  it("est enregistrée et occupe tout l'écran", () => {
    expect(SCENES.archive).toBeDefined();
    expect(BLEED_TYPES.has("archive")).toBe(true);
  });
});
