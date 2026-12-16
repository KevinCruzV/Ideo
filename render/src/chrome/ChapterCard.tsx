import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { photoSource } from "../scenes/coerce";
import { DOCU } from "../docu/tokens";
import { fitText, glue, textWidth } from "../text/fit";
import { unboundedEm } from "../text/unbounded";
import { ACT_LABEL, splitLabel } from "../scenes/coerce";
import { fonts, layout } from "../theme";
import { BLEED_TYPES } from "../scenes/SceneFrame";

export const CARD_MAX = 45;
export const CARD_SHARE = 0.45;
export const CARD_ROOM = 2 * (layout.safeCenterX - layout.safeLeft);
export const CARD_LEFT = layout.safeLeft;
export const CARD_ALIGN = "left";
export const CARD_SIZE = 104;

type ActSegment = { props?: unknown; break?: boolean };

const segmentPhoto = (segment: ActSegment): string | null => {
  const props = segment.props && typeof segment.props === "object" ? (segment.props as Record<string, unknown>) : {};
  return photoSource(props.photo) ?? photoSource(props.image) ?? photoSource(props.backdrop);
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

const CARD_MIN = 56;
export const CARD_LINE = 72;

export const cardFit = (text: string) => {
  const room = CARD_ROOM;
  const real = unboundedEm(text);
  const scale = real > 0 ? Math.min(1, textWidth(text, 1) / real) : 1;
  const single = fitText(text, { maxWidth: room * scale, maxLines: 1, max: CARD_SIZE, min: CARD_LINE });
  const fit =
    single.lines.length === 1 && single.lines[0] === glue(text.trim())
      ? single
      : fitText(text, { maxWidth: room * scale, maxLines: 3, max: CARD_SIZE, min: CARD_MIN });
  const widest = Math.max(0, ...fit.lines.map(unboundedEm));
  let size = fit.size;
  while (size > 2 && widest * size > room) size -= 2;
  return { size, lines: fit.lines };
};

export const CARD_FADE = 8;

export const cardFades = (frame: number, length: number): { text: number; scrim: number } => {
  const left = length - frame;
  return {
    text: Math.max(0, Math.min(1, (left - CARD_FADE) / CARD_FADE)),
    scrim: Math.max(0, Math.min(1, left / CARD_FADE)),
  };
};

export const CARD_SCRIM = 0.62;

export const CARD_PHOTO_FILTER = "grayscale(0.6) brightness(0.7)";

export const cardPhoto = (type?: string, photo?: string | null): string | null => (type && BLEED_TYPES.has(type) ? null : photo ?? null);

export const cardScrim = (type?: string, photo?: string | null): number => ((type && BLEED_TYPES.has(type)) || photo ? CARD_SCRIM : 1);

export const ChapterCard: React.FC<{ text: string; duration: number; photo?: string | null; type?: string }> = ({ text, duration, photo, type }) => {
  const frame = useCurrentFrame();
  const length = cardLength(duration);
  if (frame >= length) return null;
  const parts = cardParts(text);
  const fit = cardFit(parts.title);
  const fades = cardFades(frame, length);
  const shown = cardPhoto(type, photo);
  return (
    <>
    {shown ? (
      <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden", opacity: fades.scrim }}>
        <Img src={staticFile(shown)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: CARD_PHOTO_FILTER }} />
      </AbsoluteFill>
    ) : null}
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: `rgba(13,15,18,${cardScrim(type, shown)})`,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "flex-start",
        textAlign: CARD_ALIGN,
        padding: `0 ${layout.width - CARD_LEFT - CARD_ROOM}px 0 ${CARD_LEFT}px`,
        opacity: fades.scrim,
      }}
    >
      <div style={{ opacity: fades.text, display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
      {parts.label ? <div style={{ position: "relative", color: DOCU.mute, fontFamily: fonts.text, fontWeight: 500, fontSize: 36, marginBottom: 28 }}>{parts.label}</div> : null}
      {fit.lines.map((line, i) => (
        <div
          key={`card-${i}`}
          style={{ position: "relative", color: DOCU.ink, fontFamily: fonts.brand, fontWeight: 600, fontSize: fit.size, lineHeight: 1.1, whiteSpace: "nowrap", textShadow: "0 4px 30px rgba(0,0,0,.8)" }}
        >
          {line}
        </div>
      ))}
      </div>
    </div>
    </>
  );
};
