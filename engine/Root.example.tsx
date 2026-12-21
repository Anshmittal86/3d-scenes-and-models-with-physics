// Register the anime-scenes compositions. Merge these <Composition>s into your project's src/Root.tsx
// (or use this file as src/Root.tsx in a fresh Remotion project).
import React from 'react';
import {Composition} from 'remotion';
import {Hillside, HILLSIDE_SEC} from './anime/hillside/Hillside';
import {Forest, FOREST_SEC} from './anime/forest/Forest';
import {TreeSpecies} from './anime/tree/TreeSpecies';
import {WindClip, WIND_CLIPS} from './anime/WindScene';
import {HighlandScene} from './anime/highland/Highland';
import {KitScene} from './anime/kit/KitScene';
import {SCENES} from './anime/kit/scenes';
import {RainPond, POND_SEC} from './anime/rain/PondScene';
import {RainCozy, COZY_SEC} from './anime/rain/RainScene';

// a mood written as numbers on top of a preset (what the skill makes from one sentence)
const AUTUMN_EVENING = {
  skyTop: [64, 60, 92], skyMid: [150, 118, 120], skyHor: [232, 146, 96], sunVis: 0.45, sunCol: [255, 170, 96],
  cumulus: 0.6, overcast: 0.6, rim: 1.0, rimCol: [255, 140, 60], warmth: 2.4, sat: 0.95, exposure: 0.9,
  haze: 0.55, hazeCol: [220, 150, 110], rain: 0.55, wind: 0.6,
} as const;

const HD = {fps: 30, width: 1920, height: 1080} as const;

export const RemotionRoot: React.FC = () => (
  <>
    {/* the full scene: Windy Hillside Overlook, 24 s with a slow camera glide */}
    <Composition id="Hillside-move" component={Hillside} defaultProps={{}} durationInFrames={HILLSIDE_SEC * 30} fps={30} width={1920} height={1080} />
    <Composition id="Hillside-still" component={Hillside} defaultProps={{at: 7.6, opts: {}}} durationInFrames={1} fps={30} width={1920} height={1080} />
    {/* a smaller meadow with fence and poles (1280 x 720) */}
    {(['still', 'move'] as const).map((m) => (
      <Composition key={m} id={`AnimeForest-${m}`} component={Forest} defaultProps={{mode: m}} durationInFrames={m === 'move' ? FOREST_SEC * 30 : 1} fps={30} width={1280} height={720} />
    ))}
    {/* species sheets: check a new species next to the others */}
    {[0, 1].map((pg) => <Composition key={`sp${pg}`} id={`AnimeTreeSpecies-${pg}`} component={TreeSpecies} defaultProps={{page: pg, seed: 0}} durationInFrames={1} fps={30} width={1920} height={1080} />)}
    {/* single trees and small scenes in the wind */}
    {Object.entries(WIND_CLIPS).map(([k, v]) => <Composition key={k} id={`WindScene-${k}`} component={WindClip} defaultProps={v.p} durationInFrames={Math.round(v.sec * 30)} fps={30} width={1920} height={1080} />)}
    {/* ---- weather and light: the Highland Overlook (WebGL2: --gl=angle on a computer with a graphics card, no --gl option without one) ---- */}
    {/* the 20 s arc: golden hour -> storm + lightning at 8.0 s -> cold mist -> snow, one continuous shot */}
    <Composition id="Weather-timelapse" component={HighlandScene} defaultProps={{mode: 'timelapse' as const}} durationInFrames={20 * 30} {...HD} />
    <Composition id="Weather-still" component={HighlandScene} defaultProps={{mode: 'timelapse' as const, at: 1.5}} durationInFrames={1} {...HD} />
    {/* one preset held (camera and wind still move): flat, golden_hour, storm, cold_mist, snow */}
    <Composition id="Weather-preset" component={HighlandScene} defaultProps={{mode: 'preset' as const, preset: 'golden_hour' as const}} durationInFrames={8 * 30} {...HD} />
    <Composition id="Weather-storm-still" component={HighlandScene} defaultProps={{mode: 'timelapse' as const, at: 6.5}} durationInFrames={1} {...HD} />
    <Composition id="Weather-mist-still" component={HighlandScene} defaultProps={{mode: 'preset' as const, preset: 'cold_mist' as const, at: 2}} durationInFrames={1} {...HD} />
    <Composition id="Weather-snow-still" component={HighlandScene} defaultProps={{mode: 'preset' as const, preset: 'snow' as const, at: 2}} durationInFrames={1} {...HD} />
    {/* before / after: preset a on the right, b revealed by a wipe from the left */}
    <Composition id="Weather-wipe" component={HighlandScene} defaultProps={{mode: 'wipe' as const, a: 'flat' as const, b: 'golden_hour' as const}} durationInFrames={6 * 30} {...HD} />
    {/* a new mood from one sentence: "autumn evening with light rain" */}
    <Composition id="Weather-autumn" component={HighlandScene} defaultProps={{mode: 'preset' as const, preset: 'golden_hour' as const, custom: AUTUMN_EVENING as never}} durationInFrames={8 * 30} {...HD} />
    <Composition id="Weather-autumn-still" component={HighlandScene} defaultProps={{mode: 'preset' as const, preset: 'golden_hour' as const, custom: AUTUMN_EVENING as never, at: 2}} durationInFrames={1} {...HD} />
    {/* ---- rain: the forest pond and the veranda (each tab paints for a while first: --timeout=300000) ---- */}
    <Composition id="RainPond-move" component={RainPond} defaultProps={{}} durationInFrames={POND_SEC * 30} {...HD} />
    <Composition id="RainPond-still" component={RainPond} defaultProps={{at: 9, opts: {}}} durationInFrames={1} {...HD} />
    <Composition id="RainPond-drizzle" component={RainPond} defaultProps={{at: 9, opts: {amount: 0.3}}} durationInFrames={1} {...HD} />
    <Composition id="RainPond-downpour" component={RainPond} defaultProps={{at: 9, opts: {amount: 1.6}}} durationInFrames={1} {...HD} />
    <Composition id="RainCozy-move" component={RainCozy} defaultProps={{}} durationInFrames={COZY_SEC * 30} {...HD} />
    <Composition id="RainCozy-still" component={RainCozy} defaultProps={{at: 6, opts: {}}} durationInFrames={1} {...HD} />
    {/* ---- scenes made from parts (anime/kit/scenes.ts): Kit-<name>, WebGL2 too ---- */}
    {Object.entries(SCENES).map(([k, v]) => <Composition key={`kit${k}`} id={`Kit-${k.replace(/_/g, '-')}`} component={KitScene} defaultProps={{scene: k}} durationInFrames={Math.round(v.sec * 30)} {...HD} />)}
  </>
);
