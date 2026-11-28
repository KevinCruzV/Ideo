import { describe, expect, test } from "vitest";
import { backdropCues, DISSOLVE, dissolveIn, sceneSpan } from "./flow";

const scene = (type: string, from: number, to: number, props: Record<string, unknown> = {}) => ({ kind: "scene", type, from, to, props });

describe("enchaînement des scènes", () => {
  test("chaque scène sauf la dernière déborde pour un fondu enchaîné", () => {
    const segments = [scene("image", 0, 100), scene("counter", 100, 200)];
    expect(sceneSpan(segments, 0)).toBe(100 + DISSOLVE);
    expect(sceneSpan(segments, 1)).toBe(100);
  });

  test("la première scène est visible tout de suite, les suivantes apparaissent en fondu", () => {
    expect(dissolveIn(0, 0)).toBe(1);
    expect(dissolveIn(0, 1)).toBeLessThan(1);
    expect(dissolveIn(DISSOLVE, 1)).toBe(1);
  });

  test("un même fond sur deux scènes forme une seule suite", () => {
    const segments = [
      scene("illustration", 0, 100, { image: "a.png" }),
      scene("counter", 100, 200, { backdrop: "a.png" }),
      scene("quote", 200, 300, { backdrop: "a.png" }),
      scene("stamp", 300, 400, { backdrop: "b.png" }),
    ];
    const cues = backdropCues(segments);
    expect(cues[0]).toBeNull();
    expect(cues[1]).toEqual({ src: "a.png", runFrom: 100, runTo: 300, enter: "bright" });
    expect(cues[2]).toEqual({ src: "a.png", runFrom: 100, runTo: 300, enter: "same" });
    expect(cues[3]).toEqual({ src: "b.png", runFrom: 300, runTo: 400, enter: "fresh" });
  });
});
