import React from "react";
import { useCurrentFrame } from "remotion";

export const fadeOf = (frame: number, at: number): number => (frame >= at ? 1 : 0);

export const Fade: React.FC<{ at: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ at, style, children }) => {
  const frame = useCurrentFrame();
  return <div style={{ opacity: fadeOf(frame, at), ...style }}>{children}</div>;
};

export const FadeSpan: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => {
  const frame = useCurrentFrame();
  return <span style={{ opacity: fadeOf(frame, at) }}>{children}</span>;
};
