import { describe, expect, test } from "vitest";
import { bigDate, keepDay } from "./SceneFrame";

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

  test("un numéro de vol, un article de loi ou un montant n'est pas une date", () => {
    expect(bigDate("Vol 1549")).toBe(false);
    expect(bigDate("vol. 1549")).toBe(false);
    expect(bigDate("Article 1240")).toBe(false);
    expect(bigDate("n° 1789")).toBe(false);
    expect(bigDate("1000 euros")).toBe(false);
    expect(bigDate("2000 euros")).toBe(false);
    expect(bigDate("1999 €")).toBe(false);
    expect(bigDate("1500 km")).toBe(false);
    expect(bigDate("1800 m")).toBe(false);
    expect(bigDate("1499")).toBe(false);
    expect(bigDate("21000")).toBe(false);
  });

  test("une année seule, avec un jour ou un lieu reste une date", () => {
    expect(bigDate("Mars 1998")).toBe(true);
    expect(bigDate("1500")).toBe(true);
    expect(bigDate("2099")).toBe(true);
  });
});

describe("jour et mois sur la même ligne", () => {
  test("le jour reste collé au mois", () => {
    expect(keepDay("Genève, 10 août 1983")).toBe("Genève, 10\u00a0août 1983");
    expect(keepDay("1er mai 2001")).toBe("1er\u00a0mai 2001");
    expect(keepDay("Londres, juin 1982")).toBe("Londres, juin 1982");
  });
});
