import { describe, expect, test } from "vitest";
import { biggestIndex, cleanItems, initials, listRows, photoSource, str, strList, unitList } from "./coerce";
import { fitText, splitKey, textWidth } from "../text/fit";
import { cellAts } from "./IconGrid";
import { rowSize } from "./Rows";
import { quoteSize } from "./Quote";
import { CAPTION_FONT } from "../chrome/Captions";
import { layout } from "../theme";
import { fadeOf } from "./Fade";
import { sideParts } from "./Versus";
import { enterFor, stateIndex, stateTimes } from "./timing";

describe("coerce", () => {
  test("les props mal typées donnent des valeurs sûres", () => {
    expect(str(null)).toBe("");
    expect(str(42)).toBe("42");
    expect(str({ text: "objet" })).toBe("objet");
    expect(str("a \u2014 b")).toBe("a , b");
    expect(strList("un;deux", 6)).toEqual(["un", "deux"]);
    expect(strList([1, null, "trois"], 6)).toEqual(["1", "trois"]);
    expect(unitList([1, "0.5", null, 2], 8)).toEqual([0.5, 0.25, 0, 1]);
    expect(cleanItems([{ el: "a", at: 3 }, { el: "b" }, "x", null])).toEqual([{ el: "a", at: 3 }]);
  });

  test("initiales", () => {
    expect(initials("Hermann Ebbinghaus")).toBe("HE");
    expect(initials("Marie Curie-Skłodowska")).toBe("MS");
    expect(initials("")).toBe("?");
  });
});

describe("listRows", () => {
  test("garde les textes non vides, nettoyés", () => {
    expect(listRows(["A", "", " B ", 3, "C"])).toEqual(["A", "B", "C"]);
  });

  test("coupe à six lignes", () => {
    expect(listRows(["1", "2", "3", "4", "5", "6", "7", "8"])).toHaveLength(6);
  });

  test("accepte un maximum choisi, neuf pour la grille d'icônes", () => {
    const nine = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"];
    expect(listRows(nine, 9)).toHaveLength(9);
    expect(listRows(nine)).toHaveLength(6);
  });

  test("lit le libellé des objets", () => {
    expect(listRows([{ label: "X" }])).toEqual(["X"]);
  });
});

describe("taille des lignes", () => {
  test("une liste courte s'affiche nettement plus gros que les sous-titres", () => {
    for (const n of [1, 2, 3]) expect(rowSize(n) * layout.safeScale).toBeGreaterThanOrEqual(CAPTION_FONT * 1.4);
  });

  test("même six lignes restent plus grosses que les sous-titres", () => {
    expect(rowSize(6) * layout.safeScale).toBeGreaterThan(CAPTION_FONT);
    expect(rowSize(9)).toBe(rowSize(6));
    for (let n = 1; n < 9; n++) expect(rowSize(n + 1)).toBeLessThanOrEqual(rowSize(n));
  });

  test("une citation s'affiche plus gros que les sous-titres", () => {
    expect(quoteSize("x".repeat(200)) * layout.safeScale).toBeGreaterThan(CAPTION_FONT);
  });
});

describe("fit", () => {
  test("le texte tient dans la largeur et le nombre de lignes", () => {
    const long = "un texte très long qui ne tiendra jamais sur une seule ligne de neuf cents pixels à cette taille";
    const fit = fitText(long, { maxWidth: 900, maxLines: 2, max: 96, min: 44 });
    expect(fit.lines.length).toBeLessThanOrEqual(2);
    expect(fit.size).toBeGreaterThanOrEqual(44);
    fit.lines.forEach((l) => expect(textWidth(l, fit.size) + fit.size * 0.6).toBeLessThanOrEqual(900));
  });

  test("le mot clé est trouvé ou le plus long est choisi", () => {
    expect(splitKey("La courbe de l'oubli", "l'oubli")).toEqual({ before: "La courbe de", key: "l'oubli", after: "" });
    expect(splitKey("Dis-moi pourquoi tu oublies").key).toBe("pourquoi");
    expect(splitKey("").key).toBe("");
  });
});

describe("timing", () => {
  const items = [
    { el: "values.1", at: 120 },
    { el: "values.2", at: 5000 },
  ];
  test("les images absolues deviennent locales et restent dans le segment", () => {
    expect(enterFor("values.0", items, 100, 190)).toBe(0);
    expect(enterFor("values.1", items, 100, 190)).toBe(20);
    expect(enterFor("values.2", items, 100, 190)).toBe(82);
  });

  test("l'état courant suit les éléments ou se répartit seul", () => {
    const listed = stateTimes("states", 3, [{ el: "states.1", at: 130 }, { el: "states.2", at: 160 }], 100, 190);
    expect(listed).toEqual([0, 30, 60]);
    expect(stateIndex(listed, 45)).toBe(1);
    expect(stateTimes("states", 3, [], 0, 90)).toEqual([0, 30, 60]);
  });
});

describe("photoSource", () => {
  test("accepte un nom de fichier image du job et rien d'autre", () => {
    expect(photoSource("photo.jpg")).toBe("photo.jpg");
    expect(photoSource("photo.png")).toBe("photo.png");
    expect(photoSource("photo-marie-curie.jpg")).toBe("photo-marie-curie.jpg");
    expect(photoSource(true)).toBeNull();
    expect(photoSource("../secret.jpg")).toBeNull();
    expect(photoSource("http://x/y.jpg")).toBeNull();
    expect(photoSource("photo.gif")).toBeNull();
  });
});

describe("grille", () => {
  test("la première cellule est visible dès l'image 0", () => {
    const ats = cellAts(3, [{ el: "cells.0", at: 140 }, { el: "cells.1", at: 160 }], 100, 190);
    expect(ats[0]).toBeLessThanOrEqual(0);
    expect(fadeOf(0, ats[0])).toBeGreaterThanOrEqual(0.5);
    expect(ats[1]).toBe(60);
  });
});

describe("biggestIndex", () => {
  test("donne l'indice de la plus grande valeur numérique", () => {
    expect(biggestIndex([1, 2])).toBe(1);
    expect(biggestIndex([3, "x", 3])).toBe(0);
    expect(biggestIndex([])).toBe(-1);
    expect(biggestIndex(["a", null])).toBe(-1);
  });
});

describe("sideParts", () => {
  test("sépare le libellé de la valeur au premier deux-points", () => {
    expect(sideParts("Presse : 16 M€ d'aides")).toEqual({ label: "Presse", value: "16 M€ d'aides" });
    expect(sideParts("Equity: by weight")).toEqual({ label: "Equity", value: "by weight" });
    expect(sideParts("Créateurs")).toEqual({ label: "", value: "Créateurs" });
  });

  test("le plafond de 24 caractères ne porte que sur la valeur", () => {
    const value = "a".repeat(24);
    expect(sideParts(`Presse : ${value}`)).toEqual({ label: "Presse", value });
    expect(sideParts(`Presse : ${value}bcd`).value).toBe(value);
  });
});

describe("apparitions", () => {
  test("un élément apparaît d'un coup, sans fondu", () => {
    expect(fadeOf(9, 10)).toBe(0);
    expect(fadeOf(10, 10)).toBe(1);
    expect(fadeOf(11, 10)).toBe(1);
  });
});
