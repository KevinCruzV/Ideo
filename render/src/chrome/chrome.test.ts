import { describe, expect, test } from "vitest";
import { CAPTION_FONT, CAPTION_LINE_CHARS, captionLines, captionTokens, captionWord } from "./Captions";
import { actPhoto, CARD_LEFT, CARD_LINE, CARD_ROOM, CARD_SCRIM, cardFades, cardFit, cardParts, cardPhoto, cardScrim } from "./ChapterCard";
import { unboundedEm } from "../text/unbounded";
import { content, layout, safeWindow } from "../theme";

describe("chrome", () => {
  test("le titre d'acte a disparu avant que la scène dessous se découvre", () => {
    const length = 45;
    for (let frame = 0; frame < length; frame++) {
      const { text, scrim } = cardFades(frame, length);
      if (scrim < 1) expect(text).toBe(0);
    }
    expect(cardFades(0, length)).toEqual({ text: 1, scrim: 1 });
    expect(cardFades(length, length).scrim).toBe(0);
  });

  test("un sous-titre n'affiche jamais de tiret cadratin", () => {
    expect(captionWord(`oui${String.fromCharCode(0x2014)}non`)).toBe("oui,non");
    expect(captionWord("mot")).toBe("mot");
  });

  test("les sous-titres tiennent dans la zone sûre de TikTok", () => {
    const half = (content.width / 2) * layout.chromeScale;
    expect(layout.safeCenterX - half).toBeGreaterThanOrEqual(safeWindow.left - 10);
    expect(layout.safeCenterX + half).toBeLessThanOrEqual(safeWindow.right + 10);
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
    expect(cardParts("Acte 3 : ce que ça révèle")).toEqual({ label: "", title: "Ce que ça révèle" });
    expect(cardParts("Act 2: the rules")).toEqual({ label: "", title: "The rules" });
    expect(cardParts("Le dénouement")).toEqual({ label: "", title: "Le dénouement" });
  });

  test("chaque ligne du titre tient entre les marges, mesurée dans sa police", () => {
    const room = CARD_ROOM;
    for (const title of ["Le commanditaire", "Les faux époux", "L'enquête", "Ce que ça révèle", "Les conséquences internationales"]) {
      const fit = cardFit(title);
      for (const line of fit.lines) expect(unboundedEm(line) * fit.size).toBeLessThanOrEqual(room);
    }
  });

  test("un titre court tient sur une seule ligne", () => {
    const fit = cardFit("Qui est Calvi ?");
    expect(fit.lines).toHaveLength(1);
    expect(fit.size).toBeGreaterThanOrEqual(CARD_LINE);
  });

  test("un titre long garde plusieurs lignes en grand", () => {
    const fit = cardFit("Les conséquences internationales");
    expect(fit.lines.length).toBeGreaterThan(1);
  });
});

describe("carton d'acte centré", () => {
  test("le titre est centré sur le même axe que les sous-titres, hors des boutons de TikTok", () => {
    expect(CARD_LEFT + CARD_ROOM / 2).toBe(layout.safeCenterX);
    expect(CARD_LEFT).toBeGreaterThanOrEqual(layout.safeLeft);
    expect(CARD_LEFT + CARD_ROOM).toBeLessThanOrEqual(layout.width - layout.safeRight);
  });
});

describe("carton d'acte sur photo", () => {
  const seg = (props: Record<string, unknown>, brk = false) => ({ kind: "scene", props, break: brk });

  test("il prend la première photo de son acte", () => {
    const segments = [seg({}), seg({ kicker: "Acte 2" }, true), seg({ to: 3 }), seg({ photo: "photo-a.jpg" }), seg({ image: "photo-b.jpg" }, true)];
    expect(actPhoto(segments, 1)).toBe("photo-a.jpg");
    expect(actPhoto(segments, 4)).toBe("photo-b.jpg");
  });

  test("sans photo dans l'acte, le carton reste sur fond noir", () => {
    const segments = [seg({}, true), seg({ to: 3 }), seg({ photo: "photo-a.jpg" }, true)];
    expect(actPhoto(segments, 0)).toBeNull();
  });
});

describe("carton de début d'acte", () => {
  test("il cache entièrement une scène de texte et laisse voir une photo", () => {
    expect(cardScrim("key-title")).toBe(1);
    expect(cardScrim("counter")).toBe(1);
    expect(cardScrim("image")).toBe(CARD_SCRIM);
    expect(cardScrim("illustration")).toBe(CARD_SCRIM);
  });

  test("sur une scène de texte qui a une photo de fond, il se pose sur cette photo", () => {
    const segments = [{ kind: "scene", props: { text: "Titre", backdrop: "photo-img-pont.jpg" }, break: true }];
    expect(actPhoto(segments, 0)).toBe("photo-img-pont.jpg");
    expect(cardPhoto("key-title", "photo-img-pont.jpg")).toBe("photo-img-pont.jpg");
    expect(cardScrim("key-title", "photo-img-pont.jpg")).toBe(CARD_SCRIM);
    expect(cardPhoto("image", "photo-img-pont.jpg")).toBeNull();
    expect(cardPhoto("key-title", null)).toBeNull();
  });
});
