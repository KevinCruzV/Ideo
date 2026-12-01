import React from "react";
import { AbsoluteFill, Freeze, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Grain } from "../docu/Grain";
import { bottomGradient, drift, PHOTO_FILTER, topGradient } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { num, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const ARCHIVE_DRIFT = 1 / 3;
export const MIN_ARCHIVE_RATE = 0.6;
export const ARCHIVE_LABEL = "ARCHIVE";
const HOLD_MARGIN = 2;
const RIGHT = layout.width - layout.safeRight;

export const videoSource = (value: unknown): string | null =>
  typeof value === "string" && /^archive-[\w-]+\.mp4$/i.test(value) ? value : null;

export const archiveRate = (clipSeconds: number, sceneSeconds: number): number => {
  if (!Number.isFinite(clipSeconds) || clipSeconds <= 0 || !Number.isFinite(sceneSeconds) || sceneSeconds <= 0) return 1;
  return Math.min(1, Math.max(MIN_ARCHIVE_RATE, clipSeconds / sceneSeconds));
};

export const archiveHold = (clipSeconds: number, rate: number, fps: number): number | null => {
  if (!Number.isFinite(clipSeconds) || clipSeconds <= 0 || !Number.isFinite(rate) || rate <= 0) return null;
  return Math.max(0, Math.floor((clipSeconds * fps - HOLD_MARGIN) / rate));
};

const labelStyle = (top: number): React.CSSProperties => ({
  position: "absolute",
  left: layout.safeLeft,
  top,
  maxWidth: RIGHT - layout.safeLeft,
  background: DOCU.accent,
  color: DOCU.ink,
  padding: "12px 22px 14px",
  fontFamily: fonts.text,
  fontWeight: 700,
  fontSize: 40,
  lineHeight: 1.15,
  overflowWrap: "break-word",
});

export const ArchiveScene: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const video = videoSource(props.video);
  const caption = str(props.caption);
  const captionAt = enterFor("caption", items, from, to);
  const span = Math.max(1, to - from);
  const clipSeconds = num(props.clip_seconds) ?? 0;
  const rate = archiveRate(clipSeconds, span / fps);
  const hold = archiveHold(clipSeconds, rate, fps);
  const seed = num(props.drift) ?? 0;

  if (!video) {
    return (
      <AbsoluteFill style={{ background: DOCU.bg }}>
        {caption ? (
          <Fade
            at={captionAt}
            style={{
              position: "absolute",
              left: layout.safeLeft,
              width: RIGHT - layout.safeLeft,
              top: layout.captionTop / 2,
              transform: "translateY(-50%)",
              fontFamily: fonts.text,
              fontWeight: 600,
              fontSize: 56,
              lineHeight: 1.2,
              color: DOCU.ink,
              overflowWrap: "break-word",
            }}
          >
            {caption}
          </Fade>
        ) : null}
      </AbsoluteFill>
    );
  }

  const motion = drift(frame, span, seed, ARCHIVE_DRIFT);
  const player = (
    <OffthreadVideo
      src={staticFile(video)}
      muted
      playbackRate={rate}
      style={{
        position: "absolute",
        inset: 0,
        width: "100%",
        height: "100%",
        objectFit: "cover",
        transform: `translateX(${motion.x * 100}%) scale(${motion.scale})`,
        transformOrigin: "50% 50%",
        filter: PHOTO_FILTER,
      }}
    />
  );

  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      {hold === null ? player : <Freeze frame={hold} active={frame >= hold}>{player}</Freeze>}
      <AbsoluteFill style={{ background: topGradient() }} />
      <AbsoluteFill style={{ background: bottomGradient() }} />
      <Grain />
      <Fade at={captionAt} style={labelStyle(layout.captionTop - 140)}>
        {caption || ARCHIVE_LABEL}
      </Fade>
    </AbsoluteFill>
  );
};
