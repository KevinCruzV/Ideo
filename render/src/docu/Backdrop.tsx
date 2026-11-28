import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import type { BackdropCue } from "./flow";
import { DIM_FRAMES } from "./flow";
import { Grain } from "./Grain";
import { drift } from "./Photo";
import { DOCU } from "./tokens";

export const BACKDROP_GRAY = 0.6;
export const BACKDROP_LIGHT = 0.32;
export const BACKDROP_BLUR = 2;
export const BACKDROP_FILTER = `grayscale(${BACKDROP_GRAY}) brightness(${BACKDROP_LIGHT}) blur(${BACKDROP_BLUR}px)`;
export const BRIGHT_LIGHT = 0.82;
export const BACKDROP_SCALE = 1.04;
export const BACKDROP_DRIFT = 0.5;
export const BACKDROP_FADE = 8;

export const backdropMotion = (frame: number, span: number, seed: number): { scale: number; x: number; opacity: number } => {
  const motion = drift(frame, span, seed, BACKDROP_DRIFT);
  return { scale: motion.scale * BACKDROP_SCALE, x: motion.x, opacity: Math.min(1, Math.max(0, frame / BACKDROP_FADE)) };
};

export const backdropLook = (cue: BackdropCue, at: number, local: number): { filter: string; opacity: number; scale: number; x: number } => {
  const motion = drift(at - cue.runFrom, Math.max(1, cue.runTo - cue.runFrom), 0, BACKDROP_DRIFT);
  const dim = cue.enter === "bright" ? interpolate(local, [0, DIM_FRAMES], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  const light = BRIGHT_LIGHT + (BACKDROP_LIGHT - BRIGHT_LIGHT) * dim;
  const filter = `grayscale(${BACKDROP_GRAY}) brightness(${light.toFixed(3)}) blur(${(BACKDROP_BLUR * dim).toFixed(2)}px)`;
  const opacity = cue.enter === "fresh" ? Math.min(1, Math.max(0, local / BACKDROP_FADE)) : 1;
  return { filter, opacity, scale: motion.scale * BACKDROP_SCALE, x: motion.x };
};

export const Backdrop: React.FC<{ cue: BackdropCue | null; from: number }> = ({ cue, from }) => {
  const frame = useCurrentFrame();
  if (!cue) return null;
  const look = backdropLook(cue, from + frame, frame);
  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <Img
        src={staticFile(cue.src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          filter: look.filter,
          opacity: look.opacity,
          transform: `translateX(${look.x * 100}%) scale(${look.scale})`,
        }}
      />
      <Grain />
    </AbsoluteFill>
  );
};
