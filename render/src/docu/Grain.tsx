import React from "react";
import { AbsoluteFill } from "remotion";

const NOISE =
  "<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .9 0'/></filter><rect width='100%' height='100%' filter='url(#n)'/></svg>";

export const Grain: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundImage: `url("data:image/svg+xml,${encodeURIComponent(NOISE)}")`,
      backgroundSize: "300px 300px",
      opacity: 0.2,
      mixBlendMode: "overlay",
      pointerEvents: "none",
    }}
  />
);
