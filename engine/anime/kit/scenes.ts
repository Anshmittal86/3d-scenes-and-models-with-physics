// Finished scenes made only from parts: copy the nearest one and change it. One place = one function that returns the
// layers, so a series can return to the same place in another mood, camera or season (see `series` at the end).
import {SceneSpec, Layer} from './scene';
import {cycle, cycleLamp, CycleOpts} from './cycle';
import {rickshaw, rickshawLamp, thela, thelaLamp, naav, naavLamp, RickshawOpts, ThelaOpts, NaavOpts} from './vehicles';
import {rainWater, wetRoad, splashes, stoneLantern, lanternFlame, hydrangeas, boulders, Reflected} from './rain';
import {sky, clouds, mountains, hills, treeline, ground, dirtLane, water, grass, flowers, trees, bushes, fence, poles, drift, fireflies, Path, Season} from './parts';

// ---------- places ----------
// a country road with poles on the left and a fence on the right
const ROAD: Path = [[700, 1030, 3], [760, 985, 18], [850, 1010, 62], [960, 900, 140], [1100, 700, 250]];
export const villageRoad = (season: Season = 'summer'): Layer[] => [
  {air: 1, raw: true, parts: [sky(), clouds({list: [[640, 70, 1.3, 0.05, 0.9], [1330, 40, 1.5, 0.05, 0.9], [1720, 50, 2.2, 0.02, 1.2]]})]},
  {air: 0.95, parts: [mountains({seed: 12, height: 270, n: 5, par: 0.06, sharp: 0.6, peaks: [[600, 190], [1090, 235], [1300, 150]]}), hills({rise: 34, seed: 4, col: '#83a79c'})]},
  {air: 0.65, parts: [treeline({ids: season === 'autumn' ? ['autumn', 'faded', 'pine'] : ['pine', 'fir', 'teal', 'linden'], y: 700, gap: [960, 1110], tint: ['#8fb4bc', 0.25]})]},
  {air: 0.35, parts: [
    ground({path: ROAD, season}),
    grass({y0: 700, y1: 790, n: 2600, size: [5, 14], path: ROAD, season, haze: 0.15}),
    poles({near: [330, 880], far: [880, 712], h: [520, 60], n: 6}),
    trees([[season === 'autumn' ? 'rust' : 'birch', 2, 1330, 770, 0.6], [season === 'autumn' ? 'autumn' : 'oak', 3, 1560, 785, 0.78, 1.8], ['faded', 1, 1760, 765, 0.6], [season === 'autumn' ? 'gold' : 'poplar', 1, 120, 760, 0.7]]),
    bushes([[1, 1460, 800, 0.45], [2, 1680, 800, 0.5], [3, 70, 790, 0.4]], {dry: season === 'autumn'}),
    grass({y0: 790, y1: 915, n: 2600, size: [14, 34], path: ROAD, season, seed: 21}),
  ]},
  {air: 0.05, parts: [
    fence({near: [1720, 1010], far: [1120, 745], h: [190, 30], n: 9}),
    grass({y0: 915, y1: 1084, n: 2600, size: [34, 78], path: ROAD, season, seed: 22}),
    flowers({y0: 860, y1: 1060, n: season === 'summer' ? 130 : 40, size: [7, 15], path: ROAD}),
    drift({of: season === 'autumn' ? 'autumn' : 'oak', n: 22, from: 2}),
  ]},
  {air: 0, raw: true, parts: [fireflies({n: 45})]},
  {air: 0, blur: 4, cap: 0, parts: [grass({y0: 1070, y1: 1110, n: 190, size: [110, 210], plain: true, path: ROAD, season, par: 1.4, seed: 23})]},
];
// a lake under mountains, a big tree on the near bank
export const lake = (tree = 'sakura', season: Season = 'spring'): Layer[] => [
  {air: 1, raw: true, parts: [sky(), clouds({list: [[380, 80, 1.5, 0.04, 1], [1180, 60, 1.1, 0.08, 0.8]]})]},
  {air: 0.95, parts: [mountains({seed: 21, height: 380, n: 5, sharp: 0.55, par: 0.05, snowcap: 110, forest: 0.2, shade: [92, 112, 150], lit: [146, 160, 176]}), mountains({seed: 23, height: 170, n: 9, par: 0.09})]},
  {air: 0.6, parts: [ground({y0: 640, y1: 700, season, bump: 4}), treeline({ids: ['pine', 'fir', 'teal', tree], y: 656, scale: [0.12, 0.24], step: 24, par: 0.15})]},
  {air: 0.5, raw: true, parts: [water({y0: 666, y1: 945, calm: 0.9})]},
  {air: 0.05, parts: [
    ground({y0: 905, bump: 26, season, seed: 5}),
    grass({y0: 900, y1: 960, n: 1300, size: [18, 34], season}),
    trees([[tree, 2, 430, 985, 1.35, 2]], {shadow: 0.6}),
    bushes([[2, 1720, 985, 0.6], [1, 160, 1010, 0.6]]),
    grass({y0: 960, y1: 1084, n: 1500, size: [34, 72], season, seed: 24}),
    flowers({y0: 950, y1: 1070, n: 90, size: [8, 15], kinds: ['daisy', 'bell', 'cosmos']}),
    drift({of: tree, n: 46}),
  ]},
  {air: 0, raw: true, parts: [fireflies({y: [880, 1040], n: 40})]},
];

