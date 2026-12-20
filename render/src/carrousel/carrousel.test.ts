import { describe, expect, it } from "vitest";
import { CAR_H, CAR_W, coverTitleFit, MARGIN_X, markedRuns, pagePhoto, SAFE_X } from "./layout";

describe("carrousel", () => {
  it("is a 4:5 image", () => {
    expect(CAR_W).toBe(1080);
    expect(CAR_H).toBe(1350);
  });

  it("fits the cover title in three lines", () => {
    const fit = coverTitleFit("Vincent Bolloré giflé au tribunal, le parquet requiert la prison avec sursis contre lui");
    expect(fit.lines.length).toBeLessThanOrEqual(3);
    expect(fit.size).toBeGreaterThanOrEqual(48);
    expect(fit.lines.join(" ")).not.toContain("…");
  });

  it("keeps a short cover title large", () => {
    expect(coverTitleFit("Bolloré giflé").size).toBe(88);
  });

  it("keeps every text inside the 3:4 crop", () => {
    expect(MARGIN_X).toBeGreaterThanOrEqual(SAFE_X);
    expect(SAFE_X).toBeGreaterThanOrEqual(60);
  });

  it("splits marked words", () => {
    expect(markedRuns("Le parquet a **requis** du sursis")).toEqual([
      { text: "Le parquet a ", mark: false },
      { text: "requis", mark: true },
      { text: " du sursis", mark: false },
    ]);
  });

  it("keeps french quotes and colons glued to their words", () => {
    const [run] = markedRuns("il lance : « Vous avez volé »");
    expect(run.text).toBe("il lance\u00a0: «\u00a0Vous avez volé\u00a0»");
  });

  it("ignores an unclosed mark", () => {
    expect(markedRuns("un **mot")).toEqual([{ text: "un mot", mark: false }]);
  });

  it("accepts photos in a sub folder but nothing outside the public folder", () => {
    expect(pagePhoto("photos/bollore.jpg")).toBe("photos/bollore.jpg");
    expect(pagePhoto("../secret.jpg")).toBeNull();
    expect(pagePhoto("/etc/a.jpg")).toBeNull();
    expect(pagePhoto(undefined)).toBeNull();
  });
});
