import React from "react";
import { AbsoluteFill } from "remotion";
import { layout } from "../theme";

const CLOUDS = [
  { x: 0.2, y: 0.3, s: 1.2, dx: -1, dy: -0.6 },
  { x: 0.75, y: 0.25, s: 1.4, dx: 1, dy: -0.5 },
  { x: 0.5, y: 0.5, s: 1.6, dx: 0.2, dy: 0.1 },
  { x: 0.15, y: 0.7, s: 1.3, dx: -1, dy: 0.7 },
  { x: 0.85, y: 0.72, s: 1.5, dx: 1, dy: 0.6 },
  { x: 0.45, y: 0.88, s: 1.2, dx: -0.2, dy: 1 },
  { x: 0.55, y: 0.12, s: 1.1, dx: 0.3, dy: -1 },
];

export const Clouds: React.FC<{ part: number }> = ({ part }) => {
  if (part >= 1) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {CLOUDS.map((c, i) => {
        const size = 640 * c.s * (1 + part * 1.4);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: c.x * layout.width + c.dx * part * 900 - size / 2,
              top: c.y * layout.height + c.dy * part * 1200 - size / 2,
              width: size,
              height: size,
              borderRadius: "50%",
              background: "radial-gradient(circle, rgba(222,219,212,.95) 0%, rgba(200,198,192,.75) 35%, transparent 68%)",
              filter: "blur(30px)",
              opacity: 1 - part,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