// ---------- scenes ----------
export const SCENES: Record<string, SceneSpec> = {
  road_day: {sec: 8, hor: 700, mood: 'day', gusts: [[2, 0.7], [4.5, 1]], camera: {pan: 120, zoom: [1, 1.05]}, layers: villageRoad()},
  lake_sunset: {sec: 8, hor: 660, sun: {x: 1280, y: 470}, mood: 'sunset', gusts: [[3, 0.4]], camera: {pan: -90, zoom: [1.06, 1]}, layers: lake()},
  // one shot through several moods: [seconds, mood] keys; a key repeated holds that mood
  road_rain_to_night: {sec: 14, hor: 700, sun: {x: 1500, y: 190}, mood: [[0, 'golden_hour'], [3, 'golden_hour'], [5, 'storm'], [9, 'storm'], [12, 'night']], strikes: [7], gusts: [[4.4, 0.8], [6, 1]], camera: {pan: 140}, layers: villageRoad()},
};
// ---------- a series: the same place, told in shots ----------
// Keep the place, seeds and sun side the same; change mood, season, camera. Each entry is a scene of its own
const shot = (o: Partial<SceneSpec> & Pick<SceneSpec, 'mood'>): SceneSpec => ({sec: 6, hor: 700, layers: villageRoad(), camera: {pan: 100}, ...o});
Object.assign(SCENES, {
  series_1_monsoon: shot({mood: 'monsoon', gusts: [[2, 0.5]]}),
  series_2_autumn: shot({mood: {base: 'golden_hour', haze: 0.5}, layers: villageRoad('autumn'), camera: {zoom: [1, 1.12], focus: [1030, 700]}, gusts: [[2.5, 0.9]]}),
  series_3_snow: shot({mood: 'snow', camera: {pan: 60, zoom: [1.1, 1.04]}}),
  series_4_night: shot({mood: 'night', sun: {x: 1420, y: 170}}),
});

