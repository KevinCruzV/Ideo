import React from "react";
import { str } from "./coerce";
import { Area, AREA_BOTTOM_GAP, areaFor, FitBox } from "./FitBox";
import { SOURCE_TOP } from "./SceneFrame";
import { areaTop, BOX_L, BOX_W, STAGE_H, Stage } from "./Stage";

const SOURCE_ROOM = STAGE_H - SOURCE_TOP + 16;

export const columnArea = (props: Record<string, unknown>): Area =>
  areaFor(areaTop(props) + 24, BOX_L, BOX_W, str(props.source) !== "" ? SOURCE_ROOM : AREA_BOTTOM_GAP);

export const Column: React.FC<{ props: Record<string, unknown>; valign?: "top" | "center"; children: React.ReactNode }> = ({ props, valign = "top", children }) => (
  <Stage>
    <FitBox area={columnArea(props)} valign={valign}>
      <div style={{ width: BOX_W, textAlign: "left", overflowWrap: "break-word" }}>{children}</div>
    </FitBox>
  </Stage>
);
