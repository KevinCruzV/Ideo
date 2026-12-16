import { describe, expect, it } from "vitest";
import { layout } from "../theme";
import { FACE_MARGIN, faceBox, faceCenter, faceLabel, zoomBox } from "./FaceFrame";

const FRAME = { width: 1080, height: 1280 };

const close = (box: { left: number; top: number; width: number; height: number } | null, want: [number, number, number, number]) => {
  expect(box).not.toBeNull();
  expect(box!.left).toBeCloseTo(want[0], 1);
  expect(box!.top).toBeCloseTo(want[1], 1);
  expect(box!.width).toBeCloseTo(want[2], 1);
  expect(box!.height).toBeCloseTo(want[3], 1);
};

const inside = (box: { left: number; top: number; width: number; height: number }) => {
  expect(box.left).toBeGreaterThanOrEqual(0);
  expect(box.top).toBeGreaterThanOrEqual(0);
  expect(box.left + box.width).toBeLessThanOrEqual(FRAME.width + 1e-6);
  expect(box.top + box.height).toBeLessThanOrEqual(FRAME.height + 1e-6);
};

describe("cadre du visage", () => {
  it("la marge autour du visage vaut 18 %", () => {
    expect(FACE_MARGIN).toBe(0.18);
  });

  it("image plus large que le cadre : rognée à gauche et à droite", () => {
    close(faceBox([0.5, 0.2, 0.1, 0.2], FRAME, "cover", [2000, 1000]), [493.92, 209.92, 348.16, 348.16]);
  });

  it("image plus haute que le cadre : rognée en haut et en bas", () => {
    close(faceBox([0.25, 0.25, 0.5, 0.25], FRAME, "cover", [1000, 2000]), [172.8, 2.8, 734.4, 734.4]);
  });

  it("sans taille d'image, l'image a les proportions du cadre", () => {
    close(faceBox([0.4, 0.3, 0.2, 0.1], FRAME, "cover"), [432 - 0.18 * 216, 384 - 0.18 * 128, 216 * 1.36, 128 * 1.36]);
  });

  it("la boîte reste toujours dans le cadre", () => {
    const cases: [number[], [number, number]][] = [
      [[0, 0, 0.4, 0.3], [1080, 1280]],
      [[0.7, 0.8, 0.3, 0.2], [1080, 1280]],
      [[0.35, 0.1, 0.3, 0.3], [3000, 1000]],
      [[0.8, 0.45, 0.2, 0.1], [600, 2400]],
      [[0, 0, 1, 1], [1080, 1280]],
    ];
    for (const [face, size] of cases) inside(faceBox(face, FRAME, "cover", size)!);
  });

  it("un visage rogné hors du cadre ne donne aucun cadre", () => {
    expect(faceBox([0.8, 0.85, 0.2, 0.15], FRAME, "cover", [600, 2400])).toBeNull();
  });

  it("un visage illisible ne donne aucun cadre", () => {
    expect(faceBox(undefined, FRAME, "cover", [800, 1200])).toBeNull();
    expect(faceBox([0.1, 0.2, 0.3], FRAME, "cover", [800, 1200])).toBeNull();
    expect(faceBox([0.1, 0.2, 0, 0.3], FRAME, "cover", [800, 1200])).toBeNull();
    expect(faceBox(["a", 0.2, 0.3, 0.3], FRAME, "cover", [800, 1200])).toBeNull();
    expect(faceBox([0.1, 0.2, 0.3, 0.3], FRAME, "cover", [0, 1200])).toBeNull();
  });

  it("le centre du visage tient compte du rognage", () => {
    const c = faceCenter([0.5, 0.2, 0.1, 0.2], FRAME, "cover", [2000, 1000]);
    expect(c!.x).toBeCloseTo(668, 1);
    expect(c!.y).toBeCloseTo(384, 1);
    expect(faceCenter(null, FRAME, "cover", [2000, 1000])).toBeNull();
  });
});

