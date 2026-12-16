import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { boardNodes, boardSpots, cameraAt, CARD_W, DRIFT, fitAll, linkStarts, MAX_NODES, MONO_EM, NOTE_INNER, NOTE_W, nodeFit, pinOf, portraitPosition, stringPath, VIEW } from "./Board";

const people = (n: number) => Array.from({ length: n }, (_, i) => ({ label: `P${i}`, photo: "p.jpg", person: false }));

describe("tableau d'enquête", () => {
  test("il garde 2 à 4 nœuds avec leur photo s'il y en a une", () => {
    const nodes = boardNodes([{ label: "Claude Guéant", photo: "photo-claude-gueant.jpg" }, { label: "Un avocat malaisien" }, { label: "" }, { label: "a" }, { label: "b" }, { label: "c" }]);
    expect(nodes.length).toBe(MAX_NODES);
    expect(nodes[0].photo).toBe("photo-claude-gueant.jpg");
    expect(nodes[1].photo).toBeNull();
  });

  test("un nom de 24 caractères tient sans être coupé", () => {
    const fit = nodeFit("Un milliardaire saoudien", CARD_W - 32);
    expect(fit.lines.join(" ")).not.toContain("…");
  });

  test.each([
    ["Renseignement marocain", NOTE_INNER, 44],
    ["Un milliardaire saoudien", NOTE_INNER, 44],
    ["Renseignement marocain", CARD_W - 32, 38],
    ["Anticonstitutionnellement", NOTE_INNER, 44],
  ])("« %s » tient dans la largeur du papier", (label, width, max) => {
    const fit = nodeFit(label, width, max);
    expect(fit.lines.length).toBeLessThanOrEqual(2);
    for (const line of fit.lines) expect(line.length * MONO_EM * fit.size).toBeLessThanOrEqual(width);
  });

  test("un mot n'est coupé que s'il ne tient pas en entier", () => {
    expect(nodeFit("Renseignement marocain", NOTE_INNER, 44).lines).toEqual(["Renseignement", "marocain"]);
  });

  test.each([2, 3, 4])("%i nœuds ne se chevauchent pas", (count) => {
    const spots = boardSpots(count);
    for (let i = 0; i < spots.length; i++)
      for (let j = i + 1; j < spots.length; j++) {
        const apart = Math.abs(spots[i].x - spots[j].x) >= CARD_W + 40 || Math.abs(spots[i].y - spots[j].y) >= 380;
        expect(apart).toBe(true);
      }
  });

  test.each([2, 3, 4])("la vue d'ensemble de %i nœuds tient dans l'écran", (count) => {
    const cam = fitAll(boardSpots(count), people(count));
    expect(cam.scale).toBeGreaterThan(0.6);
    expect(cam.scale).toBeLessThanOrEqual(1);
    expect(VIEW.w).toBeGreaterThan(0);
  });

  test("le cadre montre tout le tableau dès la première image et ne saute jamais", () => {
    const spots = boardSpots(3);
    const nodes = people(3);
    const wide = fitAll(spots, nodes);
    const first = cameraAt(0, 180, spots, nodes);
    expect(first.x).toBeCloseTo(wide.x, 5);
    expect(first.y).toBeCloseTo(wide.y, 5);
    expect(first.scale).toBeCloseTo(wide.scale, 5);
    let last = first;
    for (let f = 1; f <= 180; f++) {
      const cam = cameraAt(f, 180, spots, nodes);
      expect(cam.x).toBeCloseTo(wide.x, 5);
      expect(cam.scale - last.scale).toBeGreaterThanOrEqual(0);
      expect(cam.scale - last.scale).toBeLessThan(0.002);
      last = cam;
    }
    expect(last.scale).toBeLessThanOrEqual(wide.scale * (1 + DRIFT) + 1e-9);
  });

  test("le fil part de l'épingle et pend un peu", () => {
    const a = pinOf({ x: 300, y: 600 }, { label: "A", photo: "a.jpg", person: false });
    const b = pinOf({ x: 600, y: 900 }, { label: "B", photo: null, person: false });
    expect(a.y).toBeLessThan(600);
    expect(stringPath(a, b)).toMatch(/^M 300 [\d.]+ Q 450 [\d.]+ 600 [\d.]+$/);
  });
});

describe("fils du tableau", () => {
  test("un fil attend que ses deux fiches soient affichées", () => {
    expect(linkStarts([0, 40, 20], [10, 30])).toEqual([40, 40]);
  });

  test("un fil demandé après ses fiches garde son moment", () => {
    expect(linkStarts([0, 10, 20], [15, 50])).toEqual([15, 50]);
  });
});

describe("tableau dans la zone visible", () => {
  test("photos ou fiches, tout reste entre la marge gauche et les boutons de droite jusqu'à la fin", () => {
    for (const count of [2, 3, 4]) {
      for (const notes of [false, true]) {
        const nodes = Array.from({ length: count }, (_, i) => ({ label: `N${i}`, photo: notes ? null : "p.jpg", person: false, position: "50% 25%" }));
        const spots = boardSpots(count);
        const cam = cameraAt(180, 180, spots, nodes);
        const half = (notes ? NOTE_W : CARD_W) / 2;
        const xs = spots.flatMap((s) => [VIEW.x + (s.x - half - cam.x) * cam.scale, VIEW.x + (s.x + half - cam.x) * cam.scale]);
        expect(Math.min(...xs), `${count} ${notes}`).toBeGreaterThanOrEqual(layout.safeLeft);
        expect(Math.max(...xs), `${count} ${notes}`).toBeLessThanOrEqual(layout.width - layout.safeRight);
      }
    }
  });
});

describe("portrait d'une fiche du tableau", () => {
  test("sans visage connu, le haut de la photo est montré", () => {
    expect(portraitPosition(undefined, undefined)).toBe("50% 25%");
    expect(portraitPosition([0.4, 0.1, 0.2, 0.1], undefined)).toBe("50% 25%");
  });

  test("un portrait en pied est cadré sur le visage, pas sur le torse", () => {
    expect(portraitPosition([0.4, 0.02, 0.2, 0.1], [600, 1800])).toBe("50.0% 0.0%");
    expect(portraitPosition([0.4, 0.45, 0.2, 0.1], [600, 1800])).toBe("50.0% 50.0%");
    expect(portraitPosition([0.4, 0.2, 0.2, 0.1], [600, 1800])).toBe("50.0% 12.5%");
  });

  test("une photo large est cadrée sur le visage de côté", () => {
    expect(portraitPosition([0.7, 0.3, 0.2, 0.3], [1600, 800])).toBe("100.0% 50.0%");
  });

  test("la fiche garde le visage et la taille de sa photo", () => {
    const [node] = boardNodes([{ label: "Licio Gelli", photo: "photo-licio-gelli.jpg", face: [0.4, 0.02, 0.2, 0.1], photo_size: [600, 1800] }]);
    expect(node.position).toBe("50.0% 0.0%");
  });
});
