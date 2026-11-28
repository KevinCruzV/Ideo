import React from "react";
import { AbsoluteFill } from "remotion";
import { Photo } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { photoSource, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RIGHT = layout.width - layout.safeRight;
const CAPTION_GAP = 28;

export const ImageScene: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const image = photoSource(props.image);
  const caption = str(props.caption);
  const captionAt = enterFor("caption", items, from, to);

  if (!image) {
    return (
      <AbsoluteFill style={{ background: DOCU.bg }}>
        {caption ? (
          <Fade
            at={captionAt}
            style={{
              position: "absolute",
              left: layout.safeLeft,
              width: RIGHT - layout.safeLeft,
              top: layout.captionTop / 2,
              transform: "translateY(-50%)",
              fontFamily: fonts.text,
              fontWeight: 600,
              fontSize: 56,
              lineHeight: 1.2,
              color: DOCU.ink,
              overflowWrap: "break-word",
            }}
          >
            {caption}
          </Fade>
        ) : null}
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ background: DOCU.bg }}>
      <Photo src={image} from={from} to={to} fit="cover" />
      {caption ? (
        <Fade
          at={captionAt}
          style={{
            position: "absolute",
            left: layout.safeLeft,
            width: RIGHT - layout.safeLeft,
            top: layout.captionTop - CAPTION_GAP,
            transform: "translateY(-100%)",
            fontFamily: fonts.text,
            fontWeight: 500,
            fontSize: 30,
            lineHeight: 1.3,
            color: DOCU.mute,
            overflowWrap: "break-word",
          }}
        >
          {caption}
        </Fade>
      ) : null}
    </AbsoluteFill>
  );
};
