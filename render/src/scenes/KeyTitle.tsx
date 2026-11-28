import React from "react";
import { Mark } from "../docu/Mark";
import { DOCU, markParts } from "../docu/tokens";
import { textWidth } from "../text/fit";
import { BRAND_WIDE, fonts } from "../theme";
import { BOX_W } from "./Stage";
import { str } from "./coerce";
import { Column } from "./Column";
import { FadeSpan } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const KEY_TITLE_MAX = 108;
export const KEY_TITLE_MIN = 40;

export const keyTitleSize = (text: string, width: number = BOX_W): number => {
  const words = text.split(/\s+/).filter(Boolean);
  let size = KEY_TITLE_MAX;
  while (size > KEY_TITLE_MIN && words.some((w) => textWidth(w, size) * BRAND_WIDE > width * 0.96)) size -= 2;
  return size;
};

export const KeyTitle: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const text = str(props.text, "…");
  const parts = markParts(text, str(props.accent) || undefined);
  const textAt = Math.min(enterFor("text", items, from, to), enterFor("accent", items, from, to));
  return (
    <Column props={props}>
      <div style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: keyTitleSize(text), lineHeight: 1.16, color: DOCU.ink }}>
        {parts ? (
          <>
            <FadeSpan at={textAt}>{parts.before}</FadeSpan>
            <FadeSpan at={textAt + 5}>
              <Mark>{parts.mark}</Mark>
            </FadeSpan>
            <FadeSpan at={textAt + 9}>{parts.after}</FadeSpan>
          </>
        ) : (
          <FadeSpan at={textAt}>{text}</FadeSpan>
        )}
      </div>
    </Column>
  );
};
