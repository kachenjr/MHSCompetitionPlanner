// Volunteer roles, shifts, locations and per-role timelines (built by pkg/build_volunteers.py from the parking plan).
import raw from '../data/volunteers.json';
import type { Pt } from './site';

export interface Where { name: string; pts: Pt[] }
export interface Role {
  id: string; group: string; title: string; count: string; recruit: boolean; dayof: boolean;
  pitch: string; duties: string[]; gear: string; app?: string | null; watch?: boolean; full?: boolean;   // full: the job is filled (shown, no Sign up)
    // watch: trucks, buses, cars or bands pass this post (show the simulation)
 
  shifts: [number, number, string][]; where: Where[]; events: [number, string][];
}
export interface VolData { sug: string; contacts: [string, string][]; mostNeeded: string[]; groups: { id: string; title: string; blurb: string }[]; roles: Role[] }
export const VOL = raw as unknown as VolData;
export const roleById = (id: string) => VOL.roles.find(r => r.id === id);
/** Jarrett, Nov 3: finals guides must be adults, because Miamisburg's own band students are performing in Mason during finals. */
export const NOTICE: Record<string, string> = { 'band-guide': 'Adults needed for the finals guide shifts (5:15 PM and later): our band students are performing in Mason during that time.' };
