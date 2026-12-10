import { describe, expect, it } from "vitest";
import { cloudPart, coverBox, docKeyTop, flyZoom, headlineWords, ringLength, sizeOf } from "./motion";

describe("motion helpers", () => {
  it("measures a circle like its perimeter", () => {
    expect(ringLength(100, 100)).toBeCloseTo(2 * Math.PI * 100, 3);
  });

  it("keeps three words at most for a headline", () => {
    expect(headlineWords("979 sociétés  offshore en plus")).toEqual(["979", "sociétés", "offshore"]);
    expect(headlineWords("   ")).toEqual([]);
    expect(headlineWords("pas un pot-de-vin")).toEqual(["pas", "un", "pot-de-vin"]);
  });

  it("opens the clouds then flies in to the map", () => {
    expect(cloudPart(0)).toBe(0);
    expect(cloudPart(46)).toBe(1);
    expect(cloudPart(200)).toBe(1);
    expect(flyZoom(0)).toBeCloseTo(0.32);
    expect(flyZoom(60)).toBe(1);
  });

  it("places the readable line of a document on its row", () => {
    expect(docKeyTop(0)).toBe(241);
    expect(docKeyTop(8)).toBe(241 + 8 * 54);
  });

  it("covers a box without leaving any gap", () => {
    const placed = coverBox([1000, 500], { left: 0, top: 0, width: 400, height: 400 });
    expect(placed.height).toBe(400);
    expect(placed.width).toBe(800);
    expect(placed.left).toBe(-200);
  });

  it("refuses a broken size", () => {
    expect(sizeOf([800, 1200])).toEqual([800, 1200]);
    expect(sizeOf([0, 1200])).toBeNull();
    expect(sizeOf("800x1200")).toBeNull();
  });
});

describe("portrait framing", () => {
  it("puts a face of reasonable size above the captions", async () => {
    const { subjectBox } = await import("./PortraitMotion");
    const face = [0.35, 0.2, 0.3, 0.2];
    const box = subjectBox([800, 1200], face);
    const faceY = box.top + (face[1] + face[3] / 2) * box.height;
    expect(faceY).toBeCloseTo(900);
    expect(face[2] * box.width).toBeGreaterThanOrEqual(280);
    expect(face[2] * box.width).toBeLessThan(400);
  });
});
