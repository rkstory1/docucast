// The film: SPECS (shots.tsx, or shots1.tsx + shots2.tsx ... for a long film) drawn by scene.tsx. A shot's start is
// its `at` (a word: 0.2 s before it is spoken, or seconds). After any change: node dump-shots.mjs (events for the
// sound and the checks).
import React from 'react';
import { Film, ShotDef } from './px/film';
import { END } from './px/time';
import { Scene, Spec, startOf } from './scene';
import { SPECS as S1 } from './shots';

export const SPECS: Spec[] = [...S1];
const starts = SPECS.map((s) => (typeof s.at === 'number' ? s.at : startOf(s.at, s.p)));
export const SHOTS: ShotDef[] = SPECS.map((s, i) => {
  const C: React.FC = () => <Scene s={s} start={starts[i]} />;
  C.displayName = s.id;
  return { C, at: starts[i], tin: s.tin, id: s.id };
});

export const Video: React.FC = () => <Film shots={SHOTS} end={END} />;
