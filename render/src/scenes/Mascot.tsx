import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const Mascot: React.FC<SceneProps> = ({ props, items, from, to }) => (
  <Column props={props} valign="center">
    <Fade at={enterFor("bubble", items, from, to)} style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: 100, lineHeight: 1.18, color: DOCU.ink, textAlign: "center" }}>
      {str(props.bubble, "…")}
    </Fade>
  </Column>
);
