import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { unboundedEm } from "../text/unbounded";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import type { SceneProps } from "./registry";
import { BOX_W } from "./Stage";
import { enterFor } from "./timing";

export const STAMP_MAX = 118;
export const STAMP_MIN = 52;
export const STAMP_TILT = -7;
export const STAMP_SLAM = 5;
export const STAMP_BOX = 100;
export const STAMP_PAD = 40;
export const STAMP_BORDER = 10;
export const stampRoom = (): number => BOX_W - STAMP_BOX - 2 * STAMP_PAD - 2 * STAMP_BORDER;

const STAMP_INK =
  "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='s'><feTurbulence type='fractalNoise' baseFrequency='1.4' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.4 1.55'/></filter><rect width='200' height='200' filter='url(%23s)'/></svg>\")";

export const stampSize = (text: string): number => {
  const words = text.split(/\s+/).filter(Boolean);
  const widest = Math.max(0, ...words.map((w) => unboundedEm(w.toUpperCase())));
  let size = STAMP_MAX;
  while (size > STAMP_MIN && widest * size > stampRoom() * 0.9) size -= 2;
  return size;
};

export const slam = (frame: number, at: number): { scale: number; opacity: number } => {
  if (frame < at) return { scale: 1, opacity: 0 };
  const t = interpolate(frame - at, [0, STAMP_SLAM], [0, 1], { extrapolateRight: "clamp" });
  return { scale: 1.5 - 0.5 * t, opacity: Math.min(1, 0.4 + t) };
};

export const Stamp: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const text = str(props.text, "…").toUpperCase();
  const motion = slam(frame, enterFor("text", items, from, to));
  return (
    <Column props={props} valign="center">
      <div style={{ display: "flex", justifyContent: "center", padding: "60px 0" }}>
        <div
          style={{
            transform: `rotate(${STAMP_TILT}deg) scale(${motion.scale})`,
            opacity: motion.opacity,
            background: "rgba(13,15,18,.82)",
            boxShadow: "0 0 60px 30px rgba(13,15,18,.6)",
          }}
        >
        <div
          style={{
            border: `10px solid ${DOCU.accent}`,
            outline: `4px solid ${DOCU.accent}`,
            outlineOffset: 10,
            padding: "26px 40px 30px",
            maxWidth: BOX_W - STAMP_BOX,
            boxSizing: "border-box",
            textAlign: "center",
            overflowWrap: "normal",
            wordBreak: "keep-all",
            fontFamily: fonts.brand,
            fontWeight: 800,
            fontSize: stampSize(text),
            lineHeight: 1.12,
            letterSpacing: 2,
            color: DOCU.accent,
            WebkitMaskImage: STAMP_INK,
            maskImage: STAMP_INK,
          }}
        >
          {text}
        </div>
        </div>
      </div>
    </Column>
  );
};
