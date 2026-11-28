import React from "react";
import { useCurrentFrame } from "remotion";
import { content, fonts, layout } from "../theme";
import { DOCU } from "../docu/tokens";
import { str } from "../scenes/coerce";
import { CaptionGroup } from "../types";

export const CAPTION_FONT = 46;
export const CAPTION_LINE_CHARS = 32;
const CAPTION_LINE_HEIGHT = 1.3;

export const captionWord = (word: string): string => str(word);

const LONE_MARK = /^[:;!?»%…]+$/;

export type CaptionToken = { w: string; from: number; to: number; first: number };

export const captionTokens = (words: { w: string; from: number; to: number }[]): CaptionToken[] =>
  words.reduce<CaptionToken[]>((tokens, word, i) => {
    const text = captionWord(word.w);
    if (!text) return tokens;
    const prev = tokens[tokens.length - 1];
    if (prev && LONE_MARK.test(text)) {
      tokens[tokens.length - 1] = { ...prev, w: `${prev.w}\u00a0${text}`, to: word.to };
      return tokens;
    }
    tokens.push({ w: text, from: word.from, to: word.to, first: i });
    return tokens;
  }, []);

export const captionLines = (text: string): string[] => {
  const clean = text.replace(/[ \t\n]+/g, " ").trim();
  if (clean.length <= CAPTION_LINE_CHARS) return clean ? [clean] : [];
  const middle = clean.length / 2;
  let cut = -1;
  for (let i = 0; i < clean.length; i++) {
    if (clean[i] === " " && (cut < 0 || Math.abs(i - middle) < Math.abs(cut - middle))) cut = i;
  }
  if (cut < 0) return [clean];
  return [clean.slice(0, cut), clean.slice(cut + 1)];
};

export const Captions: React.FC<{ groups: CaptionGroup[] }> = ({ groups }) => {
  const frame = useCurrentFrame();
  const group = groups.find((g) => frame >= g.from && frame < g.to);
  if (!group) return null;
  const lines = captionLines(captionTokens(group.words).map((t) => t.w).join(" "));

  return (
    <div
      style={{
        position: "absolute",
        left: layout.safeCenterX - content.width / 2,
        width: content.width,
        top: layout.captionTop,
        height: layout.captionBottom - layout.captionTop,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: fonts.text,
        fontWeight: 600,
        fontSize: CAPTION_FONT,
        lineHeight: CAPTION_LINE_HEIGHT,
        color: DOCU.ink,
        textAlign: "center",
        textShadow: "0 2px 14px rgba(0,0,0,.85)",
      }}
    >
      {lines.map((line, i) => (
        <div key={`line-${i}`} style={{ whiteSpace: "nowrap" }}>
          {line}
        </div>
      ))}
    </div>
  );
};
