import React from "react";
import { useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";

export const WATERMARK_SIZE = 30;
export const WATERMARK_TOP = layout.progressTop - 10;
export const WATERMARK_FRAMES = 150;
export const WATERMARK_OPACITY = 0.8;
const FADE = 12;

export const watermarkOpacity = (frame: number): number => {
  if (frame < 0 || frame >= WATERMARK_FRAMES) return 0;
  const rise = Math.min(1, (frame + 1) / FADE);
  const fall = Math.min(1, (WATERMARK_FRAMES - frame) / FADE);
  return WATERMARK_OPACITY * Math.min(rise, fall);
};

export const Watermark: React.FC<{ text: string }> = ({ text }) => {
  const opacity = watermarkOpacity(useCurrentFrame());
  if (!text || opacity <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: WATERMARK_TOP,
        left: layout.safeCenterX - 300,
        width: 600,
        textAlign: "center",
        color: DOCU.ink,
        fontFamily: fonts.brand,
        fontWeight: 600,
        fontSize: WATERMARK_SIZE,
        lineHeight: 1.2,
        letterSpacing: 1,
        whiteSpace: "nowrap",
        textShadow: "0 2px 10px rgba(0,0,0,.7)",
        opacity,
      }}
    >
      {text}
    </div>
  );
};
