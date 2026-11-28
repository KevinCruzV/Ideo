import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";

export const splitOutro = (text: string): { head: string; tail: string } => {
  const cut = text.indexOf(":");
  if (cut > 0) return { head: text.slice(0, cut).trim(), tail: text.slice(cut + 1).trim() };
  const words = text.split(" ").filter((w) => w.length > 0);
  if (words.length < 4) return { head: text, tail: "" };
  return { head: words.slice(0, -2).join(" "), tail: words.slice(-2).join(" ") };
};

export const Outro: React.FC<SceneProps> = ({ props }) => {
  const { head, tail } = splitOutro(str(props.text, "À suivre"));
  return (
    <Column props={props}>
      <Fade at={2} style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: 56, lineHeight: 1.25, color: DOCU.mute }}>
        {head}
      </Fade>
      {tail ? (
        <Fade at={8} style={{ marginTop: 28, fontFamily: fonts.brand, fontWeight: 700, fontSize: 88, lineHeight: 1.22, color: DOCU.ink }}>
          {tail}
        </Fade>
      ) : null}
    </Column>
  );
};
