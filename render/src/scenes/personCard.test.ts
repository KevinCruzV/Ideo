import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { personBlock, personBlockTop } from "./PersonCard";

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
