import { describe, expect, test } from "vitest";
import { quoteBars, quoteLayout, quoteSize, quoteView, QUOTE_WAVE_W } from "./Quote";
import { showsBackdrop } from "./SceneFrame";
import { SAFE_W } from "./Stage";

describe("vue du témoignage", () => {
  test.each([
    ["", "enregistrement"],
    ["   ", "enregistrement"],
    ["Lettre de Marie", "enregistrement"],
    ["mail interne", "enregistrement"],
    ["MESSAGE vocal", "enregistrement"],
    ["Document judiciaire", "enregistrement"],
    ["Enregistrement téléphonique", "enregistrement"],
    ["Éric Vernier", "temoin"],
    ["Le mailleur", "temoin"],
  ])("« %s » donne %s", (speaker, view) => {
    expect(quoteView(speaker)).toBe(view);
  });
});

describe("mise en page du témoignage", () => {
  test("la citation occupe la largeur utile", () => {
    expect(quoteLayout().width).toBe(SAFE_W);
    expect(quoteLayout().left).toBeGreaterThan(0);
  });

  test("l'onde fait 760 px, plus étroite que la citation", () => {
    expect(QUOTE_WAVE_W).toBe(760);
    expect(QUOTE_WAVE_W).toBeLessThan(SAFE_W);
  });

  test("la taille de la citation vaut 64 (témoin) ou 60 (enregistrement) pour un texte court, et diminue pour un long", () => {
    expect(quoteSize("temoin", "Une opération qui ressemble fortement à un versement")).toBe(64);
    expect(quoteSize("enregistrement", "Je ne veux pas dire que ça vaut 500 000 euros")).toBe(60);
    expect(quoteSize("temoin", "x".repeat(200))).toBeLessThan(64);
    expect(quoteSize("temoin", "x".repeat(200))).toBeGreaterThanOrEqual(40);
  });
});

describe("onde du témoignage", () => {
  const levels = Array.from({ length: 100 }, (_, i) => (i % 10) / 10);

  test("la partie jouée grandit avec les images", () => {
    expect(quoteBars(levels, 0).played).toBe(0);
    const mid = quoteBars(levels, 50);
    expect(mid.played).toBeGreaterThan(0);
    expect(mid.played).toBeLessThan(mid.heights.length);
    expect(quoteBars(levels, 100).played).toBe(mid.heights.length);
  });

  test("les hauteurs restent entre 0 et 1", () => {
    for (const h of quoteBars(levels, 10).heights) {
      expect(h).toBeGreaterThan(0);
      expect(h).toBeLessThanOrEqual(1);
    }
  });
});

describe("fond d'image", () => {
  test("le témoin garde le fond, l'enregistrement non", () => {
    expect(showsBackdrop("quote", { speaker: "Éric Vernier" })).toBe(true);
    expect(showsBackdrop("quote", { speaker: "" })).toBe(false);
    expect(showsBackdrop("quote", { speaker: "Lettre de X" })).toBe(false);
    expect(showsBackdrop("counter", {})).toBe(true);
    expect(showsBackdrop("image", {})).toBe(false);
  });
});
