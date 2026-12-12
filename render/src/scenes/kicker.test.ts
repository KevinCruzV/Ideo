import { describe, expect, test } from "vitest";
import { kickerStyle } from "./Kicker";
import { DOCU } from "../docu/tokens";
import { SAFE_L, SAFE_W } from "./Stage";

describe("petit titre", () => {
  test("il est posé sur un bandeau orange, comme les légendes", () => {
    const style = kickerStyle(46, 130, false);
    expect(style.background).toBe(DOCU.accent);
    expect(style.color).toBe(DOCU.ink);
    expect(style.left).toBe(130);
  });

  test("centré, le bandeau reste à la taille du texte", () => {
    const style = kickerStyle(46, 130, true);
    expect(style.left).toBe(SAFE_L + SAFE_W / 2);
    expect(style.transform).toBe("translateX(-50%)");
    expect(style.width).toBeUndefined();
  });
});
