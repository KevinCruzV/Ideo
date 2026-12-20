import React from "react";
import { AbsoluteFill } from "remotion";
import { DOCU } from "../docu/tokens";
import { PageChrome, PageProps, PAGES } from "./pages";

export const Carrousel: React.FC<PageProps> = (props) => {
  const Page = PAGES[props.type];
  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      {Page ? <Page {...props} /> : null}
      <PageChrome index={props.index} total={props.total} credit={props.credit} />
    </AbsoluteFill>
  );
};
