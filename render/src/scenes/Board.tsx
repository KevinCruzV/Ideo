import React from "react";
import { Img, staticFile } from "remotion";
import { JohnDoe } from "../docu/JohnDoe";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { BRAND_WIDE, fonts } from "../theme";
import { photoSource, str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { BOX_W } from "./Stage";
import { enterFor } from "./timing";

export const NODE_PHOTO = 210;
export const NODE_GAP = 36;
export const ARROW_H = 150;
export const LINE = 6;
export const LABEL_ROOM = BOX_W - NODE_PHOTO - NODE_GAP;
export const MAX_NODES = 4;

export type BoardNode = { label: string; photo: string | null; person: boolean };

export const boardNodes = (value: unknown): BoardNode[] =>
  (Array.isArray(value) ? value : [])
    .filter((n): n is Record<string, unknown> => !!n && typeof n === "object")
    .map((n) => ({ label: str(n.label).slice(0, 24), photo: photoSource(n.photo), person: n.person === true }))
    .filter((n) => n.label !== "")
    .slice(0, MAX_NODES);

export const nodeFit = (label: string) => fitText(label, { maxWidth: LABEL_ROOM / BRAND_WIDE, maxLines: 2, max: 64, min: 36 });

export const NodeSheet: React.FC<{ label: string }> = ({ label }) => (
  <div style={{ width: NODE_PHOTO, height: NODE_PHOTO, flex: "none", border: `${LINE}px solid ${DOCU.accent}`, boxSizing: "border-box", overflow: "hidden" }}>
    <JohnDoe width={NODE_PHOTO - 2 * LINE} height={NODE_PHOTO - 2 * LINE} plate={label} />
  </div>
);

const Arrow: React.FC = () => (
  <svg width={NODE_PHOTO} height={ARROW_H} style={{ display: "block" }} aria-hidden="true">
    <line x1={NODE_PHOTO / 2} y1={10} x2={NODE_PHOTO / 2} y2={ARROW_H - 34} stroke={DOCU.accent} strokeWidth={LINE} />
    <path d={`M ${NODE_PHOTO / 2 - 24} ${ARROW_H - 44} L ${NODE_PHOTO / 2} ${ARROW_H - 10} L ${NODE_PHOTO / 2 + 24} ${ARROW_H - 44}`} fill="none" stroke={DOCU.accent} strokeWidth={LINE} />
  </svg>
);

export const Board: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const nodes = boardNodes(props.nodes);
  const links = (Array.isArray(props.links) ? props.links : []).map((l) => str(l).slice(0, 20));
  const shown = nodes.length > 0 ? nodes : [{ label: "…", photo: null, person: false }];
  return (
    <Column props={props}>
      {shown.map((node, i) => {
        const fit = nodeFit(node.label);
        const nodeAt = enterFor(`nodes.${i}`, items, from, to);
        const nextAt = enterFor(`nodes.${i + 1}`, items, from, to);
        const linkAt = items.some((it) => it.el === `links.${i}`) ? enterFor(`links.${i}`, items, from, to) : nextAt;
        return (
          <React.Fragment key={`node-${i}`}>
            <Fade at={nodeAt} style={{ display: "flex", alignItems: "center", gap: NODE_GAP }}>
              {node.photo ? (
              <div
                style={{
                  width: NODE_PHOTO,
                  height: NODE_PHOTO,
                  flex: "none",
                  boxSizing: "border-box",
                  border: `${LINE}px solid ${DOCU.accent}`,
                  background: DOCU.panel,
                  overflow: "hidden",
                }}
              >
                <Img
                  src={staticFile(node.photo)}
                  style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 25%", filter: "grayscale(1) contrast(1.1) brightness(.85)" }}
                />
              </div>
              ) : node.person ? (
                <NodeSheet label={node.label} />
              ) : null}
              <div
                style={{
                  fontFamily: fonts.brand,
                  fontWeight: 700,
                  fontSize: fit.size,
                  lineHeight: 1.1,
                  color: DOCU.ink,
                  border: node.photo || node.person ? undefined : `${LINE}px solid ${DOCU.accent}`,
                  padding: node.photo || node.person ? undefined : "20px 28px",
                }}
              >
                {fit.lines.map((line, j) => (
                  <div key={j}>{line}</div>
                ))}
              </div>
            </Fade>
            {i < shown.length - 1 ? (
              <Fade at={linkAt} style={{ display: "flex", alignItems: "center", gap: NODE_GAP }}>
                <Arrow />
                {links[i] ? (
                  <div style={{ background: DOCU.accent, color: DOCU.ink, padding: "10px 20px 12px", fontFamily: fonts.text, fontWeight: 700, fontSize: 44, lineHeight: 1.1 }}>
                    {links[i]}
                  </div>
                ) : null}
              </Fade>
            ) : null}
          </React.Fragment>
        );
      })}
    </Column>
  );
};
