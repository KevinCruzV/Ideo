import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts, layout, visibleStageTop } from "../theme";
import { str } from "./coerce";
import { Kicker } from "./Kicker";
import { BOX_CX, BOX_L, STAGE_H, Stage } from "./Stage";

const SAFE_SHIFT = layout.safeCenterX - BOX_CX;

export const BLEED_KICKER_SHIFT = visibleStageTop - layout.stageTop;
export const DATE_SIZE = 56;
export const DATE_TOP = 262;
export const SOURCE_SIZE = 40;
const SHADOW = "0 2px 14px rgba(0,0,0,.85)";

export const BLEED_TYPES: ReadonlySet<string> = new Set(["image", "artwork", "person-card", "illustration"]);

export const frameScale = (type?: string): number => (type && BLEED_TYPES.has(type) ? 1 : layout.safeScale);

export const bigDate = (kicker: string): boolean => /(^|\D)(1\d{3}|20\d{2})(\D|$)/.test(kicker);

const DateMark: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      right: layout.safeRight,
      top: DATE_TOP,
      maxWidth: 520,
      textAlign: "right",
      fontFamily: fonts.brand,
      fontWeight: 700,
      fontSize: DATE_SIZE,
      lineHeight: 1.05,
      color: DOCU.ink,
      textShadow: SHADOW,
    }}
  >
    {text}
  </div>
);

const Source: React.FC<{ text: string; bleed: boolean }> = ({ text, bleed }) => (
  <div
    style={{
      position: "absolute",
      left: bleed ? layout.safeLeft : BOX_L,
      top: bleed ? visibleStageTop + 64 : STAGE_H - SOURCE_SIZE * 1.6,
      maxWidth: 720,
      fontFamily: fonts.text,
      fontWeight: 500,
      fontSize: bleed ? SOURCE_SIZE * layout.safeScale : SOURCE_SIZE,
      lineHeight: 1.2,
      color: DOCU.mute,
      textShadow: bleed ? SHADOW : undefined,
    }}
  >
    {text}
  </div>
);

export const SceneFrame: React.FC<{ props: Record<string, unknown>; type?: string; children: React.ReactNode }> = ({ props, type, children }) => {
  const bleed = frameScale(type) === 1;
  const kicker = str(props.kicker);
  const source = str(props.source).slice(0, 40);
  const dated = bleed && kicker !== "" && bigDate(kicker);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: bleed ? undefined : `translateX(${SAFE_SHIFT}px) scale(${frameScale(type)})`,
          transformOrigin: `${BOX_CX}px ${(layout.stageTop + layout.stageBottom) / 2}px`,
        }}
      >
        {children}
        {kicker && !bleed ? (
          <Stage>
            <Kicker text={kicker} />
          </Stage>
        ) : null}
        {source && !bleed ? (
          <Stage>
            <Source text={source} bleed={false} />
          </Stage>
        ) : null}
      </div>
      {kicker && bleed && !dated ? (
        <div style={{ position: "absolute", inset: 0, transform: `translateY(${BLEED_KICKER_SHIFT}px)` }}>
          <Stage>
            <Kicker text={kicker} left={layout.safeLeft} />
          </Stage>
        </div>
      ) : null}
      {dated ? <DateMark text={kicker} /> : null}
      {source && bleed ? <Source text={source} bleed /> : null}
    </div>
  );
};
