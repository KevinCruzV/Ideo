import React from "react";
import { DOCU } from "../docu/tokens";
import { BRAND_WIDE, fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import { commonFit } from "./FactChips";
import type { SceneProps } from "./registry";
import { BOX_W } from "./Stage";
import { enterFor } from "./timing";
import { RULE } from "./Rows";

export const Versus: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const left = str(props.left, "…").slice(0, 24);
  const right = str(props.right, "…").slice(0, 24);
  const [leftFit, rightFit] = commonFit([left, right], BOX_W / BRAND_WIDE, 2, 150, 60);
  const leftAt = enterFor("left", items, from, to);
  const rightAt = Math.max(leftAt + 6, enterFor("right", items, from, to));
  const blocks = [
    { key: "left", fit: leftFit, at: leftAt },
    { key: "right", fit: rightFit, at: rightAt },
  ];

  return (
    <Column props={props}>
      {blocks.map((b, i) => (
        <Fade
          key={b.key}
          at={b.at}
          style={{ padding: "48px 0", borderTop: i === 0 ? undefined : `2px solid ${RULE}` }}
        >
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
