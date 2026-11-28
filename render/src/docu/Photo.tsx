import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "./Grain";
import { DOCU } from "./tokens";

export const PHOTO_ZOOM = 0.08;

type PhotoProps = {
  src: string;
  zoom?: number;
  from: number;
  to: number;
  fit?: "cover" | "contain";
};

export const Photo: React.FC<PhotoProps> = ({ src, zoom = PHOTO_ZOOM, from, to, fit = "cover" }) => {
  const frame = useCurrentFrame();
  const span = Math.max(1, to - from);
  const scale = 1 + zoom * interpolate(frame, [0, span], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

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
          filter: "saturate(.45) contrast(1.06) brightness(.86)",
        }}
      />
      <AbsoluteFill style={{ background: `linear-gradient(to bottom, transparent 55%, ${DOCU.bg} 100%)` }} />
      <Grain />
    </AbsoluteFill>
  );
};
