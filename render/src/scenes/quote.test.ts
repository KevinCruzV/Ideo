import { describe, expect, test } from "vitest";
import { BLOCK_BOTTOM, quoteBars, quoteFit, quoteHeight, quoteLayout, quoteParts, quoteSize, quoteView, QUOTE_WAVE_W } from "./Quote";
import { showsBackdrop } from "./SceneFrame";
import { SAFE_W } from "./Stage";

describe("vue du témoignage", () => {
  test.each([
    ["", "temoin"],
    ["   ", "temoin"],
    ["Lettre de Marie", "enregistrement"],
    ["Lettres de prison", "enregistrement"],
    ["mail interne", "enregistrement"],
    ["MESSAGE vocal", "enregistrement"],
    ["Messages de la banque", "enregistrement"],
    ["Document judiciaire", "enregistrement"],
    ["Article du Monde, 2012", "enregistrement"],
    ["Enregistrement téléphonique", "enregistrement"],
    ["Témoin anonyme", "enregistrement"],
    ["TÉMOIN", "enregistrement"],
    ["anonyme", "enregistrement"],
    ["Éric Vernier", "temoin"],
    ["Le mailleur", "temoin"],
    ["Maillard", "temoin"],
    ["Mailys Durand", "temoin"],
    ["Messager", "temoin"],
    ["Documentaliste du tribunal", "temoin"],
    ["Témoins de Jéhovah", "temoin"],
    ["Enregistrements", "temoin"],
  ])("« %s » donne %s", (speaker, view) => {
    expect(quoteView(speaker)).toBe(view);
  });
});

describe("éléments du témoignage", () => {
  test("speaker vide : extrait sur le fond, sans fiche", () => {
    expect(quoteParts("")).toEqual({ view: "temoin", sheet: false, dot: false, topLine: null, tag: "Extrait" });
  });

  test("une personne nommée : témoin, étiquette à son nom", () => {
    expect(quoteParts("Éric Vernier")).toEqual({ view: "temoin", sheet: false, dot: false, topLine: null, tag: "Éric Vernier" });
  });

  test.each(["Enregistrement téléphonique", "Témoin anonyme", "Anonyme"])("« %s » : enregistrement avec fiche John Doe", (speaker) => {
    expect(quoteParts(speaker)).toEqual({ view: "enregistrement", sheet: true, dot: true, topLine: "Enregistrement", tag: speaker });
  });

  test.each(["Lettre de Marie", "Mail de sa conseillère, 2010", "Documents saisis"])("« %s » : document sans fiche ni point, nommé une seule fois", (speaker) => {
    expect(quoteParts(speaker)).toEqual({ view: "enregistrement", sheet: false, dot: false, topLine: null, tag: speaker });
  });
});

describe("mise en page du témoignage", () => {
  test("la citation occupe la largeur utile", () => {
    expect(quoteLayout().width).toBe(SAFE_W);
    expect(quoteLayout().left).toBeGreaterThan(0);
  });

  test("l'onde tient dans la largeur utile et reste large", () => {
    expect(QUOTE_WAVE_W).toBeLessThanOrEqual(SAFE_W);
    expect(QUOTE_WAVE_W).toBeGreaterThanOrEqual(900);
  });

  test("tailles de départ : 84 (témoin), 79 (enregistrement), réduites pour un long texte", () => {
    expect(quoteSize("temoin", "Une opération qui ressemble")).toBe(84);
    expect(quoteSize("enregistrement", "Je ne veux pas", true)).toBe(79);
    expect(quoteSize("temoin", "x".repeat(200))).toBeLessThan(84);
    expect(quoteSize("temoin", "x".repeat(200))).toBeGreaterThanOrEqual(44);
  });

  test.each([
    ["temoin", true],
    ["enregistrement", true],
    ["enregistrement", false],
  ] as const)("une citation de 200 caractères tient avant la ligne de source (%s, fiche %s)", (view, sheet) => {
    const text = "x".repeat(200);
    const fit = quoteFit(view, text, sheet);
    expect(quoteLayout(view).top + quoteHeight(view, text, fit.size, fit.sheet)).toBeLessThanOrEqual(BLOCK_BOTTOM);
  });

  test("la fiche rétrécit quand le texte est long, sans disparaître", () => {
    expect(quoteFit("enregistrement", "court", true).sheet).toBe(395);
    const long = quoteFit("enregistrement", "x".repeat(200), true);
    expect(long.sheet).toBeLessThan(395);
    expect(long.sheet).toBeGreaterThanOrEqual(190);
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
    expect(showsBackdrop("quote", { speaker: "" })).toBe(true);
    expect(showsBackdrop("quote", { speaker: "Maillard" })).toBe(true);
    expect(showsBackdrop("quote", { speaker: "Lettre de X" })).toBe(false);
    expect(showsBackdrop("quote", { speaker: "Témoin anonyme" })).toBe(false);
    expect(showsBackdrop("counter", {})).toBe(true);
    expect(showsBackdrop("image", {})).toBe(false);
  });
});
