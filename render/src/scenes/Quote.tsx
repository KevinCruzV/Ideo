import React from "react";
import { DOCU } from "../docu/tokens";
import { AudioWave, useSegmentAudio } from "../chrome/AudioWave";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const BUBBLE_W = 840;
export const QUOTE_SIZE = 68;
export const SPEAKER_SIZE = 44;

export const Quote: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const text = str(props.text, "…");
  const speaker = str(props.speaker);
  const textAt = enterFor("text", items, from, to);
  const speakerAt = items.some((i) => i.el === "speaker") ? enterFor("speaker", items, from, to) : textAt + 10;
  const audio = useSegmentAudio();
  return (
    <Column props={props}>
      <Fade at={textAt} style={{ width: BUBBLE_W, background: DOCU.panel, padding: "44px 48px", boxSizing: "border-box" }}>
        <div style={{ fontFamily: fonts.text, fontWeight: 400, fontSize: QUOTE_SIZE, lineHeight: 1.25, color: DOCU.ink }}>{text}</div>
        {audio ? (
          <div style={{ marginTop: 28, height: 70 }}>
            <AudioWave levels={audio.levels} start={audio.start} width={BUBBLE_W - 96} height={70} />
          </div>
        ) : null}
      </Fade>
      {speaker ? (
        <Fade at={speakerAt} style={{ marginTop: 22, fontFamily: fonts.text, fontWeight: 600, fontSize: SPEAKER_SIZE, color: DOCU.mute }}>
          {speaker}
        </Fade>
      ) : null}
    </Column>
  );
};
