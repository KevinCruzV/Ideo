import { describe, expect, test } from "vitest";
import { EXTRACT_TAG, quoteBars, quoteParts, quoteSize, quoteView, QUOTE_SIZES, timecode } from "./Quote";
import { showsBackdrop } from "./SceneFrame";

describe("vue de la citation", () => {
  test.each([
    ["", "audio"],
    ["Éric Vernier", "audio"],
    ["Enregistrement téléphonique", "audio"],
    ["Témoin anonyme", "audio"],
    ["Lettre d'un expert en tableaux", "document"],
    ["Mail de sa conseillère, 2010", "document"],
    ["Acte de vente", "document"],
    ["Rapport de la police", "document"],
    ["Maillard", "audio"],
    ["Documentaliste du tribunal", "audio"],
  ])("« %s » donne %s", (speaker, view) => {
    expect(quoteView(speaker)).toBe(view);
  });

  test("sans nom, l'étiquette dit Extrait", () => {
    expect(quoteParts("").tag).toBe(EXTRACT_TAG);
  });

  test("un enregistrement montre un téléphone, pas une personne nommée", () => {
    expect(quoteParts("Enregistrement téléphonique").phone).toBe(true);
    expect(quoteParts("Éric Vernier").phone).toBe(false);
  });

  test("toutes les citations ont le fond de l'acte", () => {
    expect(showsBackdrop("quote")).toBe(true);
  });
});

describe("taille de la citation", () => {
  test("la même longueur donne toujours la même taille", () => {
    expect(quoteSize("a".repeat(50))).toBe(quoteSize("b".repeat(50)));
  });

  test("plus le texte est long, plus il est petit, sans descendre sous le dernier palier", () => {
    const sizes = [10, 80, 130, 200].map((n) => quoteSize("x".repeat(n)));
    for (let i = 1; i < sizes.length; i++) expect(sizes[i]).toBeLessThanOrEqual(sizes[i - 1]);
    expect(sizes[3]).toBe(QUOTE_SIZES[QUOTE_SIZES.length - 1][1]);
  });
});

describe("onde et compteur", () => {
  test("l'onde avance avec le son", () => {
    const levels = Array.from({ length: 100 }, () => 0.5);
    expect(quoteBars(levels, 0).played).toBe(0);
    expect(quoteBars(levels, 50).played).toBeGreaterThan(0);
    expect(quoteBars(levels, 100).played).toBe(quoteBars(levels, 100).heights.length);
  });

  test("le compteur compte en minutes et secondes", () => {
    expect(timecode(0)).toBe("00:00");
    expect(timecode(95)).toBe("00:03");
    expect(timecode(30 * 75)).toBe("01:15");
  });
});

describe("documents lus", () => {
  test.each(["Compte rendu, mai 2009", "Compte-rendu de réunion", "Carnet de Choukri Ghanem"])("« %s » s'affiche sur une feuille", (speaker) => {
    expect(quoteView(speaker)).toBe("document");
  });
});
