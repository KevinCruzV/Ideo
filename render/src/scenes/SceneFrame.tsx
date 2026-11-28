import React from "react";
import { Backdrop } from "../docu/Backdrop";
import { DOCU } from "../docu/tokens";
import { fonts, layout, visibleStageTop } from "../theme";
import { num, photoSource, str } from "./coerce";
import { quoteView } from "./Quote";
import { IMAGE_FRAME } from "./ImageScene";
import { Kicker } from "./Kicker";
import { BOX_CX, BOX_L, SAFE_L, SAFE_W, STAGE_H, Stage } from "./Stage";

const SAFE_SHIFT = layout.safeCenterX - BOX_CX;

export const BLEED_KICKER_SHIFT = visibleStageTop - layout.stageTop;
export const DATE_SIZE = 56;
export const DATE_TOP = 262;
export const SOURCE_SIZE = 40;
export const SOURCE_TOP = STAGE_H - SOURCE_SIZE * 1.6;
export const SOURCE_LINE = SOURCE_SIZE * layout.safeScale * 1.2;
const SOURCE_GAP = 12;
const SHADOW = "0 2px 14px rgba(0,0,0,.85)";

export const BLEED_TYPES: ReadonlySet<string> = new Set(["image", "artwork", "person-card", "illustration"]);

export const centersText = (type?: string): boolean => type === "counter" || type === "quote";

export const showsBackdrop = (type: string | undefined, props: Record<string, unknown>): boolean =>
  frameScale(type) !== 1 && !(type === "quote" && quoteView(str(props.speaker)) === "enregistrement");

export const frameScale = (type?: string): number => (type && BLEED_TYPES.has(type) ? 1 : layout.safeScale);

const YEAR = /(?<!\d)(?<!\b(?:vol|article|n°)\.?\s*)(?:1[5-9]\d{2}|20\d{2})(?!\d)(?!\s*(?:euros?\b|€|km\b|m\b))/i;

export const bigDate = (kicker: string): boolean => YEAR.test(kicker);

export const framedImage = (type: string | undefined, props: Record<string, unknown>): boolean =>
  type === "image" && photoSource(props.image) !== null && props.frame !== "plein";

export const bleedSourceTop = (framed: boolean, plainKicker: boolean): number => {
  if (!framed) return visibleStageTop + 64;
  return (plainKicker ? visibleStageTop : IMAGE_FRAME.top) - SOURCE_GAP - SOURCE_LINE;
};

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

const Source: React.FC<{ text: string; bleed: boolean; top?: number; center?: boolean }> = ({ text, bleed, top, center = false }) => (
  <div
    style={{
      position: "absolute",
      left: center ? SAFE_L : bleed ? layout.safeLeft : BOX_L,
      width: center ? SAFE_W : undefined,
      textAlign: center ? "center" : undefined,
      top: top ?? SOURCE_TOP,
      maxWidth: center ? undefined : 720,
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

export const SceneFrame: React.FC<{ props: Record<string, unknown>; type?: string; span?: number; children: React.ReactNode }> = ({ props, type, span = 1, children }) => {
  const bleed = frameScale(type) === 1;
  const kicker = str(props.kicker);
  const source = str(props.source).slice(0, 40);
  const dated = bleed && kicker !== "" && bigDate(kicker);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      {showsBackdrop(type, props) ? <Backdrop src={photoSource(props.backdrop)} span={span} seed={num(props.drift) ?? 0} /> : null}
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
            <Kicker text={kicker} center={centersText(type)} />
          </Stage>
        ) : null}
        {source && !bleed ? (
          <Stage>
            <Source text={source} bleed={false} center={centersText(type)} />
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
      {source && bleed ? <Source text={source} bleed top={bleedSourceTop(framedImage(type, props), kicker !== "" && !dated)} /> : null}
    </div>
  );
};
