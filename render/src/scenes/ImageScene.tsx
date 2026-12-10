import React from "react";
import { AbsoluteFill } from "remotion";
import { Photo } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { HeadlineMotion } from "../motion/HeadlineMotion";
import { headlineWords, sizeOf } from "../motion/motion";
import { ObjectMotion } from "../motion/ObjectMotion";
import { fonts, layout } from "../theme";
import { num, photoSource, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RIGHT = layout.width - layout.safeRight;
export const IMAGE_FRAME = { left: 96, top: 440, width: 804, height: 452 } as const;
const FRAME_LINE = 4;

export const ImageScene: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const image = photoSource(props.image);
  const seed = num(props.drift) ?? 0;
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

  const cutout = photoSource(props.cutout);
  const cutSize = sizeOf(props.photo_size);
  if (props.motion === true && cutout && cutSize) {
    const headline = headlineWords(str(props.headline)).join(" ");
    const duration = Math.max(1, to - from);
    return headline ? (
      <HeadlineMotion cutout={cutout} size={cutSize} headline={headline} caption={caption} captionAt={captionAt} duration={duration} />
    ) : (
      <ObjectMotion image={image} cutout={cutout} size={cutSize} caption={caption} captionAt={captionAt} duration={duration} />
    );
  }

  if (props.frame === "plein") {
    return (
      <AbsoluteFill style={{ background: DOCU.bg }}>
        <Photo src={image} seed={seed} from={from} to={to} fit="cover" focus="50% 28%" scrims />
        {caption ? (
          <Fade
            at={captionAt}
            style={{
              position: "absolute",
              left: layout.safeLeft,
              top: layout.captionTop - 140,
              maxWidth: RIGHT - layout.safeLeft,
              background: DOCU.accent,
              color: DOCU.ink,
              padding: "12px 22px 14px",
              fontFamily: fonts.text,
              fontWeight: 700,
              fontSize: 40,
              lineHeight: 1.15,
              overflowWrap: "break-word",
            }}
          >
            {caption}
          </Fade>
        ) : null}
      </AbsoluteFill>
    );
  }

  const f = IMAGE_FRAME;
  return (
    <AbsoluteFill style={{ background: DOCU.bg }}>
      <div style={{ position: "absolute", left: f.left, top: f.top, width: f.width, height: f.height, overflow: "hidden" }}>
        <Photo src={image} seed={seed} from={from} to={to} fit="cover" focus="50% 50%" scrims={false} />
      </div>
      <div style={{ position: "absolute", left: f.left, top: f.top, width: f.width, height: f.height, border: `${FRAME_LINE}px solid ${DOCU.accent}`, boxSizing: "border-box" }} />
      {caption ? (
        <Fade
          at={captionAt}
          style={{
            position: "absolute",
            left: f.left,
            top: f.top + f.height - FRAME_LINE,
            maxWidth: f.width,
            background: DOCU.accent,
            color: DOCU.ink,
            padding: "12px 22px 14px",
            fontFamily: fonts.text,
            fontWeight: 700,
            fontSize: 40,
            lineHeight: 1.15,
            overflowWrap: "break-word",
          }}
        >
          {caption}
        </Fade>
      ) : null}
    </AbsoluteFill>
  );
};
