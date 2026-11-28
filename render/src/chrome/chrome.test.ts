import { describe, expect, test } from "vitest";
import { CAPTION_FONT, CAPTION_LINE_CHARS, captionLines, captionTokens, captionWord } from "./Captions";
import { CHAPTER_TOP, chapterBottom, chapterBoxRight, chapterFit, chapterText } from "./ChapterLabel";
import { cardParts } from "./ChapterCard";
import { watermarkLeft } from "./Watermark";
import { content, layout, safeWindow, visibleStageTop } from "../theme";
import { progressTicks } from "./Progress";

const single = { part: 1, total: 1, title: "L'oubli", label: "Partie" };
const series = { part: 2, total: 3, title: "Le sommeil", label: "Partie" };
const segments = [
  { from: 0, to: 90 },
  { from: 90, to: 300 },
  { from: 300, to: 360 },
];

describe("chrome", () => {
  test("un sous-titre n'affiche jamais de tiret cadratin", () => {
    expect(captionWord(`oui${String.fromCharCode(0x2014)}non`)).toBe("oui,non");
    expect(captionWord("mot")).toBe("mot");
  });

  test("le titre et le nom de la chaîne restent sous la barre d'état et les onglets de TikTok, hors des boutons de droite", () => {
    expect(CHAPTER_TOP).toBeGreaterThanOrEqual(240);
    expect(layout.marginTop).toBeGreaterThanOrEqual(240);
    expect(layout.marginSide).toBeGreaterThanOrEqual(safeWindow.left);
    expect(layout.width - layout.safeRight).toBeLessThanOrEqual(870);
    expect(layout.marginSide + 520).toBeLessThan(layout.width - layout.safeRight - 190);
  });

  test("le titre ne touche jamais le nom de la chaîne : au moins 40 px d'écart, même sur le titre le plus long", () => {
    const titles = ["L'oubli", "Le sommeil", "Un titre beaucoup trop long qui ne tiendrait jamais sur une seule ligne", "Pourquoi on oublie vite ce qu on lit", "Leclerc ou Aldi, qui vole le plus ?"];
    for (const watermark of ["@idevideos", "Ideo"]) {
      for (const title of titles) {
        for (const chapter of [{ part: 8, total: 8, title, label: "Partie" }, { part: 1, total: 1, title, label: "Partie" }]) {
          expect(watermarkLeft(watermark) - chapterBoxRight(chapter, watermark), `${watermark} / ${chapterText(chapter)}`).toBeGreaterThanOrEqual(40);
        }
      }
    }
  });

  test("les sous-titres et la barre de progression tiennent dans la zone sûre de TikTok", () => {
    const half = (content.width / 2) * layout.chromeScale;
    expect(layout.safeCenterX - half).toBeGreaterThanOrEqual(safeWindow.left - 10);
    expect(layout.safeCenterX + half).toBeLessThanOrEqual(safeWindow.right + 10);
  });

  test("une vidéo seule n'affiche que le titre", () => {
    expect(chapterText(single)).toBe("L'oubli");
    expect(chapterText(series)).toBe("Partie 2 · Le sommeil");
  });

  test("le titre de chapitre tient sur trois lignes au plus au-dessus de la scène", () => {
    const long = { part: 8, total: 8, title: "Un titre beaucoup trop long qui ne tiendrait jamais sur une seule ligne du bandeau, ni sur deux, ni même sur trois lignes quand on continue d'ajouter des mots", label: "Partie" };
    const fit = chapterFit(long);
    expect(fit.lines.length).toBeLessThanOrEqual(3);
    expect(fit.size).toBeLessThan(30);
    expect(chapterBottom(long)).toBeLessThan(visibleStageTop);
    expect(chapterFit(single).size).toBe(30);
    expect(chapterBottom(series)).toBeLessThan(visibleStageTop);
  });

  test("une vidéo seule a un trait par segment", () => {
    const ticks = progressTicks(single, segments, 194, 360);
    expect(ticks.map((t) => t.weight)).toEqual([90, 210, 60]);
    expect(ticks[0].fill).toBe(1);
    expect(ticks[1].fill).toBeCloseTo(0.5, 2);
    expect(ticks[2].fill).toBe(0);
  });

  test("une partie d'une série n'affiche que sa propre barre", () => {
    const ticks = progressTicks(series, segments, 179.5, 360);
    expect(ticks).toHaveLength(1);
    expect(ticks[0].fill).toBeCloseTo(0.5, 2);
  });

  test("la dernière partie d'une série n'affiche aussi qu'une barre", () => {
    const last = { ...series, part: 3 };
    expect(progressTicks(last, segments, 0, 360)).toEqual([{ weight: 1, fill: 0 }]);
    expect(progressTicks(last, segments, 359, 360)).toEqual([{ weight: 1, fill: 1 }]);
  });
});

describe("sous-titres", () => {
  test("une phrase courte tient sur une ligne", () => {
    const lines = captionLines("a".repeat(9) + " " + "b".repeat(10));
    expect(lines).toHaveLength(1);
  });

  test("un texte de 60 caractères fait deux lignes de 32 au plus", () => {
    const text = "alpha bravo charlie delta echo foxtrot golf hotel india juli";
    expect(text).toHaveLength(60);
    const lines = captionLines(text);
    expect(lines).toHaveLength(2);
    lines.forEach((line) => expect(line.length).toBeLessThanOrEqual(CAPTION_LINE_CHARS));
    expect(lines.join(" ")).toBe(text);
  });

  test("jamais plus de deux lignes", () => {
    expect(captionLines("mot ".repeat(30).trim()).length).toBeLessThanOrEqual(2);
    expect(CAPTION_FONT).toBe(46);
  });
});

describe("ponctuation isolée", () => {
  test("un point d'interrogation seul rejoint le mot d'avant", () => {
    const tokens = captionTokens([
      { w: "bataille", from: 0, to: 5 },
      { w: "?", from: 5, to: 6 },
      { w: "Ça", from: 6, to: 9 },
    ]);
    expect(tokens.map((t) => t.w)).toEqual(["bataille ?", "Ça"]);
    expect(tokens[0].to).toBe(6);
  });
});

describe("carton de chapitre", () => {
  test("le libellé et le titre viennent du kicker, dans n'importe quelle langue", () => {
    expect(cardParts("Acte 3 : ce que ça révèle")).toEqual({ label: "Acte 3", title: "Ce que ça révèle" });
    expect(cardParts("Act 2: the rules")).toEqual({ label: "Act 2", title: "The rules" });
    expect(cardParts("Le dénouement")).toEqual({ label: "", title: "Le dénouement" });
  });
});
