import { FIELD_W, LEDGER_MAX, LEDGER_PAD, LEDGER_W, ledgerEm, ledgerSize } from "./Ledger";
import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { brandEm, counterLayout, counterLook, formatCount, numberIn } from "./Counter";

describe("compteur", () => {
  test("le chiffre est déjà visible à la première image, même quand le compte part de 0", () => {
    expect(numberIn(0)).toBeGreaterThan(0);
    expect(numberIn(0)).toBeLessThan(1);
  });

  test("le chiffre entre en fondu et est complet après quelques images", () => {
    expect(numberIn(-3)).toBe(0);
    expect(numberIn(1)).toBeGreaterThan(numberIn(0));
    expect(numberIn(3)).toBe(1);
    expect(numberIn(30)).toBe(1);
  });
});

describe("mise en page du compteur", () => {
  const usable = (layout.width - layout.safeLeft - layout.safeRight) / layout.safeScale;

  test.each([
    ["717 500 €", 717500],
    ["10 140 000 €", 10140000],
  ])("le nombre %s tient sur une ligne dans la largeur utile, sans dépasser 320 px", (text) => {
    const { size, width } = counterLayout(text);
    expect(size).toBeLessThanOrEqual(320);
    expect(size).toBeGreaterThan(60);
    expect(width).toBeLessThanOrEqual(usable);
    expect(brandEm(text) * size).toBeLessThanOrEqual(usable);
  });

  test("« 717 500 € » remplit au moins 85 % de la largeur utile sans la dépasser", () => {
    const { size } = counterLayout("717 500 €");
    const taken = (brandEm("717 500 €") * size) / usable;
    expect(taken).toBeGreaterThanOrEqual(0.85);
    expect(taken).toBeLessThanOrEqual(1);
  });

  test("un nombre court prend 320 px", () => {
    expect(counterLayout("12").size).toBe(320);
  });

  test("le montant tient dans la feuille, même long", () => {
    for (const text of ["42 €", "717 500 €", "1 234 567 890 €"]) {
      expect(ledgerSize([text]) * ledgerEm(text)).toBeLessThanOrEqual(LEDGER_W - 2 * LEDGER_PAD - FIELD_W);
    }
    expect(ledgerSize(["42 €"])).toBeLessThanOrEqual(LEDGER_MAX);
  });

  test("les lettres larges de l'unité comptent à leur vraie largeur", () => {
    expect(ledgerEm("1 Md$")).toBeGreaterThanOrEqual(0.47 + 0.27 + 1.18 + 0.79 + 0.77);
    expect(ledgerEm("%")).toBeGreaterThanOrEqual(1.21);
  });

  test("le format français garde les espaces entre les milliers", () => {
    expect(formatCount(717500, 0)).toMatch(/^717\s500$/);
  });
});

describe("designs du compteur", () => {
  test("les trois numéros de design donnent trois écrans différents", () => {
    expect(new Set([0, 1, 2].map((v) => counterLook(v))).size).toBe(3);
  });

  test("sans numéro, le compteur garde la fiche de document", () => {
    expect(counterLook(undefined)).toBe("fiche");
    expect(counterLook("x")).toBe("fiche");
  });
});
