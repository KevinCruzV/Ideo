import { describe, expect, it } from "vitest";
import { bgAlpha, contrast, DOCU, markParts } from "./tokens";

describe("jetons docu", () => {
  it("garde un contraste lisible", () => {
    expect(contrast(DOCU.ink, DOCU.bg)).toBeGreaterThanOrEqual(15);
    expect(contrast(DOCU.mute, DOCU.bg)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(DOCU.ink, DOCU.accent)).toBeGreaterThanOrEqual(3);
    expect(contrast(DOCU.ink, DOCU.panel)).toBeGreaterThanOrEqual(4.5);
  });

  it("donne le fond avec une transparence", () => {
    expect(bgAlpha(0.85)).toBe("rgba(13,15,18,0.85)");
  });

  it("découpe le mot surligné sans tenir compte de la casse", () => {
    expect(markParts("Pourquoi l'État a peur des influenceurs", "peur")).toEqual({
      before: "Pourquoi l'État a ",
      mark: "peur",
      after: " des influenceurs",
    });
    expect(markParts("Pourquoi l'État a PEUR", "peur")?.mark).toBe("PEUR");
  });

  it("ignore les espaces autour du mot surligné", () => {
    expect(markParts("Pourquoi l'État a peur", "  peur ")).toEqual({ before: "Pourquoi l'État a ", mark: "peur", after: "" });
    expect(markParts("Titre", "   ")).toBeNull();
  });

  it("renvoie null sans mot trouvé", () => {
    expect(markParts("Titre", "absent")).toBeNull();
    expect(markParts("Titre")).toBeNull();
  });
});
