import { describe, expect, test } from "vitest";
import { FLAGS } from "./flags";
import { focusOf, litCodes, mapView, placesOf, routeOf, viewCodes, WRAP, wrapShifts } from "../scenes/MapScene";
import { MAP_CODES, MAP_FOCUS } from "./codes";
import { COUNTRIES, VIEWS } from "./world";

describe("carte", () => {
  test("les codes sont triés, à deux lettres, tous des drapeaux, sans eu, un ni su", () => {
    expect([...MAP_CODES]).toEqual([...MAP_CODES].sort());
    MAP_CODES.forEach((c) => {
      expect(c).toMatch(/^[a-z]{2}$/);
      expect(FLAGS).toContain(c);
      expect(COUNTRIES[c]?.d.length).toBeGreaterThan(10);
    });
    ["eu", "un", "su"].forEach((c) => expect(MAP_CODES).not.toContain(c));
    ["cn", "kz", "ir", "tr", "it", "gl", "pa", "br", "ru", "in", "za", "us", "fr"].forEach((c) => expect(MAP_CODES).toContain(c));
  });

  test("les zones suivent le contrat et ont chacune un cadre", () => {
    expect([...MAP_FOCUS]).toEqual(["world", "europe", "africa", "asia", "north-america", "south-america", "middle-east", "oceania", "arctic"]);
    MAP_FOCUS.forEach((f) => expect(VIEWS[f]).toHaveLength(4));
  });

  test("un trajet qui traverse le Pacifique passe par l'océan au lieu de faire le tour du monde", () => {
    expect(wrapShifts(["nz", "pf"])).toEqual({ pf: WRAP });
    expect(wrapShifts(["fr", "de"])).toEqual({});
    expect(wrapShifts(["us", "fr"])).toEqual({});
    expect(mapView(["nz", "pf"], "oceania").scale).toBeGreaterThan(mapView(["nz", "pf"], "oceania", {}).scale * 3);
  });

  test("les props mal formées sont filtrées", () => {
    expect(focusOf("lune")).toBe("world");
    expect(placesOf([{ code: "FR", label: "France" }, { code: "xx" }, "de"]).map((p) => p.code)).toEqual(["fr", "de"]);
    expect(routeOf(["cn", "zz", "it"])).toEqual(["cn", "it"]);
  });
});

describe("continents", () => {
  test("une épingle avec area colore tout le continent, sans les États-Unis", () => {
    const [europe] = placesOf([{ code: "fr", label: "Europe", area: "europe" }]);
    expect(litCodes(europe)).toEqual(expect.arrayContaining(["fr", "de", "es", "pl"]));
    expect(litCodes(europe)).not.toContain("us");
    const [seule] = placesOf([{ code: "fr", label: "France" }]);
    expect(litCodes(seule)).toEqual(["fr"]);
  });
});

describe("partout sauf un pays", () => {
  test("except allume toute la zone sauf le pays de l'épingle", () => {
    const [sauf] = placesOf([{ code: "us", label: "Sauf les États-Unis", area: "world", except: true }]);
    const lit = litCodes(sauf);
    expect(lit).toEqual(expect.arrayContaining(["fr", "cn", "br", "ca"]));
    expect(lit).not.toContain("us");
    expect(lit).not.toContain("aq");
    const [europe] = placesOf([{ code: "fr", label: "Sauf la France", area: "europe", except: true }]);
    expect(litCodes(europe)).toContain("de");
    expect(litCodes(europe)).not.toContain("fr");
  });
  test("except sans zone allume le monde entier", () => {
    const [sauf] = placesOf([{ code: "us", label: "Sauf les États-Unis", except: true }]);
    expect(litCodes(sauf)).toContain("fr");
    expect(litCodes(sauf)).not.toContain("us");
    expect(viewCodes([sauf], []).length).toBeGreaterThan(50);
  });
  test("la carte se cadre sur toute la zone allumée", () => {
    const [sauf] = placesOf([{ code: "us", label: "Sauf les États-Unis", area: "world", except: true }]);
    const wide = mapView(viewCodes([sauf], []), "world");
    const zoom = mapView(["us"], "world");
    expect(wide.scale).toBeLessThan(zoom.scale);
  });
});

