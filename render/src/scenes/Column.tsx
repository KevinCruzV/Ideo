import React from "react";
import { areaFor, FitBox } from "./FitBox";
import { areaTop, BOX_L, BOX_W, Stage } from "./Stage";

export const Column: React.FC<{ props: Record<string, unknown>; children: React.ReactNode }> = ({ props, children }) => (
  <Stage>
    <FitBox area={areaFor(areaTop(props) + 24, BOX_L, BOX_W)} valign="top">
      <div style={{ width: BOX_W, textAlign: "left", overflowWrap: "break-word" }}>{children}</div>
    </FitBox>
  </Stage>
);
