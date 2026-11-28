import React from "react";
import { AbsoluteFill } from "remotion";
import { DOCU } from "../docu/tokens";

export const Background: React.FC<{ color?: string }> = ({ color }) => <AbsoluteFill style={{ background: color ?? DOCU.bg }} />;
