import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { MAX_DROP, personBlock, personBlockTop, photoDrop } from "./PersonCard";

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
