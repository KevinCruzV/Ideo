import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { clickScale, Flash, useClicks } from "./Clicks";
import { Grain } from "./Grain";
import { bgAlpha, DOCU } from "./tokens";

export const PHOTO_ZOOM = 0.04;
export const TOP_SCRIM_END = 22;
export const TOP_SCRIM_ALPHA = 0.85;

export const topGradient = (): string => `linear-gradient(to bottom, ${bgAlpha(TOP_SCRIM_ALPHA)} 0%, transparent ${TOP_SCRIM_END}%)`;

export const bottomGradient = (from = 55): string => `linear-gradient(to bottom, transparent ${from}%, ${DOCU.bg} 100%)`;

type PhotoProps = {
  src: string;
  zoom?: number;
  from: number;
  to: number;
  fit?: "cover" | "contain";
  bottomFrom?: number;
  focus?: string;
  scrims?: boolean;
};

export const Photo: React.FC<PhotoProps> = ({ src, zoom = PHOTO_ZOOM, from, to, fit = "cover", bottomFrom = 55, focus = "50% 40%", scrims = true }) => {
  const frame = useCurrentFrame();
  const span = Math.max(1, to - from);
  const clicks = useClicks();
  const scale = clickScale(frame, clicks) * (1 + zoom * interpolate(frame, [0, span], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));

  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <Img
        src={staticFile(src)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: fit,
          transform: `scale(${scale})`,
          transformOrigin: focus,
          filter: "saturate(.45) contrast(1.06) brightness(.86)",
        }}
      />
      {scrims ? <AbsoluteFill style={{ background: topGradient() }} /> : null}
      {scrims ? <AbsoluteFill style={{ background: bottomGradient(bottomFrom) }} /> : null}
      <Grain />
      <Flash />
    </AbsoluteFill>
  );
};
