import { describe, expect, it } from "vitest";
import { COVER_BOTTOM, COVER_TOP, coverTagBottom, coverTitleBox, coverTitleFit, lineParts, partTag, TAG_SIZE, TITLE_BOTTOM, TITLE_MAX, TITLE_MAX_X, TITLE_MIN_X } from "./Cover";

describe("cover", () => {
  it("shows the part tag only for a series", () => {
    expect(partTag("Partie", 1, 1)).toBeNull();
    expect(partTag("Partie", 2, 3)).toBe("Partie 2");
    expect(partTag("Partie", 3, 3, "Partie finale")).toBe("Partie finale");
    expect(partTag("Partie", 2, 3, "Partie finale")).toBe("Partie 2");
    expect(partTag("Partie", 1, 1, "Partie finale")).toBeNull();
  });

  it("puts the part tag above the title, inside the 3:4 crop, even for a five line title", () => {
    const title = "Pourquoi 1,5 milliard de personnes dorment mal la nuit ?!".padEnd(60, ".");
    const fit = coverTitleFit(title);
    const box = coverTitleBox(fit.lines.length, fit.size);
    const bottom = 1920 - coverTagBottom(fit.lines.length, fit.size);
    expect(bottom).toBeLessThan(box.top);
    expect(bottom - TAG_SIZE * 1.1).toBeGreaterThanOrEqual(COVER_TOP);
  });

  it("keeps a 60 character title inside the 3:4 crop of the profile grid", () => {
    const title = "Pourquoi 1,5 milliard de personnes dorment mal la nuit ?!".padEnd(60, ".");
    expect(title.length).toBe(60);
    const fit = coverTitleFit(title);
    expect(fit.lines.join(" ")).not.toContain("…");
    const box = coverTitleBox(fit.lines.length, fit.size);
    expect(box.top).toBeGreaterThanOrEqual(COVER_TOP);
    expect(box.bottom).toBeLessThanOrEqual(COVER_BOTTOM);
    expect(box.bottom).toBe(TITLE_BOTTOM);
  });

  it("never exceeds 96 px and keeps the title in the safe window", () => {
    expect(coverTitleFit("Le ciel").size).toBe(TITLE_MAX);
    expect(TITLE_MAX).toBe(96);
    expect(TITLE_MIN_X).toBe(130);
    expect(TITLE_MAX_X).toBe(860);
  });

  it("marks the accent word even when it sits on the second line", () => {
    const parts = lineParts(["Pourquoi l'État", "a peur des"], "peur");
    expect(parts[0].mark).toBe("");
    expect(parts[1]).toEqual({ before: "a ", mark: "peur", after: " des" });
  });
});
