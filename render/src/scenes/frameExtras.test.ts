import { describe, expect, test } from "vitest";
import { bigDate } from "./SceneFrame";

describe("date en gros sur les photos", () => {
  test("un surtitre qui contient une année devient une date en gros", () => {
    expect(bigDate("20 mars 2008")).toBe(true);
    expect(bigDate("1990")).toBe(true);
    expect(bigDate("Mougins, 1998")).toBe(true);
  });

  test("un nom d'acte ou un lieu seul reste un petit surtitre", () => {
    expect(bigDate("Acte 2 : les tableaux")).toBe(false);
    expect(bigDate("Panama")).toBe(false);
    expect(bigDate("Paris 16e")).toBe(false);
  });
});
