import { describe, expect, test } from "vitest";
import { layout, visibleStageTop } from "../theme";
import { columnArea } from "./Column";
import { AREA_BOTTOM_GAP } from "./FitBox";
import { IMAGE_FRAME } from "./ImageScene";
import { TAG_PAD_BOTTOM, TAG_PAD_TOP } from "./Kicker";
import { bleedSourceTop, centersText, DATE_SIZE, DATE_TOP, framedImage, SOURCE_LINE, SOURCE_SIZE, SOURCE_TAG_SIZE, SOURCE_TOP } from "./SceneFrame";
import { STAGE_H } from "./Stage";

const DATE_BOTTOM = DATE_TOP + 2 * DATE_SIZE * 1.05;

describe("source sur une photo de lieu en cadre", () => {
  test("seule une photo de lieu affichée en cadre est concernée", () => {
    expect(framedImage("image", { image: "photo-img-x.jpg" })).toBe(true);
    expect(framedImage("image", { image: "photo-img-x.jpg", frame: "cadre" })).toBe(true);
    expect(framedImage("image", { image: "photo-img-x.jpg", frame: "plein" })).toBe(false);
    expect(framedImage("image", {})).toBe(false);
    expect(framedImage("person-card", { image: "photo-img-x.jpg" })).toBe(false);
  });

  test("sans surtitre ou avec une date, elle passe juste au-dessus du liseré", () => {
    const top = bleedSourceTop(true, false);
    expect(top + SOURCE_LINE).toBeLessThanOrEqual(IMAGE_FRAME.top);
    expect(top).toBeGreaterThanOrEqual(DATE_BOTTOM);
  });

  test("avec un surtitre, elle passe au-dessus du surtitre", () => {
    const top = bleedSourceTop(true, true);
    expect(top + SOURCE_LINE).toBeLessThanOrEqual(visibleStageTop);
    expect(top).toBeGreaterThanOrEqual(layout.marginTop);
  });

  test("les autres scènes plein cadre gardent la source sous le surtitre", () => {
    expect(bleedSourceTop(false, true)).toBe(visibleStageTop + 64);
    expect(bleedSourceTop(false, false)).toBe(visibleStageTop + 64);
  });
});

describe("source au bas des écrans texte", () => {
  test("le texte s'arrête au-dessus de la source", () => {
    const area = columnArea({ source: "Le Monde, 2019" });
    expect(area.top + area.height).toBeLessThanOrEqual(SOURCE_TOP - 8);
    expect(SOURCE_TOP).toBe(STAGE_H - 40 * 1.6);
  });

  test("sans source, la place du texte ne change pas", () => {
    const area = columnArea({});
    expect(area.top + area.height).toBe(STAGE_H - AREA_BOTTOM_GAP);
    expect(columnArea({ source: "   " })).toEqual(area);
  });
});

describe("surtitre et source du compteur", () => {
  test("sont centrés pour le compteur seulement", () => {
    expect(centersText("counter")).toBe(true);
    expect(centersText("shape-diagram")).toBe(false);
    expect(centersText("quote")).toBe(true);
    expect(centersText(undefined)).toBe(false);
  });
});

describe("étiquette de source", () => {
  test("tient dans la ligne réservée à la source", () => {
    expect(SOURCE_TAG_SIZE * 1.2 + TAG_PAD_TOP + TAG_PAD_BOTTOM).toBeLessThanOrEqual(SOURCE_SIZE * 1.2);
  });
});