// ---------- a pine trail in the mist, written from the skeleton in references/parts-kit.md ----------
const TRAIL: Path = [[684, 700, 3], [760, 780, 20], [880, 640, 80], [1100, 820, 230]];
SCENES.mist_trail = {sec: 6, hor: 680, sun: {x: 1500, y: 190}, mood: 'cold_mist', gusts: [[2, 0.4]], camera: {pan: -90, zoom: [1, 1.05]}, layers: [
  {air: 1, raw: true, parts: [sky(), clouds()]},
  {air: 0.95, parts: [mountains({seed: 35, height: 420, n: 5, sharp: 0.7, snowcap: 120, par: 0.05}), mountains({seed: 37, height: 200, n: 7, forest: 0.9})]},
  {air: 0.65, parts: [treeline({ids: ['pine', 'fir', 'pine'], y: 684, scale: [0.2, 0.34], step: 26, gap: [640, 770]})]},
  {air: 0.35, parts: [
    ground({path: TRAIL}), grass({y0: 680, y1: 900, n: 4200, size: [5, 32], path: TRAIL}),
    trees([['pine', 2, 300, 800, 0.95], ['fir', 1, 130, 830, 0.9], ['pine', 3, 1180, 780, 0.75], ['fir', 2, 1330, 790, 0.7], ['pine', 1, 1640, 850, 1.15]]),
    bushes([[1, 420, 830, 0.5], [2, 1480, 850, 0.55]]),
  ]},
  {air: 0.05, parts: [
    fence({near: [80, 1000], far: [600, 740], h: [180, 30], n: 8}), grass({y0: 900, y1: 1084, n: 2600, size: [32, 76], path: TRAIL}),
    flowers({y0: 880, y1: 1060, n: 70, kinds: ['bell', 'daisy'], path: TRAIL}),
  ]},
]};

// ---------- the bicycle (cycle.ts) in three kinds of shot ----------
const GIRL: CycleOpts['rider'] = {shirt: '#f4f1e8', trousers: '#34466e', hair: '#33232a', longHair: true, scarf: '#c8453c', bag: '#8a5a3c'};
// 1. a side-on ride with the camera travelling along: pan is what the bike covers, so it stays in frame
const SIDE: CycleOpts = {route: [[-400, 985], [420, 985], [3000, 985], [6200, 985]], start: 5, speed: [[0, 3.4], [3, 4.2], [5, 4.2]], coast: [[3.6, 4.6]], rider: GIRL, rough: 0.005};
SCENES.cycle_side = {sec: 6, hor: 690, sun: {x: 420, y: 190}, mood: 'golden_hour', gusts: [[1.5, 0.6], [4, 0.8]], camera: {pan: 4050, zoom: [1, 1]}, layers: [
  {air: 1, raw: true, parts: [sky()]},
  {air: 0.95, parts: [mountains({seed: 12, height: 260, n: 9, par: 0.03}), hills({rise: 30, seed: 4, col: '#83a79c', par: 0.06})]},
  {air: 0.6, parts: [treeline({ids: ['linden', 'oak', 'pine', 'gold'], y: 696, par: 0.14, step: 60, scale: [0.2, 0.34]})]},
  {air: 0.3, parts: [ground(), grass({y0: 690, y1: 900, n: 9000, size: [5, 30]}), trees([['oak', 2, 900, 800, 0.8, 1.8], ['birch', 1, 1650, 790, 0.75], ['linden', 3, 2500, 800, 0.8], ['gold', 2, 3300, 795, 0.8], ['poplar', 1, 3700, 790, 0.85]])]},
  {air: 0.06, parts: [dirtLane(930, 1030), cycle(SIDE)]},
  {air: 0.02, parts: [grass({y0: 1032, y1: 1090, n: 3600, size: [44, 74], seed: 25}), drift({of: 'gold', n: 26})]},
]};
// 2. riding away along the village road
const AWAY: CycleOpts = {route: [[760, 1070], [930, 905], [1000, 800], [985, 752], [1030, 702]], start: 0.5, speed: 3.2, rider: {shirt: '#e9edf2', trousers: '#4a4d58', hair: '#2a2326', bag: '#b5523e'}, color: '#b23a3a'};
SCENES.cycle_away = {sec: 7, hor: 700, mood: 'day', gusts: [[2, 0.7]], camera: {zoom: [1, 1.06], focus: [1000, 760]}, layers: villageRoad().flatMap((L, i): Layer[] => i === 4 ? [{air: 0.12, parts: [cycle(AWAY)]}, L] : [L])};
// 3. parked under the cherry tree by the lake; the same with night in the mood prop
const PARKED: CycleOpts = {route: [[800, 1000]], heading: 8, color: '#4fa3a5'};
SCENES.cycle_lake = {sec: 8, hor: 660, sun: {x: 1280, y: 470}, mood: 'sunset', gusts: [[3, 0.4]], camera: {zoom: [1.02, 1.12], focus: [760, 860]}, layers: lake().map((L, i) => i === 4 ? {...L, parts: [...L.parts.slice(0, 4), cycle(PARKED), ...L.parts.slice(4)]} : L)};
// 4. riding home at night with the lamp on, toward us
const HOME: CycleOpts = {route: [[985, 785], [1010, 845], [925, 940], [800, 1050], [700, 1130]], speed: [[0, 3], [6, 2.4]], rider: GIRL, style: 'roadster', color: '#2d3d5c', basket: true};
SCENES.cycle_night = {sec: 7, hor: 700, sun: {x: 1420, y: 170}, mood: 'night', camera: {zoom: [1, 1.05]}, layers: villageRoad().flatMap((L, i): Layer[] => i === 4 ? [{air: 0.1, rim: 1.6, parts: [cycle(HOME)]}, {air: 0, raw: true, parts: [cycleLamp(HOME)]}, L] : [L])};

