import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "./tokens";

export const PAPER = "#e8e3d8";
export const PAPER_INK = "#1c1b19";
export const PAPER_MUTE = "#6b665d";

const PAPER_GRAIN =
  "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .22  0 0 0 .22 0'/></filter><rect width='240' height='240' filter='url(%23n)'/></svg>\")";

export const Redacted: React.FC<{ widths: number[]; height?: number }> = ({ widths, height = 26 }) => (
  <div style={{ display: "flex", flexDirection: "column", gap: height * 0.6 }}>
    {widths.map((w, i) => (
      <div key={`bar-${i}`} style={{ width: `${w}%`, height, background: "#141312" }} />
    ))}
  </div>
);

export const DoubleRule: React.FC<{ color?: string }> = ({ color = PAPER_INK }) => (
  <div style={{ borderTop: `3px solid ${color}`, borderBottom: `1px solid ${color}`, height: 5, margin: "18px 0 26px" }} />
);

export const PUSH = 0.05;

export const pushScale = (frame: number, span: number): number => 1 + PUSH * Math.min(1, Math.max(0, frame / Math.max(1, span)));

const SCAN_EDGES = "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(40,32,20,.22) 100%)";

export const Paper: React.FC<{ width: number; tilt?: number; padding?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({
  width,
  tilt = -0.6,
  padding = 64,
  style,
  children,
}) => (
  <div
    style={{
      position: "relative",
      width,
      boxSizing: "border-box",
      padding,
      background: PAPER,
      backgroundImage: `${SCAN_EDGES}, ${PAPER_GRAIN}`,
      color: PAPER_INK,
      transform: `rotate(${tilt}deg)`,
      boxShadow: "0 24px 60px rgba(0,0,0,.7)",
      filter: "contrast(1.04)",
      ...style,
    }}
  >
    {children}
  </div>
);

export const circleProgress = (frame: number, at: number, length = 16): number =>
  interpolate(frame, [at, at + length], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const CIRCLE_PATH = "M 95 27 C 104 75, 60 101, 31 94 C -1 86, -3 21, 35 4 C 65 -6, 100 10, 98 43";
export const CIRCLE_LENGTH = 330;

export const RedCircle: React.FC<{ at: number; stroke?: number }> = ({ at, stroke = 7 }) => {
  const frame = useCurrentFrame();
  const t = circleProgress(frame, at);
  if (t <= 0) return null;
  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, width: "100%", height: "100%", overflow: "visible" }} aria-hidden="true">
      <path
        d={CIRCLE_PATH}
        fill="none"
        stroke={DOCU.accent}
        strokeWidth={stroke}
        strokeLinecap="round"
        vectorEffect="non-scaling-stroke"
        pathLength={CIRCLE_LENGTH}
        strokeDasharray={`${CIRCLE_LENGTH * t} ${CIRCLE_LENGTH}`}
      />
    </svg>
  );
};

export const Highlight: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => {
  const frame = useCurrentFrame();
  const t = circleProgress(frame, at, 10);
  return (
    <span style={{ position: "relative", display: "inline-block" }}>
      <span
        style={{
          position: "absolute",
          left: "-0.12em",
          top: "0.12em",
          height: "0.92em",
          width: `calc(${(t * 100).toFixed(1)}% + 0.24em)`,
          background: "rgba(201,83,63,.38)",
        }}
      />
      <span style={{ position: "relative" }}>{children}</span>
    </span>
  );
};
