import React from "react";
import { useCurrentFrame } from "remotion";
import { layout, visibleStageTop } from "../theme";
import { str } from "./coerce";
import { Kicker } from "./Kicker";
import { framingAt, PUNCH_ORIGIN_Y } from "./punch";
import { BOX_CX, Stage } from "./Stage";

const SAFE_SHIFT = layout.safeCenterX - BOX_CX;

export const BLEED_KICKER_SHIFT = visibleStageTop - layout.stageTop;
export const DRIFT_SCALE = 0.03;

export const BLEED_TYPES: ReadonlySet<string> = new Set(["image", "artwork", "person-card"]);

export const frameScale = (type?: string): number => (type && BLEED_TYPES.has(type) ? 1 : layout.safeScale);

export const SceneFrame: React.FC<{ props: Record<string, unknown>; duration: number; cuts?: number[]; type?: string; children: React.ReactNode }> = ({
  props,
  duration,
  cuts = [],
  type,
  children,
}) => {
  const frame = useCurrentFrame();
  const span = Math.max(1, duration);
  const bleed = frameScale(type) === 1;
  const scale = frameScale(type) * (1 + DRIFT_SCALE * Math.min(1, frame / span));
  const kicker = str(props.kicker);
  const f = framingAt(cuts, frame);
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        transform: `translate(${f.x}px, ${f.y}px) scale(${1 + f.s})`,
        transformOrigin: `${layout.safeCenterX}px ${PUNCH_ORIGIN_Y}px`,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: bleed ? undefined : `translateX(${SAFE_SHIFT}px) scale(${scale})`,
          transformOrigin: `${BOX_CX}px ${(layout.stageTop + layout.stageBottom) / 2}px`,
        }}
      >
        {children}
        {kicker && !bleed ? (
          <Stage>
            <Kicker text={kicker} />
          </Stage>
        ) : null}
      </div>
      {kicker && bleed ? (
        <div style={{ position: "absolute", inset: 0, transform: `translateY(${BLEED_KICKER_SHIFT}px)` }}>
          <Stage>
            <Kicker text={kicker} left={layout.safeLeft} />
          </Stage>
        </div>
      ) : null}
    </div>
  );
};
