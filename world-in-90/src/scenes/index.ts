import { GlobeFocus } from "./GlobeFocus";
import { RegionMap } from "./RegionMap";
import { AtmosphereTimeline } from "./AtmosphereTimeline";
import { StatBars } from "./StatBars";
import { FleetSea } from "./FleetSea";
/** Scene library: new episodes pick components by name in episode.json */
export const SCENES: Record<string, React.FC<{ props: any }>> = { GlobeFocus, RegionMap, AtmosphereTimeline, StatBars, FleetSea };
