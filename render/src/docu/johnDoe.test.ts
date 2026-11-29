import { describe, expect, it } from "vitest";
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

describe("plaque de la fiche", () => {
  it("les petites fiches des autres scènes gardent leur plaque", () => {
    expect(sheetLayout(200, 200).plateSize).toBe(17);
    expect(sheetLayout(800, 800).plateSize).toBe(56);
    expect(sheetLayout(100, 100).plateH).toBe(24);
    expect(sheetLayout(800, 800).plateH).toBe(120);
  });
});
