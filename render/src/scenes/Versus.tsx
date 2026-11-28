import React from "react";
import { DOCU } from "../docu/tokens";
import { BRAND_WIDE, fonts } from "../theme";
import { splitLabel, str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import { commonFit } from "./FactChips";
import type { SceneProps } from "./registry";
import { BOX_W } from "./Stage";
import { enterFor } from "./timing";
import { RULE } from "./Rows";

export const sideParts = (text: string): { label: string; value: string } => {
  const { label, rest } = splitLabel(text);
  return { label, value: rest };
};

export const Versus: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const left = sideParts(str(props.left, "…").slice(0, 24));
  const right = sideParts(str(props.right, "…").slice(0, 24));
  const [leftFit, rightFit] = commonFit([left.value || "…", right.value || "…"], BOX_W / BRAND_WIDE, 2, 150, 60);
  const leftAt = enterFor("left", items, from, to);
  const rightAt = Math.max(leftAt + 6, enterFor("right", items, from, to));
  const blocks = [
    { key: "left", label: left.label, fit: leftFit, at: leftAt },
    { key: "right", label: right.label, fit: rightFit, at: rightAt },
  ];

  return (
    <Column props={props}>
      {blocks.map((b, i) => (
        <Fade key={b.key} at={b.at} style={{ padding: "48px 0", borderTop: i === 0 ? undefined : `2px solid ${RULE}` }}>
          {b.label ? (
            <div style={{ fontFamily: fonts.text, fontWeight: 500, fontSize: 36, lineHeight: 1.2, color: DOCU.mute, marginBottom: 16 }}>{b.label}</div>
          ) : null}
          {b.fit.lines.map((line, j) => (
            <div key={j} style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: b.fit.size, lineHeight: 1.15, color: DOCU.ink }}>
              {line}
            </div>
          ))}
        </Fade>
      ))}
    </Column>
  );
};
