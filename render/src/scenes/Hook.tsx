import React from "react";
import { Mark } from "../docu/Mark";
import { Photo } from "../docu/Photo";
import { DOCU, markParts } from "../docu/tokens";
import { fonts } from "../theme";
import { num, photoSource, str } from "./coerce";
import { Column } from "./Column";
import { FadeSpan } from "./Fade";
import type { SceneProps } from "./registry";

export type HookView = "photo" | "text" | "none";

export const hookView = (props: Record<string, unknown>): HookView => {
  if (photoSource(props.photo)) return "photo";
  return props.role === "question" ? "none" : "text";
};

export const hookFrameType = (props: Record<string, unknown>): string | undefined => (photoSource(props.photo) ? "image" : undefined);

export const Hook: React.FC<SceneProps> = ({ props, from, to }) => {
  const view = hookView(props);
  if (view === "photo") return <Photo src={photoSource(props.photo) as string} seed={num(props.drift) ?? 0} from={from} to={to} />;
  if (view === "none") return null;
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