describe("cadre et zoom de la photo", () => {
  it("le zoom autour du visage agrandit la boîte sans déplacer son centre", () => {
    const box = { left: 400, top: 300, width: 200, height: 200 };
    expect(zoomBox(box, 1, { x: 500, y: 400 }, FRAME, 20).left).toBe(box.left + 20);
    const z = zoomBox(box, 1.3, { x: 500, y: 400 }, FRAME);
    expect(z.left).toBeCloseTo(370, 6);
    expect(z.top).toBeCloseTo(270, 6);
    expect(z.width).toBeCloseTo(260, 6);
    expect(z.height).toBeCloseTo(260, 6);
  });

  it("la boîte zoomée reste dans le cadre", () => {
    inside(zoomBox({ left: 10, top: 1000, width: 400, height: 270 }, 1.36, { x: 210, y: 1135 }, FRAME));
  });
});

describe("étiquette du nom", () => {
  const RIGHT = layout.width - layout.safeRight;

  it("sous le cadre, dans la zone sûre et au-dessus des sous-titres", () => {
    const box = { left: 300, top: 200, width: 400, height: 400 };
    const label = faceLabel("Claude Guéant", "ancien ministre de l'Intérieur", box);
    expect(label.top).toBeGreaterThanOrEqual(box.top + box.height - 10);
    expect(label.left).toBeGreaterThanOrEqual(layout.contentLeft);
    expect(label.left + label.width).toBeLessThanOrEqual(RIGHT);
    expect(label.top + label.height).toBeLessThanOrEqual(layout.captionTop);
    expect(label.nameFit.size).toBe(44);
    expect(label.roleFit.size).toBe(30);
  });

  it("au-dessus du cadre quand le bas est trop proche des sous-titres", () => {
    const box = { left: 600, top: 800, width: 480, height: 480 };
    const label = faceLabel("Nicolas Sarkozy", "président de la République de 2007 à 2012", box);
    expect(label.top + label.height).toBeLessThanOrEqual(box.top + 10);
    expect(label.top).toBeGreaterThanOrEqual(layout.marginTop);
    expect(label.left + label.width).toBeLessThanOrEqual(RIGHT);
  });

  it("visage plein cadre : le bas du cadre remonte sous l'étiquette", () => {
    const box = { left: 0, top: 40, width: 1080, height: 1330 };
    const label = faceLabel("Jamal Khashoggi", "Journaliste saoudien assassiné", box);
    expect(label.top + label.height).toBe(label.frame.top + label.frame.height);
    expect(label.frame.top).toBe(box.top);
    expect(label.frame.top + label.frame.height).toBeLessThanOrEqual(layout.captionTop);
  });

  it("étiquette sous le cadre : le cadre reste entier", () => {
    const box = { left: 300, top: 200, width: 400, height: 400 };
    expect(faceLabel("Claude Guéant", "ancien ministre", box).frame).toEqual(box);
  });

  it("visage près du bord droit : le cadre et l'étiquette partent du même bord gauche", () => {
    const box = { left: 640, top: 200, width: 440, height: 400 };
    const label = faceLabel("Sigmundur Davíð Gunnlaugsson", "Premier ministre d'Islande", box);
    expect(label.frame.left).toBe(label.left);
    expect(label.frame.left + label.frame.width).toBe(layout.width - layout.safeRight);
    expect(label.frame.left).toBeLessThan(box.left);
  });

  it("un nom très long reste dans la zone sûre", () => {
    const label = faceLabel("A".repeat(30) + " " + "B".repeat(30), "mot ".repeat(30).trim(), { left: 0, top: 100, width: 1080, height: 600 });
    expect(label.left).toBeGreaterThanOrEqual(layout.contentLeft);
    expect(label.left + label.width).toBeLessThanOrEqual(RIGHT);
    expect(label.top + label.height).toBeLessThanOrEqual(layout.captionTop);
  });
});

describe("cadre du visage et zone visible", () => {
  it("un visage qui remplit l'écran garde son cadre entre la marge gauche et les boutons de droite", () => {
    const label = faceLabel("Bruno Retailleau", "Ministre de l'Intérieur", { left: 0, top: 60, width: 1080, height: 1100 });
    expect(label.frame.left).toBeGreaterThanOrEqual(layout.contentLeft);
    expect(label.frame.left + label.frame.width).toBeLessThanOrEqual(layout.width - layout.safeRight);
  });

  it("un visage déjà dans la zone visible garde son cadre tel quel", () => {
    const label = faceLabel("Licio Gelli", "", { left: 300, top: 400, width: 300, height: 320 });
    expect(label.frame).toEqual({ left: 300, top: 400, width: 300, height: 320 });
  });
});
