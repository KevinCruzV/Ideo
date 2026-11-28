import React from "react";
import { layout, visibleStageTop } from "../theme";
import { str } from "./coerce";
import { Kicker } from "./Kicker";
import { BOX_CX, Stage } from "./Stage";

const SAFE_SHIFT = layout.safeCenterX - BOX_CX;

export const BLEED_KICKER_SHIFT = visibleStageTop - layout.stageTop;

export const BLEED_TYPES: ReadonlySet<string> = new Set(["image", "artwork", "person-card"]);

export const frameScale = (type?: string): number => (type && BLEED_TYPES.has(type) ? 1 : layout.safeScale);

export const SceneFrame: React.FC<{ props: Record<string, unknown>; type?: string; children: React.ReactNode }> = ({ props, type, children }) => {
  const bleed = frameScale(type) === 1;
  const kicker = str(props.kicker);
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
