import { cancelRender, continueRender, delayRender } from "remotion";
import bricolageUrl from "../public/fonts/BricolageGrotesque-Variable.ttf";
import unboundedUrl from "../public/fonts/Unbounded-Variable.ttf";
import typeUrl from "../public/fonts/CourierPrime-Regular.ttf";
import typeBoldUrl from "../public/fonts/CourierPrime-Bold.ttf";
import serifUrl from "../public/fonts/Newsreader-Variable.ttf";
import serifItalicUrl from "../public/fonts/Newsreader-Italic-Variable.ttf";

const faces = [
  { family: "Bricolage Grotesque", url: bricolageUrl, weight: "200 800" },
  { family: "Unbounded", url: unboundedUrl, weight: "200 900" },
  { family: "Courier Prime", url: typeUrl, weight: "400" },
  { family: "Courier Prime", url: typeBoldUrl, weight: "700" },
  { family: "Newsreader", url: serifUrl, weight: "200 800" },
  { family: "Newsreader Italic", url: serifItalicUrl, weight: "200 800" },
];

let loading: Promise<void> | null = null;

export const loadFonts = (): Promise<void> => {
  if (loading) return loading;
  const handle = delayRender("fonts");
  loading = Promise.all(
    faces.map(async ({ family, url, weight }) => {
      const face = new FontFace(family, `url(${url})`, { weight, style: "normal" });
      await face.load();
      (document.fonts as unknown as { add(face: FontFace): void }).add(face);
    }),
  )
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch((err: unknown) => cancelRender(err));
  return loading;
};
