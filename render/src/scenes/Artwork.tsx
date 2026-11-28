import React from "react";
import { AbsoluteFill } from "remotion";
import { Photo } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { num, photoSource, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RIGHT = layout.width - layout.safeRight;
const CAPTION_GAP = 28;

export const Artwork: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const title = str(props.title, "?");
  const artist = str(props.artist);
  const image = photoSource(props.image);
  const seed = num(props.drift) ?? 0;
  const titleAt = enterFor("title", items, from, to);
  const artistAt = Math.max(titleAt + 6, enterFor("artist", items, from, to));
  const bare = !image;

  const block: React.CSSProperties = bare
    ? { position: "absolute", left: layout.safeLeft, width: RIGHT - layout.safeLeft, top: layout.captionTop / 2, transform: "translateY(-50%)" }
    : { position: "absolute", left: layout.safeLeft, width: RIGHT - layout.safeLeft, top: layout.captionTop - CAPTION_GAP, transform: "translateY(-100%)" };

  return (
    <AbsoluteFill style={{ background: DOCU.bg }}>
      {image ? <Photo src={image} seed={seed} from={from} to={to} fit="cover" /> : null}
      <div style={{ ...block, overflowWrap: "break-word" }}>
        <Fade
          at={titleAt}
          style={{
            fontFamily: fonts.text,
            fontWeight: bare ? 700 : 600,
            fontSize: bare ? 64 : 30,
            lineHeight: 1.25,
            color: bare ? DOCU.ink : DOCU.mute,
          }}
        >
          {title}
        </Fade>
        {artist ? (
          <Fade
            at={artistAt}
            style={{
              fontFamily: fonts.text,
              fontWeight: 500,
              fontSize: bare ? 38 : 30,
              lineHeight: 1.3,
              marginTop: bare ? 16 : 4,
              color: DOCU.mute,
            }}
          >
            {artist}
          </Fade>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
