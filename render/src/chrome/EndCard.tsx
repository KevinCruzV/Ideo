import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Photo } from "../docu/Photo";
import { DOCU, markParts } from "../docu/tokens";
import { photoSource } from "../scenes/coerce";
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

export const END_CARD_SHADE = "rgba(0,0,0,.55)";
const SHADOW = "0 2px 14px rgba(0,0,0,.85)";

export const EndCard: React.FC<{ total: number; text: string; accent: string; watermark: string; photo?: string | null }> = ({ total, text, accent, watermark, photo }) => {
  const opacity = endCardOpacity(useCurrentFrame(), total);
  if (!text || opacity <= 0) return null;
  const parts = markParts(text, accent);
  const picture = photoSource(photo);
  const shadow = picture ? SHADOW : undefined;
  return (
    <AbsoluteFill style={{ background: "#000", opacity, alignItems: "center", justifyContent: "center" }}>
      {picture ? (
        <>
          <Photo src={picture} from={0} to={total} amount={0} bottomFrom={40} />
          <AbsoluteFill style={{ background: END_CARD_SHADE }} />
        </>
      ) : null}
      <div style={{ position: "relative", fontFamily: fonts.brand, fontWeight: 700, fontSize: endCardSize(text), lineHeight: 1.1, color: DOCU.ink, textAlign: "center", whiteSpace: "nowrap", textShadow: shadow }}>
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
      {watermark ? (
        <div style={{ position: "relative", marginTop: 36, fontFamily: fonts.brand, fontWeight: 600, fontSize: 40, letterSpacing: 1, color: DOCU.ink, opacity: 0.8, textShadow: shadow }}>{watermark}</div>
      ) : null}
    </AbsoluteFill>
  );
};

export const MONO_EM = 0.6;
export const TYPED_MAX = 84;
export const PART_SHARE = 0.6;
export const TYPED_ROOM = layout.width - 2 * layout.safeLeft;

export const cardLength = (card?: { length?: number; keys?: number[] }): number => (card?.keys && card.length ? card.length : END_CARD);

export const typedSize = (text: string): number => Math.min(TYPED_MAX, Math.floor(TYPED_ROOM / Math.max(1, MONO_EM * text.length)));

export const typedCount = (frame: number, keys: number[]): number => keys.filter((k) => k <= frame).length;

export const typedSplit = (text: string, part: string, count: number) => ({
  title: text.slice(0, Math.min(count, text.length)),
  part: part.slice(0, Math.max(0, count - text.length)),
});

export const partIndent = (text: string, part: string): number => {
  const size = typedSize(text);
  return Math.max(0, MONO_EM * (text.length * size - part.length * Math.round(size * PART_SHARE)));
};

export const TypedCard: React.FC<{ text: string; accent: string; part: string; keys: number[] }> = ({ text, accent, part, keys }) => {
  const frame = useCurrentFrame();
  const count = typedCount(frame, keys);
  const shown = typedSplit(text, part, count);
  const size = typedSize(text);
  const partSize = Math.round(size * PART_SHARE);
  const start = accent ? text.indexOf(accent) : -1;
  const end = start >= 0 ? start + accent.length : -1;
  const n = shown.title.length;
  const typing = count < keys.length;
  const cursorOn = typing || Math.floor(frame / 15) % 2 === 0;
  const onPart = count > text.length;
  const cursor = cursorOn ? <span style={{ display: "inline-block", width: "0.55em", height: "0.9em", marginLeft: "0.05em", background: DOCU.ink, verticalAlign: "-0.1em" }} /> : null;
  return (
    <AbsoluteFill style={{ background: "#000", alignItems: "center", justifyContent: "center" }}>
      <div style={{ width: MONO_EM * text.length * size, fontFamily: fonts.type, color: DOCU.ink, whiteSpace: "pre" }}>
        <div style={{ fontWeight: 700, fontSize: size, lineHeight: 1.2, minHeight: size * 1.2 }}>
          {start >= 0 ? (
            <>
              {shown.title.slice(0, start)}
              <span style={{ color: DOCU.accent }}>{n > start ? shown.title.slice(start, Math.min(n, end)) : ""}</span>
              {n > end ? shown.title.slice(end) : ""}
            </>
          ) : (
            shown.title
          )}
          {onPart ? null : cursor}
        </div>
        <div style={{ fontWeight: 400, fontSize: partSize, lineHeight: 1.2, marginTop: size * 0.3, paddingLeft: partIndent(text, part), minHeight: partSize * 1.2 }}>
          {shown.part}
          {onPart ? cursor : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
