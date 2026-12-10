import { Profiler, type JSX, type ReactNode } from "react";

export interface Sample {
  readonly id: string;
  readonly phase: string;
  readonly actualDuration: number;
}
export function Profiled(props: {
  id: string;
  onSample: (sample: Sample) => void;
  children: ReactNode;
}): JSX.Element {
  return (
    <Profiler
      id={props.id}
      onRender={(id, phase, actualDuration) => {
        props.onSample({ id, phase, actualDuration });
      }}
    >
      {props.children}
    </Profiler>
  );
}
