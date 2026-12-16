import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { hookFrameType, hookView, OPENING_ALIGN, OPENING_LEFT, OPENING_W, recapTag } from "./Hook";
import { DATE_ALIGN, DATE_LEFT, DATE_W } from "./SceneFrame";

describe("accroche et question de fin", () => {
  test("l'accroche s'ouvre sur une photo quand il y en a une", () => {
    expect(hookView({ text: "Dis-moi pourquoi", photo: "photo-a-b.jpg" })).toBe("photo");
    expect(hookView({ text: "Dis-moi pourquoi" })).toBe("text");
  });

  test("la question de fin n'est jamais écrite en grand", () => {
    expect(hookView({ text: "Et toi ?", role: "question", photo: "photo-a-b.jpg" })).toBe("photo");
    expect(hookView({ text: "Et toi ?", role: "question" })).toBe("none");
  });

  test("la photo de l'accroche est en plein cadre", () => {
    expect(hookFrameType({ photo: "photo-a-b.jpg" })).toBe("image");
    expect(hookFrameType({ text: "x" })).toBeUndefined();
  });
});

describe("numéro de partie au rappel", () => {
  test("le rappel porte le numéro de la partie à partir de la deuxième", () => {
    expect(recapTag({ part: 2, total: 3, label: "Partie" })).toBe("Partie 2");
    expect(recapTag({ part: 1, total: 3, label: "Partie" })).toBeNull();
    expect(recapTag({ part: 1, total: 1, label: "Partie" })).toBeNull();
    expect(recapTag(undefined)).toBeNull();
  });
});

describe("gros textes centrés", () => {
  test("le titre d'ouverture est calé à gauche, comme la date", () => {
    expect(OPENING_LEFT).toBe(layout.safeLeft);
    expect(OPENING_ALIGN).toBe("left");
    expect(OPENING_LEFT + OPENING_W).toBeLessThanOrEqual(layout.width - layout.safeRight);
  });

  test("la date en grand est calée à gauche, sur la marge des étiquettes", () => {
    expect(DATE_LEFT).toBe(layout.safeLeft);
    expect(DATE_ALIGN).toBe("left");
    expect(DATE_LEFT + DATE_W).toBeLessThanOrEqual(layout.width - layout.safeRight);
  });
});
