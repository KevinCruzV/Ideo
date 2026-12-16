import React from "react";
import { Area, AREA_BOTTOM_GAP, areaFor, FitBox } from "./FitBox";
import { areaTop, BOX_L, BOX_W, Stage } from "./Stage";

export const columnArea = (props: Record<string, unknown>): Area =>
  areaFor(areaTop(props) + 24, BOX_L, BOX_W, AREA_BOTTOM_GAP);

export const Column: React.FC<{ props: Record<string, unknown>; valign?: "top" | "center"; children: React.ReactNode }> = ({ props, valign = "top", children }) => (
  <Stage>
    <FitBox area={columnArea(props)} valign={valign}>
      <div style={{ width: BOX_W, textAlign: "left", overflowWrap: "break-word" }}>{children}</div>
    </FitBox>
  </Stage>
);
