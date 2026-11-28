import { describe, expect, test } from "vitest";
import { textWidth } from "../text/fit";
import { BRAND_WIDE, layout } from "../theme";
import { ILLUSTRATION_DRIFT, FALLBACK_W, fallbackTextSize, illustrationView, reconLabel, RECON_LABEL, imageTreatment, TAG_BOTTOM, TAG_TOP, TEXT_SIZE_MAX } from "./Illustration";

describe("scène illustration", () => {
  test("avec une image elle s'affiche, sans image elle devient du texte", () => {
    expect(illustrationView({ image: "illus-ab12.png" })).toBe("image");
    expect(illustrationView({})).toBe("text");
    expect(illustrationView({ image: "../x.png" })).toBe("text");
  });

  test("la mention Reconstitution n'existe que pour l'argile", () => {
    expect(RECON_LABEL).toBe("Reconstitution");
    expect(reconLabel("argile")).toBe("Reconstitution");
    expect(reconLabel("trait")).toBeNull();
  });

  test("l'étiquette reste au-dessus des sous-titres", () => {
    expect(TAG_TOP).toBe(layout.captionTop - 140);
    expect(TAG_BOTTOM).toBeLessThanOrEqual(layout.captionTop);
  });
});

describe("texte de repli d'une illustration ratée", () => {
  test("chaque mot tient dans la vraie largeur de la boîte", () => {
    for (const tag of ["Anticonstitutionnellement", "Le commissionnaire", "Le créateur", "Des transferts bancaires"]) {
      const size = fallbackTextSize(tag);
      for (const word of tag.split(" ")) expect(textWidth(word, size) * BRAND_WIDE).toBeLessThanOrEqual(FALLBACK_W);
    }
    expect(fallbackTextSize("Le créateur")).toBe(TEXT_SIZE_MAX);
  });
});

describe("mouvement des illustrations", () => {
  test("même mouvement que la photo, à moitié d'amplitude", () => {
    expect(ILLUSTRATION_DRIFT).toBe(0.5);
  });
});

describe("traitement des dessins au trait", () => {
  test("le trait se fond dans le fond de la vidéo", () => {
    expect(imageTreatment("trait")).toEqual({ filter: "grayscale(1) contrast(1.1)", mixBlendMode: "screen" });
    expect(imageTreatment("argile")).toEqual({});
  });
});
