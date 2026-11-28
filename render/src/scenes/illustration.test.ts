import { describe, expect, test } from "vitest";
import { layout } from "../theme";
import { illustrationView, reconLabel, RECON_LABEL, TAG_BOTTOM, TAG_TOP } from "./Illustration";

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
