import React from "react";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { BOX_L, BOX_W, SAFE_L, SAFE_W } from "./Stage";
import { fonts } from "../theme";
import { stripAct } from "./coerce";

export const KICKER_SIZE = 46;

export const Kicker: React.FC<{ text: string; left?: number; center?: boolean }> = ({ text, left = BOX_L, center = false }) => {
  const clean = stripAct(text).slice(0, 28);
  if (!clean) return null;
  const fit = fitText(clean, { maxWidth: BOX_W * 0.9, maxLines: 1, max: KICKER_SIZE, min: 26 });
  return (
    <div
      style={{
        position: "absolute",
        left: center ? SAFE_L : left,
        width: center ? SAFE_W : undefined,
        textAlign: center ? "center" : undefined,
        top: 0,
        color: DOCU.ink,
        textShadow: "0 2px 10px rgba(0,0,0,0.9), 0 0 3px rgba(0,0,0,0.8)",
        fontFamily: fonts.text,
        fontWeight: 600,
        fontSize: fit.size,
        lineHeight: 1.2,
        whiteSpace: "nowrap",
      }}
    >
      {fit.lines[0] ?? clean}
    </div>
  );
};