// ---------- rickshaw, thela and naav (vehicles.ts) ----------
// a river behind a village lane: the place for all three. boats, then things on the lane, go into the two slots
export const riverLane = (onWater: Layer[], onLane: Layer[], season: Season = 'summer', w = 1): Layer[] => [
  {air: 1, raw: true, parts: [sky(), clouds({list: [[420, 70, 1.2, 0.05, 0.9], [1500, 60, 1.9, 0.03, 1.15]]})]},
  {air: 0.95, parts: [mountains({seed: 41, height: 190, n: 7, par: 0.05}), hills({rise: 26, seed: 6, col: '#86a99a', par: 0.08})]},
  {air: 0.6, parts: [ground({y0: 628, y1: 690, season, bump: 3}), treeline({ids: ['linden', 'oak', 'gold', 'teal'], y: 636, scale: [0.12, 0.22], step: 34, par: 0.14})]},
  {air: 0.45, raw: true, parts: [water({y0: 652, y1: 850, calm: 0.95})]},
  ...onWater,
  {air: 0.16, parts: [ground({y0: 806, bump: 10, season, seed: 9}), grass({y0: 806, y1: 905, n: 2400 * w, size: [12, 26], season}), dirtLane(925, 1048), grass({y0: 905, y1: 926, n: 500 * w, size: [20, 26], season, seed: 31})]},
  ...onLane,
  {air: 0.02, parts: [grass({y0: 1050, y1: 1094, n: 1100 * w, size: [38, 62], season, seed: 25})]},
];
const slot = (p: ReturnType<typeof sky>, lamp?: ReturnType<typeof sky>, air = 0.08): Layer[] => [{air, parts: [p]}, ...(lamp ? [{air: 0, raw: true, parts: [lamp]}] : [])];
const RICK: RickshawOpts = {route: [[-700, 985], [400, 985], [3000, 985], [6200, 985]], start: 5.4, speed: [[0, 2.5], [3, 3], [6, 3]], coast: [[4.2, 5]], passenger: true, passenger2: {shirt: '#5d8fc2', trousers: '#39404f', hair: '#241d22', shoes: '#4a3a34'}};
SCENES.rickshaw_ride = {sec: 6, hor: 620, sun: {x: 420, y: 170}, mood: 'golden_hour', gusts: [[2, 0.6]], camera: {pan: 2700, zoom: [1, 1]}, layers: riverLane(slot(naav({route: [[1500, 742], [700, 742]], speed: 1, start: 1}), undefined, 0.35), slot(rickshaw(RICK), rickshawLamp(RICK)), 'summer', 2.2)};
const CART: ThelaOpts = {route: [[-200, 990], [700, 990], [2600, 990]], start: 1.6, speed: 0.95};
SCENES.thela_morning = {sec: 7, hor: 620, sun: {x: 1010, y: 150}, mood: 'day', gusts: [[2, 0.6], [5, 0.5]], camera: {pan: 560, zoom: [1, 1]}, layers: riverLane(slot(naav({route: [[1300, 730]], heading: 12, lantern: false}), undefined, 0.35), slot(thela(CART), thelaLamp(CART)), 'spring', 1.3)};
const BOAT: NaavOpts = {route: [[260, 850], [1000, 835], [1800, 800]], start: 1.2, speed: 1.15, passenger: true};
SCENES.naav_river = {sec: 8, hor: 660, sun: {x: 1280, y: 440}, mood: 'sunset', gusts: [[3, 0.4]], camera: {pan: 60, zoom: [1, 1.05]}, layers: lake('linden', 'summer').flatMap((L, i): Layer[] => i === 3 ? [{...L, parts: [water({y0: 666, y1: 975, calm: 0.9})]}, {air: 0.2, parts: [naav(BOAT)]}, {air: 0, raw: true, parts: [naavLamp(BOAT)]}] : i === 4 ? [{air: 0.04, parts: [ground({y0: 958, bump: 14, season: 'summer', seed: 5}), grass({y0: 955, y1: 1090, n: 2400, size: [24, 70], seed: 24}), flowers({y0: 985, y1: 1070, n: 60, size: [8, 15]}), drift({of: 'linden', n: 16})]}] : [L])};
// evening at the ghat road: all of them together, lamps lit
const CART2: ThelaOpts = {route: [[1440, 960]], heading: 4, seed: 9}, RICK2: RickshawOpts = {route: [[-300, 1012], [700, 1012], [2400, 1012]], start: -2.2, speed: [[0, 2.5], [5, 2.2]], passenger: true}, BOAT2: NaavOpts = {route: [[1500, 752], [900, 745], [200, 740]], start: 0.5, speed: 1};
SCENES.ghat_evening = {sec: 8, hor: 620, sun: {x: 1180, y: 190}, mood: 'night', camera: {zoom: [1, 1.04]}, layers: riverLane(slot(naav(BOAT2), naavLamp(BOAT2), 0.3), [...slot(thela(CART2), thelaLamp(CART2), 0.1), ...slot(rickshaw(RICK2), rickshawLamp(RICK2), 0.07)])};

