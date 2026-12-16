import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { faceBox } from "../docu/FaceFrame";
import { FACE_TOP, MAX_DROP, frameEntry, liftedFace, personBlock, personBlockTop, photoBackfill, photoDrop, photoLift } from "./PersonCard";

describe("bandeau de nom", () => {
  test("nom long et rôle de 100 caractères restent entre la marge haute et les sous-titres", () => {
    const name = "A".repeat(24) + " " + "B".repeat(23);
    const role = "mot ".repeat(25).trim();
    const block = personBlock(name, role);
    expect(personBlockTop(name, role)).toBe(block.top);
    expect(block.top + block.height).toBeLessThanOrEqual(layout.captionTop);
    expect(block.top).toBeGreaterThanOrEqual(layout.marginTop);
    expect(block.roleFit.lines.length).toBeLessThanOrEqual(2);
  });
});

describe("portrait", () => {
  test("un visage placé tout en haut descend sous la barre de TikTok", () => {
    expect(photoDrop([0.3, 0.05, 0.4, 0.4], [1000, 1000])).toBeGreaterThan(0);
    expect(photoDrop([0.3, 0.05, 0.4, 0.4], [1000, 1000])).toBeLessThanOrEqual(MAX_DROP);
    expect(photoDrop([0.3, 0.4, 0.3, 0.3], [1000, 1000])).toBe(0);
    expect(photoDrop(undefined, undefined)).toBe(0);
  });
});

describe("portrait vertical", () => {
  const frame = { width: layout.width, height: 1280 };
  test("le haut du visage reste dans le cadre quand la photo est plus haute que la fiche", () => {
    const face = [0.3, 0.06, 0.4, 0.18];
    const size = [600, 1000];
    expect(faceBox(face, frame, "cover", size)?.top).toBe(0);
    const lifted = liftedFace(face, size);
    const box = faceBox(lifted, frame, "cover", size);
    expect(box?.top).toBeGreaterThan(0);
    expect(box?.top).toBeLessThanOrEqual(FACE_TOP + 1);
    expect(photoLift(face, size)).toBeGreaterThan(0);
  });
  test("la photo couvre toujours la fiche", () => {
    const size = [600, 1000];
    const room = (1000 * 1080) / 600 - 1280;
    expect(photoLift([0.3, 0.0, 0.4, 0.1], size)).toBeLessThanOrEqual(room / 2);
    expect(photoLift([0.3, 0.8, 0.4, 0.1], size)).toBeGreaterThanOrEqual(-room / 2);
    expect(photoLift([0.3, 0.3, 0.4, 0.3], [1000, 1000])).toBe(0);
    expect(photoLift(undefined, undefined)).toBe(0);
  });
});

describe("portrait vertical serré", () => {
  test("la photo montre d'abord son haut avant de laisser une bande noire", () => {
    const face = [0.3272, 0.1839, 0.3666, 0.243];
    const size = [283, 427];
    const room = (427 * 1080) / 283 - 1280;
    expect(photoLift(face, size)).toBeCloseTo(room / 2, 0);
    expect(photoDrop(liftedFace(face, size), size)).toBeLessThan(40);
  });
});

describe("cadre du visage", () => {
  test("il arrive avec le premier flash, pas sur le nom", () => {
    expect(frameEntry([0, 7, 14], 0, 40)).toBe(0);
    expect(frameEntry([20, 27], 30, 40)).toBe(30);
    expect(frameEntry([], 0, 40)).toBe(40);
  });
});

describe("photo descendue sous la barre de TikTok", () => {
  test("la bande du haut est remplie par la photo floutée, jamais par du noir", () => {
    expect(photoBackfill(0)).toBeNull();
    const fill = photoBackfill(180);
    expect(fill).not.toBeNull();
    expect(fill!.height).toBe(1280 + 180);
    expect(fill!.blend).toBeGreaterThan(0);
    expect(fill!.blend).toBeLessThanOrEqual(180);
  });
});
