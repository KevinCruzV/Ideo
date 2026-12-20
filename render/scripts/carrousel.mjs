import { mkdir, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const flag = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args.splice(i, 2)[1] : undefined;
};
const publicDir = flag("--public");
const browserExecutable = flag("--browser") ?? process.env.REMOTION_BROWSER_EXECUTABLE ?? null;
const [pagesFile, outDir] = args;

const pages = JSON.parse(await readFile(path.resolve(pagesFile), "utf8"));
await mkdir(path.resolve(outDir), { recursive: true });
const serveUrl = await bundle({ entryPoint: path.join(root, "src/index.ts"), ...(publicDir ? { publicDir: path.resolve(publicDir) } : {}) });
const browser = await openBrowser("chrome", { browserExecutable, chromeMode: "chrome-for-testing" });
for (const page of pages) {
  const composition = await selectComposition({ serveUrl, id: "Carrousel", inputProps: page, puppeteerInstance: browser });
  const output = path.resolve(outDir, `page-${String(page.index).padStart(2, "0")}.png`);
  await renderStill({ composition, serveUrl, inputProps: page, frame: 0, output, imageFormat: "png", puppeteerInstance: browser });
  console.log(output);
}
await browser.close({ silent: true });
