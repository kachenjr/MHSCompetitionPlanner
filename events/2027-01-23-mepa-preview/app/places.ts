// This event's parking posts, directions, volunteer parking, exhibitions and job notices. The school's options are in
// school/school.ts (FIELD_POSTS and fieldDirections are the fall field-show layout; see AA's places.ts). © 2026 Short Guy Studios.
import type { Band, Exhibition, Post, Pt } from '@site/lib/site';
import { VOL_PARKING_SPOTS } from '@school/school';

/** parking app posts (none until the parking plan exists) */
export const POSTS: Post[] = [];
/** truck and bus directions for a school's packet (none until the parking plan exists) */
export const directions = (_b: Band, _gates: Record<string, Pt[]>) => ({ truck: '', bus: '', drop: '', truckGate: '' });
/** volunteer parking: one of the school's spots (to confirm for this event) */
export const VOL_PARKING = VOL_PARKING_SPOTS.greenhouse;
export const EXHIBITIONS: Exhibition[] = [];
/** a notice at the top of a job's page, by job id */
export const NOTICE: Record<string, string> = {
  'bus-trailer-parking': 'Draft: this follows the site map (buses in at Gate C, out by Gate D, buses that stay in Lot A). Meg’s notes have buses and trailers in Lot C and the baseball fields instead: to settle with Meg.',
};
/** who volunteers ask for when they aren't sure what to do */
export const ASK_FOR = 'Jarrett';
/** parking posts for the jobs that have one: job id -> POSTS id */
export const JOB_POST: Record<string, string> = {};
