import React from "react";
import { AbsoluteFill } from "remotion";
import { Photo } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { BRAND_WIDE, fonts, layout } from "../theme";
import { photoSource, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RIGHT = layout.width - layout.safeRight;
const WIDTH = RIGHT - layout.safeLeft;
const PHOTO_H = 1280;
const NAME_TOP = 1150;

export const PersonCard: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const name = str(props.name, "?").toUpperCase();
  const role = str(props.role);
  const photo = photoSource(props.photo);
  const nameAt = enterFor("name", items, from, to);
  const roleAt = Math.max(nameAt + 6, enterFor("role", items, from, to));
  const fit = fitText(name, { maxWidth: WIDTH / BRAND_WIDE, maxLines: 1, max: 88, min: 40 });

  const nameStyle: React.CSSProperties = {
    fontFamily: fonts.brand,
    fontWeight: 800,
    fontSize: fit.size,
    lineHeight: 1.1,
    color: DOCU.ink,
    overflowWrap: "break-word",
  };
  const roleStyle: React.CSSProperties = {
    fontFamily: fonts.text,
    fontWeight: 500,
    fontSize: 38,
    lineHeight: 1.25,
    color: DOCU.mute,
    marginTop: 18,
  };

  if (!photo) {
    return (
      <AbsoluteFill style={{ background: DOCU.bg }}>
        <div style={{ position: "absolute", left: layout.safeLeft, width: WIDTH, top: layout.captionTop / 2, transform: "translateY(-50%)" }}>
          <Fade at={nameAt} style={nameStyle}>
            {name}
          </Fade>
          {role ? (
            <Fade at={roleAt} style={roleStyle}>
              {role}
            </Fade>
          ) : null}
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ background: DOCU.bg }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: layout.width, height: PHOTO_H, overflow: "hidden" }}>
        <Photo src={photo} from={from} to={to} />
      </div>
      <div style={{ position: "absolute", left: layout.safeLeft, width: WIDTH, top: NAME_TOP }}>
        <Fade at={nameAt} style={nameStyle}>
          {name}
        </Fade>
        {role ? (
          <Fade at={roleAt} style={roleStyle}>
            {role}
          </Fade>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
