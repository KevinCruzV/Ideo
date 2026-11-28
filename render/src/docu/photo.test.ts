import { describe, expect, it } from "vitest";
import { bottomGradient, drift, originFraction, overhang, photoMotion, PHOTO_FILTER, TOP_SCRIM_END, topGradient } from "./Photo";

describe("voiles de photo", () => {
  it("le voile du haut assombrit l'en-tête puis s'efface avant le quart de la hauteur", () => {
    expect(topGradient()).toBe("linear-gradient(to bottom, rgba(13,15,18,0.85) 0%, transparent 22%)");
    expect(TOP_SCRIM_END).toBeLessThanOrEqual(25);
  });

  it("le dégradé du bas commence plus tôt sur la couverture", () => {
    expect(bottomGradient()).toBe("linear-gradient(to bottom, transparent 55%, #0d0f12 100%)");
    expect(bottomGradient(40)).toBe("linear-gradient(to bottom, transparent 40%, #0d0f12 100%)");
  });
});

describe("traitement de la photo", () => {
  it("passe la photo en gris contrasté et sombre", () => {
    expect(PHOTO_FILTER).toBe("grayscale(.65) contrast(1.08) brightness(.82)");
  });
});

describe("mouvement continu", () => {
  it("démarre dès la première image et finit à l'autre bout", () => {
    const start = drift(0, 100, 0);
    const end = drift(100, 100, 0);
    expect(start.scale).toBeCloseTo(1.06, 6);
    expect(end.scale).toBeCloseTo(1.12, 6);
    expect(start.x).toBeCloseTo(-0.02, 6);
    expect(end.x).toBeCloseTo(0.02, 6);
  });

  it("alterne le sens d'une scène à l'autre", () => {
    expect(drift(0, 100, 1).x).toBeCloseTo(0.02, 6);
    expect(drift(100, 100, 1).x).toBeCloseTo(-0.02, 6);
    expect(drift(50, 100, 0).x).toBeCloseTo(0, 6);
  });

  it("ne saute jamais d'une image à l'autre et reste dans ses bornes", () => {
    let last = drift(0, 90, 0);
    for (let f = 1; f <= 90; f++) {
      const now = drift(f, 90, 0);
      expect(Math.abs(now.scale - last.scale)).toBeLessThan(0.003);
      expect(Math.abs(now.x - last.x)).toBeLessThan(0.002);
      expect(now.scale).toBeGreaterThanOrEqual(1.06);
      expect(now.scale).toBeLessThanOrEqual(1.12);
      last = now;
    }
  });

  it("est doux aux extrémités et reste fixe hors du plan", () => {
    expect(drift(1, 100, 0).scale - drift(0, 100, 0).scale).toBeLessThan(drift(51, 100, 0).scale - drift(50, 100, 0).scale);
    expect(drift(-5, 100, 0)).toEqual(drift(0, 100, 0));
    expect(drift(500, 100, 0)).toEqual(drift(100, 100, 0));
  });

  it("réduit l'amplitude de moitié pour les illustrations", () => {
    const half = drift(100, 100, 0, 0.5);
    expect(half.scale).toBeCloseTo(1.06, 6);
    expect(half.x).toBeCloseTo(0.01, 6);
    expect(drift(0, 100, 0, 0.5).scale).toBeCloseTo(1.03, 6);
  });

  it("sans amplitude l'image ne bouge pas", () => {
    expect(drift(40, 100, 0, 0)).toEqual({ scale: 1, x: 0 });
  });

  it("le clic se multiplie au mouvement, le cadre du visage reçoit le même résultat", () => {
    const motion = photoMotion(10, 0, 100, [0], 0);
    expect(motion.scale).toBeCloseTo(drift(10, 100, 0).scale * 1, 6);
    const clicked = photoMotion(10, 0, 100, [0, 5], 0);
    expect(clicked.scale).toBeCloseTo(drift(10, 100, 0).scale * 1.14, 6);
    expect(clicked.x).toBe(motion.x);
  });
});

describe("bords toujours couverts", () => {
  const cases = [0.1, 0.5, 0.9];
  for (const f of cases) {
    for (const seed of [0, 1]) {
      for (const frame of [0, 50, 100]) {
        it(`origine ${f}, sens ${seed}, image ${frame}`, () => {
          for (const clicks of [[], [0, 20]]) {
            const m = photoMotion(frame, 0, 100, clicks, seed, 1, f);
            const left = m.x - f * (m.scale - 1);
            const right = m.x + (1 - f) * (m.scale - 1);
            expect(left).toBeLessThanOrEqual(1e-9);
            expect(right).toBeGreaterThanOrEqual(-1e-9);
            expect(Math.abs(m.x)).toBeLessThanOrEqual(overhang(m.scale, f) + 1e-12);
          }
        });
      }
    }
  }

  it("le glissement ne saute pas quand un clic arrive", () => {
    for (const f of [0.1, 0.9]) {
      for (const frame of [10, 60, 100]) {
        const calm = photoMotion(frame, 0, 100, [], 1, 1, f);
        const clicked = photoMotion(frame, 0, 100, [0, 5, 30], 1, 1, f);
        expect(clicked.scale).toBeGreaterThan(calm.scale);
        expect(clicked.x).toBe(calm.x);
      }
    }
  });

  it("ne limite pas le mouvement quand la place suffit", () => {
    expect(photoMotion(100, 0, 100, [], 0, 1, 0.5).x).toBeCloseTo(0.02, 6);
  });

  it("le cadre du visage et la photo lisent la même origine", () => {
    expect(originFraction("540px 700px", 1080)).toBeCloseTo(0.5, 6);
    expect(originFraction("50% 40%", 1080)).toBeCloseTo(0.5, 6);
    expect(originFraction("108px 40px", 1080)).toBeCloseTo(0.1, 6);
    expect(originFraction("n'importe quoi", 1080)).toBe(0.5);
  });
});
