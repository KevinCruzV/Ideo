import React from "react";
import { Mark } from "../docu/Mark";
import { DOCU, markParts } from "../docu/tokens";
import { unboundedEm } from "../text/unbounded";
import { fonts } from "../theme";
import { BOX_W } from "./Stage";
import { str } from "./coerce";
import { Column } from "./Column";
import { FadeSpan } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const KEY_TITLE_MAX = 132;
export const KEY_TITLE_LINE = 1.34;
export const KEY_TITLE_MIN = 40;

export const MARK_PAD_EM = 0.28;

const wordEms = (text: string, accent?: string): number[] => {
  const wanted = accent?.trim() ?? "";
  const at = wanted ? text.toLowerCase().indexOf(wanted.toLowerCase()) : -1;
  const end = at + wanted.length;
  return Array.from(text.matchAll(/\S+/g), (m) => {
    const start = m.index ?? 0;
    const marked = at >= 0 && start < end && start + m[0].length > at;
    return unboundedEm(m[0]) + (marked ? MARK_PAD_EM : 0);
  });
};

export const keyTitleSize = (text: string, width: number = BOX_W, accent?: string): number => {
  const widest = Math.max(0, ...wordEms(text, accent));
  let size = KEY_TITLE_MAX;
  while (size > KEY_TITLE_MIN && widest * size > width * 0.96) size -= 2;
  return size;
};

export const KeyTitle: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const text = str(props.text, "…");
  const parts = markParts(text, str(props.accent) || undefined);
  const textAt = Math.min(enterFor("text", items, from, to), enterFor("accent", items, from, to));
  return (
    <Column props={props} valign="center">
      <div style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: keyTitleSize(text, BOX_W, parts ? parts.mark : undefined), lineHeight: KEY_TITLE_LINE, color: DOCU.ink, textAlign: "center" }}>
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