// ---------- rain (rain.ts): a village road by the river in a real monsoon, seen from its near edge ----------
// onLane: the vehicles' layers (base row 955 to 970). of: the same parts again, for their reflection in the wet road
export const rainLane = (onWater: Layer[], onLane: Layer[], of: Reflected, w = 1, puddles = 4): Layer[] => [
  {air: 1, raw: true, parts: [sky(), clouds({list: [[420, 70, 1.2, 0.05, 0.9], [1500, 60, 1.9, 0.03, 1.15]]})]},
  {air: 0.95, parts: [mountains({seed: 41, height: 190, n: 7, par: 0.05}), hills({rise: 26, seed: 6, col: '#86a99a', par: 0.08})]},
  {air: 0.6, parts: [ground({y0: 628, y1: 690, bump: 3}), treeline({ids: ['linden', 'oak', 'gold', 'teal'], y: 636, scale: [0.12, 0.22], step: 34, par: 0.14})]},
  {air: 0.45, raw: true, parts: [rainWater({y0: 652, y1: 840})]},
  ...onWater,
  {air: 0.16, parts: [ground({y0: 796, bump: 10, seed: 9}), grass({y0: 796, y1: 880, n: 2300 * w, size: [12, 25]}), dirtLane(898, 1090, {col: '#8f7c64'}), grass({y0: 880, y1: 900, n: 520 * w, size: [20, 27], seed: 31}), splashes({y0: 815, y1: 895, n: 130})]},
  {air: 0.1, raw: true, parts: [wetRoad({y0: 898, y1: 1090, puddles, of, sheen: 0.42})]},
  ...onLane,
  {air: 0, blur: 3, cap: 0, parts: [grass({y0: 1078, y1: 1120, n: 240 * w, size: [60, 120], par: 1.4, seed: 25, clumps: 7 * w})]},
];
const WET: RickshawOpts = {route: [[-700, 962], [400, 962], [3000, 962], [6200, 962]], start: 5.6, speed: [[0, 2.2], [3, 2.6], [7, 2.6]], coast: [[4.2, 5.2]], passenger: true, hoodUp: true};
SCENES.rain_rickshaw = {sec: 7, hor: 620, rain3d: true, mood: 'downpour', gusts: [[2.4, 0.5]], camera: {pan: 3950, zoom: [1, 1]}, layers: rainLane(slot(naav({route: [[1500, 738], [700, 738]], speed: 0.8, start: 1}), undefined, 0.2), slot(rickshaw(WET), rickshawLamp(WET)), [[rickshaw(WET), 962]], 2.8)};
const RBOAT: NaavOpts = {route: [[300, 850], [1000, 838], [1800, 806]], start: 1, speed: 1.05, passenger: true};
SCENES.rain_naav = {sec: 7, hor: 660, rain3d: true, mood: {base: 'downpour', fog: 0.7}, gusts: [[2.5, 0.5]], camera: {pan: 60, zoom: [1, 1.06]}, layers: lake('linden', 'summer').flatMap((L, i): Layer[] => i === 3 ? [{air: 0.5, raw: true, parts: [rainWater({y0: 666, y1: 945})]}, ...slot(naav(RBOAT), naavLamp(RBOAT), 0.12)] : i === 4 ? [{...L, parts: [...L.parts.slice(0, -1), splashes({y0: 930, y1: 1075, n: 120})]}] : i === 5 ? [] : [L])};
const RCART: ThelaOpts = {route: [[1010, 965]], heading: 4, seed: 9, lantern: true};
// wet dusk: lamps on (stars > 0 lights them)
const DUSK: SceneSpec['mood'] = {base: 'downpour', skyTop: [20, 28, 52], skyMid: [40, 54, 84], skyHor: [84, 100, 126], hazeCol: [66, 84, 112], dark: 0.86, exposure: 0.72, stars: 0.8, moon: 0, rain: 0.85, wind: 0.35, vignette: 1.25};
SCENES.rain_thela = {sec: 8, hor: 620, rain3d: true, mood: DUSK, gusts: [[3, 0.35]], camera: {zoom: [1, 1.14], focus: [1010, 960]}, layers: rainLane([], slot(thela(RCART), thelaLamp(RCART)), [[thela(RCART), 965], [thelaLamp(RCART), 965]], 1)};
// a garden in the rain: the props of the rain scenes
const LAMPS: [number, number, number][] = [[560, 900, 1]];
SCENES.rain_garden = {sec: 6, hor: 660, rain3d: true, mood: {base: 'downpour', dark: 0.72}, gusts: [[2, 0.5]], camera: {pan: 60, zoom: [1, 1.05]}, layers: lake('linden', 'summer').flatMap((L, i): Layer[] => i === 3 ? [{air: 0.5, raw: true, parts: [rainWater({y0: 666, y1: 900})]}] : i === 4 ? [
  {air: 0.12, parts: [ground({y0: 850, bump: 20, seed: 5}), boulders([[760, 905, 1], [880, 920, 0.6]]), stoneLantern(LAMPS), hydrangeas([[300, 935, 0.9], [1480, 925, 0.9], [1640, 945, 1]]), grass({y0: 872, y1: 930, n: 1300, size: [14, 32]}), splashes({y0: 870, y1: 960, n: 120})]},
  {air: 0, raw: true, parts: [lanternFlame(LAMPS)]},
  {air: 0.05, parts: [grass({y0: 930, y1: 1084, n: 2400, size: [32, 72], seed: 24}), splashes({y0: 940, y1: 1080, n: 90})]}] : i === 5 ? [] : [L])};
