import { describe, expect, test } from "vitest";
import { boardNodes, boardSpots, CARD_W, MAX_NODES, nodeFit, pinOf, stringPath } from "./Board";
import { layout } from "../theme";

describe("tableau d'enquête", () => {
  test("il garde 2 à 4 nœuds avec leur photo s'il y en a une", () => {
    const nodes = boardNodes([{ label: "Claude Guéant", photo: "photo-claude-gueant.jpg" }, { label: "Un avocat malaisien" }, { label: "" }, { label: "a" }, { label: "b" }, { label: "c" }]);
    expect(nodes.length).toBe(MAX_NODES);
    expect(nodes[0].photo).toBe("photo-claude-gueant.jpg");
    expect(nodes[1].photo).toBeNull();
  });

  test("un nom de 24 caractères tient sans être coupé", () => {
    const fit = nodeFit("Un milliardaire saoudien", CARD_W - 36);
    expect(fit.lines.join(" ")).not.toContain("…");
    expect(fit.size).toBeGreaterThanOrEqual(26);
  });

  test.each([1, 2, 3, 4])("%i nœuds restent entre le haut de l'écran et les sous-titres", (count) => {
    const spots = boardSpots(count);
    expect(spots).toHaveLength(count);
    for (const spot of spots) {
      expect(spot.x - CARD_W / 2).toBeGreaterThanOrEqual(layout.safeLeft - 30);
      expect(spot.x + CARD_W / 2).toBeLessThanOrEqual(layout.width - layout.safeRight + 60);
      expect(spot.y + 210).toBeLessThanOrEqual(layout.captionTop);
    }
  });

  test("les nœuds alternent à gauche et à droite", () => {
    const spots = boardSpots(4);
    for (let i = 1; i < spots.length; i++) expect(Math.sign(spots[i].x - spots[i - 1].x)).not.toBe(0);
  });

  test("le fil part de l'épingle et pend un peu", () => {
    const a = pinOf({ x: 300, y: 600 }, { label: "A", photo: "a.jpg", person: false });
    const b = pinOf({ x: 600, y: 900 }, { label: "B", photo: null, person: false });
    expect(a.y).toBeLessThan(600);
    expect(b.y).toBeGreaterThan(a.y);
    expect(stringPath(a, b)).toMatch(/^M 300 \d+ Q 450 \d+ 600 \d+$/);
  });
});
