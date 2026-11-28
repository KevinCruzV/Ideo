import { describe, expect, test } from "vitest";
import { unboundedEm } from "../text/unbounded";
import { STAMP_MIN, stampRoom, stampSize } from "./Stamp";

describe("tampon", () => {
  test.each(["CONDAMNÉ À PERPÉTUITÉ PAR LA FRANCE", "LE MANDAT DOIT DISPARAÎTRE", "COUPABLE D'ASSOCIATION DE MALFAITEURS"])("aucun mot de « %s » n'est coupé", (text) => {
    const size = stampSize(text);
    expect(size).toBeGreaterThanOrEqual(STAMP_MIN);
    for (const word of text.split(" ")) expect(unboundedEm(word) * size).toBeLessThanOrEqual(stampRoom());
  });
});
