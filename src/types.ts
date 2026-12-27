import type { Quaternion, Texture, Vector3 } from 'three';

export type RoomId =
  | 'living'
  | 'dining'
  | 'kitchen'
  | 'hall'
  | 'bed2'
  | 'master'
  | 'bath1'
  | 'bath2'
  | 'balcony'
  | 'entry';

export type DesignId = 'show-unit' | 'walnut-cafe';
export type OutsideMode = 'overview' | 'plan';
export type Mode = OutsideMode | 'card' | 'walk';

export type PlanPoint = [x: number, y: number];
export type PlanPointWithHeight = [x: number, y: number, height: number];
export type PlanArea = [left: number, top: number, right: number, bottom: number];
export type Rgb = [red: number, green: number, blue: number];

export interface Room {
  id: RoomId;
  name: string;
  note: string;
  stand: PlanPoint;
  lookAt: PlanPointWithHeight;
  area: PlanArea;
  marker: PlanPoint;
}

export interface Design {
  name: string;
  folder: string;
  movie?: string;
  rooms?: Partial<Record<RoomId, Partial<Pick<Room, 'note' | 'stand' | 'lookAt' | 'marker'>>>>;
}

export interface Look {
  yaw: number;
  pitch: number;
}

export interface CameraPose {
  position: Vector3;
  rotation: Quaternion;
}

export type MeshGroup = 'fixed' | 'loose';
export type ColliderGroup = MeshGroup | 'wall';
export type Collider = [
  minX: number,
  minY: number,
  maxX: number,
  maxY: number,
  group: ColliderGroup,
];

export type MaterialKind =
  'std' | 'rug' | 'cap' | 'emit' | 'glass' | 'frost' | 'mirror' | 'probe' | 'sheer';

export interface MaterialDefinition {
  color: Rgb;
  rough: number;
  metal: number;
  tex: string | null;
  rep: number;
  nrm: number;
  emit: number;
  kind: MaterialKind;
  op?: number;
  vary?: number;
}

export type DoorId = 'bed2' | 'master' | 'bath1' | 'bath2' | 'balcony';
type Box = [minX: number, minY: number, maxX: number, maxY: number];

/** A door is modelled open. Turning it around its pivot, or sliding it, closes it. */
export interface DoorDefinition {
  name: DoorId;
  open_box: Box;
  closed_box: Box;
  pivot: [x: number, y: number];
  turn: number;
  slide: [x: number, y: number];
}

export type FanId = 'living' | 'master' | 'bed2';

export interface FanDefinition {
  name: FanId;
  centre: [x: number, y: number];
  radius: number;
}

export interface SceneFile {
  mats: Record<string, MaterialDefinition>;
  col: Collider[];
  doors: DoorDefinition[];
  fans: FanDefinition[];
}

export interface LightmapPair {
  day: Texture;
  lamps: Texture;
}
