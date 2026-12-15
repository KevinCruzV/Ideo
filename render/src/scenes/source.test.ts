import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, test } from "vitest";
import { columnArea } from "./Column";
import { AREA_BOTTOM_GAP } from "./FitBox";
import { centersText, framedImage } from "./SceneFrame";
import { STAGE_H } from "./Stage";

const SRC = join(__dirname, "..");

const sources = (dir: string): string[] =>
  readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? sources(join(dir, e.name)) : e.name.endsWith(".tsx") ? [join(dir, e.name)] : [],
  );

describe("étiquette de source", () => {
  test("aucun écran ne l'affiche plus", () => {
    const readers = sources(SRC).filter((f) => /props\.source\b/.test(readFileSync(f, "utf8")));
    expect(readers).toEqual([]);
  });

  test("elle ne prend plus de place au bas des écrans texte", () => {
    const area = columnArea({});
    expect(area.top + area.height).toBe(STAGE_H - AREA_BOTTOM_GAP);
    expect(columnArea({ source: "Le Monde, 2019" })).toEqual(area);
  });
});

describe("photo de lieu en cadre", () => {
  test("seule une photo de lieu affichée en cadre est concernée", () => {
    expect(framedImage("image", { image: "photo-img-x.jpg" })).toBe(true);
    expect(framedImage("image", { image: "photo-img-x.jpg", frame: "cadre" })).toBe(true);
    expect(framedImage("image", { image: "photo-img-x.jpg", frame: "plein" })).toBe(false);
    expect(framedImage("image", {})).toBe(false);
    expect(framedImage("person-card", { image: "photo-img-x.jpg" })).toBe(false);
  });
});

describe("surtitre du compteur", () => {
  test("est centré pour le compteur et la citation seulement", () => {
    expect(centersText("counter")).toBe(true);
    expect(centersText("shape-diagram")).toBe(false);
    expect(centersText("quote")).toBe(true);
    expect(centersText(undefined)).toBe(false);
  });
});
