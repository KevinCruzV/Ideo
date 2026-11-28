import React from "react";
import { Img, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "../docu/Grain";
import { photoSource } from "../scenes/coerce";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { ACT_LABEL, splitLabel } from "../scenes/coerce";
import { fonts, layout } from "../theme";

export const CARD_MAX = 45;
export const CARD_SHARE = 0.45;
const CARD_PAD = 110;
export const CARD_SIZE = 104;

type ActSegment = { props?: unknown; break?: boolean };

const segmentPhoto = (segment: ActSegment): string | null => {
  const props = segment.props && typeof segment.props === "object" ? (segment.props as Record<string, unknown>) : {};
  return photoSource(props.photo) ?? photoSource(props.image);
};

export const actPhoto = (segments: ActSegment[], index: number): string | null => {
  for (let i = index; i < segments.length; i++) {
    if (i > index && segments[i].break === true) return null;
    const found = segmentPhoto(segments[i]);
    if (found) return found;
  }
  return null;
};

export const cardLength = (duration: number): number => Math.min(CARD_MAX, Math.round(duration * CARD_SHARE));

export const cardParts = (kicker: string): { label: string; title: string } => {
  const { label, rest } = splitLabel(kicker);
  const shown = ACT_LABEL.test(label) ? "" : label;
  return { label: shown, title: rest.charAt(0).toUpperCase() + rest.slice(1) };
};

export const cardFit = (text: string) =>
  fitText(text, { maxWidth: layout.width - 2 * CARD_PAD, maxLines: 3, max: CARD_SIZE, min: 56 });

export const ChapterCard: React.FC<{ text: string; duration: number; photo?: string | null }> = ({ text, duration, photo }) => {
  const frame = useCurrentFrame();
  const length = cardLength(duration);
  if (frame >= length) return null;
  const parts = cardParts(text);
  const fit = cardFit(parts.title);
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: DOCU.bg,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: `0 ${CARD_PAD}px`,
      }}
    >
      {photo ? (
        <>
          <Img
            src={staticFile(photo)}
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(.8) brightness(.38)" }}
          />
          <Grain />
        </>
      ) : null}
      {parts.label ? <div style={{ position: "relative", color: DOCU.mute, fontFamily: fonts.text, fontWeight: 500, fontSize: 36, marginBottom: 28 }}>{parts.label}</div> : null}
      {fit.lines.map((line, i) => (
        <div
          key={`card-${i}`}
          style={{ position: "relative", color: DOCU.ink, fontFamily: fonts.brand, fontWeight: 600, fontSize: fit.size, lineHeight: 1.1, whiteSpace: "nowrap" }}
        >
          {line}
        </div>
      ))}
    </div>
  );
};
