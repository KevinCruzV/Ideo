import React from "react";
import { Mark } from "../docu/Mark";
import { DOCU, markParts } from "../docu/tokens";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { FadeSpan } from "./Fade";
import type { SceneProps } from "./registry";

export const Hook: React.FC<SceneProps> = ({ props }) => {
  const text = str(props.text, "…");
  const parts = markParts(text, str(props.accent) || undefined);
  return (
    <Column props={props}>
      <div style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: 88, lineHeight: 1.22, color: DOCU.ink }}>
        {parts ? (
          <>
            <FadeSpan at={0}>{parts.before}</FadeSpan>
            <FadeSpan at={8}>
              <Mark>{parts.mark}</Mark>
            </FadeSpan>
            <FadeSpan at={14}>{parts.after}</FadeSpan>
          </>
        ) : (
          <FadeSpan at={0}>{text}</FadeSpan>
        )}
      </div>
    </Column>
  );
};
