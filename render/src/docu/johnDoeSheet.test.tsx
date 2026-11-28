import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { LINE, NODE_PHOTO, NodeSheet } from "../scenes/Board";
import { personPlate } from "../scenes/PersonCard";
import { fileNumber, JohnDoe, plateText, sheetLayout } from "./JohnDoe";

const MINI = NODE_PHOTO - 2 * LINE;

describe("fiche John Doe dessinée", () => {
  it("la mini fiche écrit le nom sur la plaque", () => {
    const html = renderToStaticMarkup(<JohnDoe width={MINI} height={MINI} plate="Un avocat" />);
    expect(html).toContain("UN AVOCAT");
    expect(html).not.toContain("INCONNU");
  });

  it("le nœud du schéma passe son nom à la fiche", () => {
    const html = renderToStaticMarkup(<NodeSheet label="Un témoin" />);
    expect(html).toContain("UN TÉMOIN");
    expect(html).toContain(fileNumber(plateText("Un témoin")));
  });

  it("la fiche d'une personne sans photo porte son nom", () => {
    expect(plateText(personPlate({ name: "Un avocat malaisien" }))).toBe("UN AVOCAT MALAISIEN");
    expect(plateText(personPlate({}))).toBe("INCONNU");
  });

  it("deux noms différents donnent deux numéros de dossier", () => {
    expect(fileNumber(plateText("Un avocat"))).not.toBe(fileNumber(plateText("Un témoin")));
    expect(fileNumber(plateText("Jean Dupont"))).not.toBe(fileNumber(plateText("Marie Durand")));
  });

  it.each([
    [MINI, MINI],
    [1080, 1000],
  ])("les graduations ne se touchent pas (%i x %i)", (width, height) => {
    const sheet = sheetLayout(width, height);
    expect(sheet.labels[0].value).toBe(200);
    for (let i = 1; i < sheet.labels.length; i++) {
      expect(sheet.labels[i].y - sheet.labels[i - 1].y).toBeGreaterThanOrEqual(sheet.labelSize + 2);
    }
    expect(Math.max(...sheet.labels.map((l) => l.y))).toBeLessThanOrEqual(sheet.field);
  });
});
