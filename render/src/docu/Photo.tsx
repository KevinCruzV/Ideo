import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { clickScale, Flash, useClicks } from "./Clicks";
import { Grain } from "./Grain";
import { layout } from "../theme";
import { bgAlpha, DOCU } from "./tokens";

export const DRIFT_SCALE_FROM = 0.06;
export const DRIFT_SCALE_TO = 0.12;
export const DRIFT_SHIFT = 0.02;
export const PHOTO_FILTER = "grayscale(.65) contrast(1.08) brightness(.82)";
export const TOP_SCRIM_END = 22;
export const TOP_SCRIM_ALPHA = 0.85;

export const topGradient = (): string => `linear-gradient(to bottom, ${bgAlpha(TOP_SCRIM_ALPHA)} 0%, transparent ${TOP_SCRIM_END}%)`;

export const bottomGradient = (from = 55): string => `linear-gradient(to bottom, transparent ${from}%, ${DOCU.bg} 100%)`;

type PhotoProps = {
  src: string;
  amount?: number;
  seed?: number;
  from: number;
  to: number;
  fit?: "cover" | "contain";
  bottomFrom?: number;
  focus?: string;
  scrims?: boolean;
  position?: string;
};

export type Motion = { scale: number; x: number };

export const easeInOutSine = (t: number): number => -(Math.cos(Math.PI * t) - 1) / 2;

export const drift = (frame: number, span: number, seed: number, amount = 1): Motion => {
  const t = easeInOutSine(Math.min(1, Math.max(0, frame / Math.max(1, span))));
  if (amount === 0) return { scale: 1, x: 0 };
  const direction = Math.abs(Math.round(seed)) % 2 === 0 ? 1 : -1;
  return { scale: 1 + amount * (DRIFT_SCALE_FROM + (DRIFT_SCALE_TO - DRIFT_SCALE_FROM) * t), x: amount * direction * DRIFT_SHIFT * (2 * t - 1) };
};

export const overhang = (scale: number, originX: number): number => Math.min(originX, 1 - originX) * (scale - 1);

export const photoMotion = (frame: number, from: number, to: number, clicks: number[], seed = 0, amount = 1, originX = 0.5): Motion => {
  const base = drift(frame, Math.max(1, to - from), seed, amount);
  const scale = base.scale * clickScale(frame, clicks);
  const room = overhang(base.scale, Math.min(1, Math.max(0, originX)));
  return { scale, x: Math.max(-room, Math.min(room, base.x)) };
};

export const usePhotoMotion = (from: number, to: number, seed = 0, amount = 1, originX = 0.5): Motion =>
  photoMotion(useCurrentFrame(), from, to, useClicks(), seed, amount, originX);

export const originFraction = (focus: string, width: number): number => {
  const first = focus.trim().split(/\s+/)[0] ?? "";
  const value = parseFloat(first);
  if (!Number.isFinite(value)) return 0.5;
  return first.endsWith("%") ? value / 100 : first.endsWith("px") ? value / width : 0.5;
};

export const Photo: React.FC<PhotoProps> = ({ src, amount = 1, seed = 0, from, to, fit = "cover", bottomFrom = 55, focus = "50% 40%", scrims = true, position }) => {
  const motion = usePhotoMotion(from, to, seed, amount, originFraction(focus, layout.width));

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
          ...(position ? { objectPosition: position } : {}),
          transform: `translateX(${motion.x * 100}%) scale(${motion.scale})`,
          transformOrigin: focus,
          filter: PHOTO_FILTER,
        }}
      />
      {scrims ? <AbsoluteFill style={{ background: topGradient() }} /> : null}
      {scrims ? <AbsoluteFill style={{ background: bottomGradient(bottomFrom) }} /> : null}
      <Grain />
      <Flash />
    </AbsoluteFill>
  );
};
