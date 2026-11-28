import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { fonts, layout } from "../theme";

export const CARD_MAX = 45;
export const CARD_SHARE = 0.45;
export const CARD_EXIT = 7;
const CARD_PAD = 110;
export const CARD_SIZE = 104;

export const cardLength = (duration: number): number => Math.min(CARD_MAX, Math.round(duration * CARD_SHARE));

export const cardParts = (kicker: string): { label: string; title: string } => {
  const clean = kicker.trim();
  const at = clean.indexOf(":");
  const label = at < 0 ? "" : clean.slice(0, at).trim();
  const rest = at < 0 ? clean : clean.slice(at + 1).trim();
  return { label, title: rest.charAt(0).toUpperCase() + rest.slice(1) };
};

export const cardFit = (text: string) =>
  fitText(text, { maxWidth: layout.width - 2 * CARD_PAD, maxLines: 3, max: CARD_SIZE, min: 56 });

export const ChapterCard: React.FC<{ text: string; duration: number }> = ({ text, duration }) => {
  const frame = useCurrentFrame();
  const length = cardLength(duration);
  if (frame >= length) return null;
  const parts = cardParts(text);
  const fit = cardFit(parts.title);
  const fade = interpolate(frame, [length - CARD_EXIT, length], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: DOCU.bg,
        opacity: fade,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: `0 ${CARD_PAD}px`,
      }}
    >
      {parts.label ? <div style={{ color: DOCU.mute, fontFamily: fonts.text, fontWeight: 500, fontSize: 36, marginBottom: 28 }}>{parts.label}</div> : null}
      {fit.lines.map((line, i) => (
        <div
          key={`card-${i}`}
          style={{ color: DOCU.ink, fontFamily: fonts.brand, fontWeight: 600, fontSize: fit.size, lineHeight: 1.1, whiteSpace: "nowrap" }}
        >
          {line}
        </div>
      ))}
    </div>
  );
};
