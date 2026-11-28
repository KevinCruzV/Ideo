import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { BodyPart, bodyPart } from "./bodyOptions";
import { list, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { Rows } from "./Rows";
import { enterFor } from "./timing";

type Mark = { part: BodyPart; label: string };

export const marksOf = (value: unknown): Mark[] =>
  list(value, 4).flatMap((m) => {
    const o = m && typeof m === "object" ? (m as Record<string, unknown>) : { part: m };
    const part = bodyPart(o.part);
    return part ? [{ part, label: str(o.label).slice(0, 28) }] : [];
  });

const POSTURES: Record<string, string> = {
  "lying-fetal": "Sur le côté, en chien de fusil",
  "lying-back": "Sur le dos",
  "lying-stomach": "Sur le ventre",
  "lying-starfish": "En étoile de mer",
  "lying-side-left": "Sur le côté",
  "lying-side-right": "Sur le côté",
  sitting: "Assis",
  standing: "Debout",
  walking: "En marche",
  running: "En course",
};

export const postureLabel = (pose: string): string => (Object.prototype.hasOwnProperty.call(POSTURES, pose) ? POSTURES[pose] : "");

const PART_NAMES: Record<BodyPart, string> = {
  head: "Tête",
  brain: "Cerveau",
  neck: "Nuque",
  throat: "Gorge",
  shoulders: "Épaules",
  chest: "Poitrine",
  heart: "Cœur",
  lungs: "Poumons",
  stomach: "Estomac",
  back: "Dos",
  spine: "Colonne",
  hips: "Hanches",
  arms: "Bras",
  hands: "Mains",
  knees: "Genoux",
  legs: "Jambes",
  feet: "Pieds",
};

export const BodyScene: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const posture = postureLabel(str(props.pose));
  const marks = marksOf(props.marks);
  const postureAt = enterFor("pose", items, from, to);
  const rows = marks.map((m) => m.label || PART_NAMES[m.part]);
  const prefixes = marks.map((m) => (m.label ? PART_NAMES[m.part] : ""));
  const ats = marks.map((_, i) => enterFor(`marks.${i}`, items, from, to));

  const head = posture ? (
    <Fade at={postureAt} style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: 64, lineHeight: 1.2, color: DOCU.ink, marginBottom: marks.length ? 28 : 0 }}>
      {posture}
    </Fade>
  ) : null;

  return <Rows props={props} rows={rows} prefixes={prefixes} ats={ats} head={head} />;
};
