import { describe, expect, test } from "vitest";
import { timelineRows } from "./Timeline";

describe("frise", () => {
  test("une borne qui répète l'année d'un repère n'est pas affichée deux fois", () => {
    const rows = timelineRows(
      { start: "2006", end: "2019", marks: [{ at: "2006", label: "Devient Gemalto" }, { at: "2019", label: "Rachetée par Thales" }] },
      [],
      0,
      100,
    );
    expect(rows.map((r) => r.label)).toEqual(["Devient Gemalto", "Rachetée par Thales"]);
  });

  test("une borne plus large que les repères reste affichée", () => {
    const rows = timelineRows({ start: "1880", end: "2020", marks: [{ at: "1885", label: "Ebbinghaus publie" }] }, [], 0, 100);
    expect(rows.map((r) => r.label)).toEqual(["1880", "Ebbinghaus publie", "2020"]);
  });
});
