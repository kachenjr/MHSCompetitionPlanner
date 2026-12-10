// AA Championships: parking posts, directions, volunteer parking, exhibitions and job notices. Mostly the school's field-show
// defaults (school/school.ts); what was AA's own is here. © 2026 Short Guy Studios.
import type { Exhibition } from '@site/lib/site';
import { FIELD_POSTS, VOL_PARKING_SPOTS, fieldDirections } from '@school/school';

export const POSTS = FIELD_POSTS;
export const directions = fieldDirections;
/** Volunteer parking (Jarrett, Nov 3): the Greenhouse church, directly across Belvo from Gate C (the Invitational used Calvary Baptist) */
export const VOL_PARKING = VOL_PARKING_SPOTS.greenhouse;
/** Exhibition slots between classes: none at AA (Nov 2); the Invitational had two */
export const EXHIBITIONS: Exhibition[] = [];
/** A notice at the top of a job (Jarrett, Nov 3): finals guides must be adults, because Miamisburg's band performs in Mason during finals */
export const NOTICE: Record<string, string> = { 'band-guide': 'Adults needed for the finals guide shifts (5:15 PM and later): our band students are performing in Mason during that time.' };
/** who volunteers ask for when they aren't sure what to do */
export const ASK_FOR = 'Jarrett or Jason';

/** Parking posts for the jobs that have one (the parking app opens at that post); ids are job ids in volunteer_roles.py, posts are POSTS ids */
export const JOB_POST: Record<string, string> = { 'gate-a': 'Gate A', 'gate-a-truck': 'Gate A', 'gate-b1': 'Gate B', 'gate-b2': 'Spectator lot', crossing: 'Student crossing',
  'gate-c': 'Gate C', 'gate-c-truck': 'Gate C', 'gate-d': 'Gate D', 'gate-d2': 'Gate D', 'gate-e': 'Gate E', 'parking-lead': 'Truck lots', shuttle: 'Shuttle',
  'director-checkin-ab': 'Check-in A/B', 'director-checkin-c': 'Check-in C' };
