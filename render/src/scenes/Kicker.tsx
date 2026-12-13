import React from "react";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { BOX_L, BOX_W, SAFE_L, SAFE_W } from "./Stage";
import { fonts } from "../theme";
import { stripAct } from "./coerce";

export const KICKER_SIZE = 46;

export const TAG_PAD_TOP = 4;
export const TAG_PAD_BOTTOM = 6;

export const tagStyle = (size: number): React.CSSProperties => ({
  display: "inline-block",
  background: DOCU.accent,
  color: DOCU.ink,
  padding: `${TAG_PAD_TOP}px 12px ${TAG_PAD_BOTTOM}px`,
  fontFamily: fonts.text,
  fontWeight: 700,
  fontSize: size,
  lineHeight: 1.2,
  whiteSpace: "nowrap",
});

export const kickerStyle = (size: number, left: number, center: boolean): React.CSSProperties => ({
  position: "absolute",
  left: center ? SAFE_L + SAFE_W / 2 : left,
  transform: center ? "translateX(-50%)" : undefined,
  top: 0,
  background: DOCU.accent,
  color: DOCU.ink,
  padding: "8px 18px 10px",
  fontFamily: fonts.text,
  fontWeight: 700,
  fontSize: size,
  lineHeight: 1.2,
  whiteSpace: "nowrap",
});

export const Kicker: React.FC<{ text: string; left?: number; center?: boolean }> = ({ text, left = BOX_L, center = false }) => {
  const clean = stripAct(text).slice(0, 28);
  if (!clean) return null;
  const fit = fitText(clean, { maxWidth: BOX_W * 0.9, maxLines: 1, max: KICKER_SIZE, min: 26 });
  return <div style={kickerStyle(fit.size, left, center)}>{fit.lines[0] ?? clean}</div>;
};
