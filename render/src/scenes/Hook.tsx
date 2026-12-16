import React from "react";
import { Mark } from "../docu/Mark";
import { Photo } from "../docu/Photo";
import { DOCU, markParts } from "../docu/tokens";
import { AbsoluteFill } from "remotion";
import { unboundedEm } from "../text/unbounded";
import { fonts, layout } from "../theme";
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

export const OPENING_MAX = 116;
export const OPENING_MIN = 64;
export const OPENING_W = 720;
export const OPENING_LEFT = layout.safeLeft;
export const OPENING_ALIGN = "left";
export const OPENING_TOP = 470;
export const RECAP_TAG_SIZE = 56;

export const recapTag = (chapter?: { part: number; total: number; label: string }): string | null =>
  chapter && chapter.total > 1 && chapter.part > 1 ? `${chapter.label} ${chapter.part}` : null;

export const RecapTagContext = React.createContext<string | null>(null);

export const keepTogether = (title: string, accent: string): string => {
  const wanted = accent.trim();
  return wanted ? title.replace(wanted, wanted.replace(/\s+/g, "\u00a0")) : title;
};

export const openingSize = (title: string, accent?: string): number => {
  const widest = Math.max(0, ...keepTogether(title, accent ?? "").split(/[ \t\n]+/).filter(Boolean).map((w) => unboundedEm(w)));
  let size = OPENING_MAX;
  while (size > OPENING_MIN && widest * size * (accent ? 1.06 : 1) > OPENING_W * 0.96) size -= 2;
  return size;
};

const OpeningTitle: React.FC<{ title: string; accent: string; tag: string | null }> = ({ title, accent, tag }) => {
  const joined = keepTogether(title, accent);
  const parts = markParts(joined, accent ? keepTogether(accent, accent) : undefined);
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(13,15,18,.2) 0%, rgba(13,15,18,.62) 28%, rgba(13,15,18,.62) 46%, transparent 70%)" }} />
      {tag ? (
        <div
          style={{
            position: "absolute",
            left: layout.safeCenterX,
            transform: "translateX(-50%)",
            bottom: 1920 - OPENING_TOP + 24,
            fontFamily: fonts.brand,
            fontWeight: 700,
            fontSize: RECAP_TAG_SIZE,
            lineHeight: 1.1,
            color: DOCU.ink,
            textShadow: "0 4px 30px rgba(0,0,0,.7)",
            whiteSpace: "nowrap",
          }}
        >
          <Mark>{tag}</Mark>
        </div>
      ) : null}
      <div
        style={{
          position: "absolute",
          left: OPENING_LEFT,
          top: OPENING_TOP,
          width: OPENING_W,
          textAlign: OPENING_ALIGN,
          fontFamily: fonts.brand,
          fontWeight: 700,
          fontSize: openingSize(title, accent),
          textWrap: "balance",
          lineHeight: 1.1,
          color: DOCU.ink,
          textShadow: "0 4px 30px rgba(0,0,0,.7)",
        }}
      >
        {parts ? (
          <>
            {parts.before}
            <Mark>{parts.mark}</Mark>
            {parts.after}
          </>
        ) : (
          title
        )}
      </div>
    </>
  );
};

export const Hook: React.FC<SceneProps> = ({ props, from, to }) => {
  const view = hookView(props);
  const tag = React.useContext(RecapTagContext);
  const title = props.role === "question" ? "" : str(props.title);
  if (view === "photo")
    return (
      <>
        <Photo src={photoSource(props.photo) as string} seed={num(props.drift) ?? 0} from={from} to={to} />
        {title ? <OpeningTitle title={title} accent={str(props.accent)} tag={tag} /> : null}
      </>
    );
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
