import { describe, expect, test } from "vitest";
import { circledRow, timelineRows } from "./Timeline";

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
    expect(rows.map((r) => r.date ?? r.label)).toEqual(["1880", "1885", "2020"]);
  });
});

describe("frise en chronologie tapée", () => {
  test("seule la dernière date des repères est entourée", () => {
    const rows = timelineRows(
      { start: "1880", end: "2020", marks: [{ at: "1945", label: "Il livre ses camarades" }, { at: "Années 50", label: "Il espionne" }] },
      [],
      0,
      100,
    );
    expect(circledRow(rows)).toBe(2);
  });

  test("sans date, rien n'est entouré", () => {
    const rows = timelineRows({ marks: [{ label: "Sans date" }] }, [], 0, 100);
    expect(circledRow(rows)).toBe(-1);
  });
});
