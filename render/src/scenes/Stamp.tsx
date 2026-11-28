import React from "react";
import { Mark } from "../docu/Mark";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const Stamp: React.FC<SceneProps> = ({ props, items, from, to }) => (
  <Column props={props}>
    <Fade at={enterFor("text", items, from, to)} style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: 84, lineHeight: 1.35 }}>
      <Mark>{str(props.text, "…")}</Mark>
    </Fade>
  </Column>
);
