import { describe, expect, it } from "vitest";
import { QUOTE_PLATE, SHEET_SIZES } from "../scenes/Quote";
import { frameScale } from "../scenes/SceneFrame";
import { fileNumber, plateText, sheetLayout } from "./JohnDoe";

describe("fiche John Doe", () => {
  it("met le nom en majuscules sur la plaque", () => {
    expect(plateText("Un avocat malaisien")).toBe("UN AVOCAT MALAISIEN");
  });

  it("écrit INCONNU quand le nom est vide", () => {
    expect(plateText("")).toBe("INCONNU");
    expect(plateText("   ")).toBe("INCONNU");
  });

  it("donne un numéro de dossier stable pour une même plaque", () => {
    expect(fileNumber("UN AVOCAT")).toBe(fileNumber("UN AVOCAT"));
    expect(fileNumber("UN AVOCAT")).toMatch(/^N° 00\d{3}$/);
  });

  it("change de numéro quand la plaque change", () => {
    expect(fileNumber("UN AVOCAT")).not.toBe(fileNumber("UN TÉMOIN"));
  });
});

describe("plaque lisible dans la vue enregistrement", () => {
  const INCONNU_EM = 4.73;
  const PADDING = 12;

  it.each(SHEET_SIZES.map((s) => [s]))("fiche %i : plaque d'au moins 28 px affichés, entière", (sheet) => {
    const side = sheet - 10;
    const layout = sheetLayout(side, side, QUOTE_PLATE);
    expect(layout.plateSize * frameScale("quote")).toBeGreaterThanOrEqual(28);
    expect(INCONNU_EM * layout.plateSize).toBeLessThanOrEqual(side - PADDING);
    expect(layout.plateH).toBeGreaterThanOrEqual(layout.plateSize * 1.05 + layout.numberSize * 1.1 + 1);
  });

  it("les petites fiches des autres scènes gardent leur plaque", () => {
    expect(sheetLayout(200, 200).plateSize).toBe(17);
    expect(sheetLayout(800, 800).plateSize).toBe(56);
    expect(sheetLayout(100, 100).plateH).toBe(24);
    expect(sheetLayout(800, 800).plateH).toBe(120);
  });
});
