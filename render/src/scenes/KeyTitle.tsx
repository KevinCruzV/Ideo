import React from "react";
import { Mark } from "../docu/Mark";
import { DOCU, markParts } from "../docu/tokens";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { FadeSpan } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const KeyTitle: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const text = str(props.text, "…");
  const parts = markParts(text, str(props.accent) || undefined);
  const textAt = Math.min(enterFor("text", items, from, to), enterFor("accent", items, from, to));
  return (
    <Column props={props}>
      <div style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: 108, lineHeight: 1.16, color: DOCU.ink }}>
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
