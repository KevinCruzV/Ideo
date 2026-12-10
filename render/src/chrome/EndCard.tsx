import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { DOCU, markParts } from "../docu/tokens";
import { unboundedEm } from "../text/unbounded";
import { fonts, layout } from "../theme";

export const END_CARD = 60;
export const END_CARD_SIZE = 96;
export const END_CARD_ROOM = layout.width - 2 * layout.contentLeft;
const FADE = 10;

export const endCardSize = (text: string): number => Math.min(END_CARD_SIZE, Math.floor(END_CARD_ROOM / Math.max(1, unboundedEm(text))));

export const endCardOpacity = (frame: number, total: number): number => {
  const start = total - END_CARD;
  if (frame < start) return 0;
  return Math.min(1, (frame - start + 1) / FADE);
};

export const NEXT_SHARE = 0.62;

const Marked: React.FC<{ text: string; accent: string; size: number; gap?: number }> = ({ text, accent, size, gap = 0 }) => {
  const parts = markParts(text, accent);
  return (
    <div style={{ marginTop: gap, fontFamily: fonts.brand, fontWeight: 700, fontSize: size, lineHeight: 1.1, color: DOCU.ink, textAlign: "center", whiteSpace: "nowrap" }}>
      {parts ? (
        <>
          {parts.before}
          <span style={{ color: DOCU.accent }}>{parts.mark}</span>
          {parts.after}
        </>
      ) : (
        text
      )}
    </div>
  );
};

export const EndCard: React.FC<{ total: number; text: string; accent: string; watermark: string; next?: { text: string; accent: string } }> = ({ total, text, accent, watermark, next }) => {
  const opacity = endCardOpacity(useCurrentFrame(), total);
  if (!text || opacity <= 0) return null;
  const size = endCardSize(next ? next.text : text);
  return (
    <AbsoluteFill style={{ background: "#000", opacity, alignItems: "center", justifyContent: "center" }}>
      {next ? <Marked text={next.text} accent={next.accent} size={size} /> : null}
      <Marked text={text} accent={accent} size={next ? Math.round(size * NEXT_SHARE) : size} gap={next ? size * 0.5 : 0} />
      {watermark ? (
        <div style={{ marginTop: 36, fontFamily: fonts.brand, fontWeight: 600, fontSize: 40, letterSpacing: 1, color: DOCU.ink, opacity: 0.8 }}>{watermark}</div>
      ) : null}
    </AbsoluteFill>
  );
};
