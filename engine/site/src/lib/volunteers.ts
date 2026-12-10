// Volunteer roles, shifts, locations and per-role timelines (built by pkg/build_volunteers.py into events/<id>/app/volunteers.json).
import raw from '@event/app/volunteers.json';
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
/** a notice at the top of a job's page, by job id (events/<id>/app/places.ts) */
export { NOTICE } from '@event/app/places';
