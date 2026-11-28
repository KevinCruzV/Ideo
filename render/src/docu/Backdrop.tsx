import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "./Grain";
import { drift } from "./Photo";
import { DOCU } from "./tokens";

export const BACKDROP_FILTER = "grayscale(.6) brightness(.32) blur(2px)";
export const BACKDROP_SCALE = 1.04;
export const BACKDROP_DRIFT = 0.5;
export const BACKDROP_FADE = 8;

export const backdropMotion = (frame: number, span: number, seed: number): { scale: number; x: number; opacity: number } => {
  const motion = drift(frame, span, seed, BACKDROP_DRIFT);
  return { scale: motion.scale * BACKDROP_SCALE, x: motion.x, opacity: Math.min(1, Math.max(0, frame / BACKDROP_FADE)) };
};

export const Backdrop: React.FC<{ src: string | null; span: number; seed?: number }> = ({ src, span, seed = 0 }) => {
  const frame = useCurrentFrame();
  if (!src) return null;
  const motion = backdropMotion(frame, span, seed);
  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          filter: BACKDROP_FILTER,
          opacity: motion.opacity,
          transform: `translateX(${motion.x * 100}%) scale(${motion.scale})`,
        }}
      />
      <Grain />
    </AbsoluteFill>
  );
};
