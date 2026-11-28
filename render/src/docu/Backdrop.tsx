import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Grain } from "./Grain";
import { DOCU } from "./tokens";

export const BACKDROP_FILTER = "grayscale(.6) brightness(.32) blur(2px)";
export const BACKDROP_SCALE = 1.04;

export const Backdrop: React.FC<{ src: string | null }> = ({ src }) => {
  if (!src) return null;
  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <Img
        src={staticFile(src)}
        style={{ width: "100%", height: "100%", objectFit: "cover", filter: BACKDROP_FILTER, transform: `scale(${BACKDROP_SCALE})` }}
      />
      <Grain />
    </AbsoluteFill>
  );
};
