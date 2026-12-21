// Any kit scene as a Remotion component: <Composition component={KitScene} defaultProps={{scene: 'lake_sunset'}} .../>
import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {W, H} from '../hillside/wind';
import {paintScene, drawScene, Painted} from './scene';
import {SCENES} from './scenes';
import {MoodSpec} from './moods';

const DONE = new Map<string, Painted>();                 // painted once per render tab
export const KitScene: React.FC<{scene: string; at?: number; mood?: MoodSpec}> = ({scene, at, mood}) => {
  const c = useRef<HTMLCanvasElement>(null), frame = useCurrentFrame(), {fps} = useVideoConfig();
  useLayoutEffect(() => {
    if (!c.current) return; const s = SCENES[scene]; if (!DONE.has(scene)) DONE.set(scene, paintScene(s));
    drawScene(c.current, s, DONE.get(scene)!, at ?? frame / fps, mood);
  }, [frame, fps, scene, at, mood]);
  return <AbsoluteFill style={{backgroundColor: '#000'}}><canvas ref={c} width={W} height={H} style={{width: W, height: H}} /></AbsoluteFill>;
};
