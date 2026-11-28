import { describe, expect, test } from "vitest";
import { boardNodes, MAX_NODES, nodeFit } from "./Board";

describe("schéma d'enquête", () => {
  test("il garde 2 à 4 nœuds avec leur photo s'il y en a une", () => {
    const nodes = boardNodes([{ label: "Claude Guéant", photo: "photo-claude-gueant.jpg" }, { label: "Un avocat malaisien" }, { label: "" }, { label: "a" }, { label: "b" }, { label: "c" }]);
    expect(nodes.length).toBe(MAX_NODES);
    expect(nodes[0].photo).toBe("photo-claude-gueant.jpg");
    expect(nodes[1].photo).toBeNull();
  });

  test("un nom de 24 caractères tient sans être coupé", () => {
    const fit = nodeFit("Un milliardaire saoudien");
    expect(fit.lines.join(" ")).not.toContain("…");
    expect(fit.size).toBeGreaterThanOrEqual(44);
  });
});
