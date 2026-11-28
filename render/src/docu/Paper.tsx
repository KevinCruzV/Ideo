import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "./tokens";

export const PAPER = "#e8e3d8";
export const PAPER_INK = "#1c1b19";
export const PAPER_MUTE = "#6b665d";

const PAPER_GRAIN =
  "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .22  0 0 0 .22 0'/></filter><rect width='240' height='240' filter='url(%23n)'/></svg>\")";

export const KRAFT = "#a9824f";

export const Redacted: React.FC<{ widths: number[]; height?: number }> = ({ widths, height = 30 }) => (
  <div style={{ display: "flex", flexDirection: "column", gap: height * 0.55 }}>
    {widths.map((w, i) => (
      <div key={`bar-${i}`} style={{ width: `${w}%`, height, background: "#121110", transform: `skewX(${i % 2 ? -2 : 1.5}deg)` }} />
    ))}
  </div>
);

export const Folder: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", padding: "38px 26px 26px 26px" }}>
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: KRAFT,
        backgroundImage: PAPER_GRAIN,
        transform: "rotate(2.4deg)",
        boxShadow: "0 30px 80px rgba(0,0,0,.7)",
      }}
    >
      <div style={{ position: "absolute", left: 40, top: -34, width: 230, height: 40, background: KRAFT, backgroundImage: PAPER_GRAIN }} />
    </div>
    <div style={{ position: "relative" }}>{children}</div>
  </div>
);

export const Paper: React.FC<{ width: number; tilt?: number; padding?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({
  width,
  tilt = -1.2,
  padding = 56,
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
      backgroundImage: PAPER_GRAIN,
      color: PAPER_INK,
      transform: `rotate(${tilt}deg)`,
      boxShadow: "0 30px 80px rgba(0,0,0,.65), 0 4px 14px rgba(0,0,0,.5)",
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
