import React from "react";
import { useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { asRows, Rows } from "./Rows";
import type { SceneProps } from "./registry";
import { stateIndex, stateTimes } from "./timing";

export const ObjectState: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const states = asRows(props.states);
  const shown = states.length > 0 ? states : ["…"];
  const times = stateTimes("states", shown.length, items, from, to);
  const index = stateIndex(times, frame);
  return (
    <Rows
      props={props}
      rows={shown}
      ats={times}
      colors={shown.map((_, i) => (i === index ? DOCU.ink : DOCU.mute))}
    />
  );
};
