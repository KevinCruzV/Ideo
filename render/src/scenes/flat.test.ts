import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";

const SRC = join(__dirname, "..");

const sources = (dir: string): string[] =>
  readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? sources(join(dir, e.name)) : e.name.endsWith(".tsx") ? [join(dir, e.name)] : [],
  );

test("aucune scène n'utilise de transformation 3D, que Chrome rate au hasard d'une image", () => {
  const in3d = sources(SRC).filter((f) => /perspective|rotateX|rotateY|preserve-3d/.test(readFileSync(f, "utf8")));
  expect(in3d).toEqual([]);
});
