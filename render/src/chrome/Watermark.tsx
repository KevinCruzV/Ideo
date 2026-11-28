import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { textWidth } from "../text/fit";

export const WATERMARK_SIZE = 26;
const WATERMARK_BRAND_EM = 1.38;

export const watermarkWidth = (text: string): number => textWidth(text, WATERMARK_SIZE) * WATERMARK_BRAND_EM;

export const watermarkLeft = (text: string): number => layout.width - layout.safeRight - watermarkWidth(text);

export const Watermark: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      top: layout.marginTop,
      right: layout.safeRight,
      color: DOCU.mute,
      fontFamily: fonts.brand,
      fontWeight: 600,
      fontSize: WATERMARK_SIZE,
      lineHeight: 1.2,
      whiteSpace: "nowrap",
    }}
  >
    {text}
  </div>
);
