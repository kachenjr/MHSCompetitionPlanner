// Volunteer self check-in (QR at volunteer check-in -> #/hello): first name + job, check out at the end. The phone keeps its own
// record (localStorage) so the job page can show "Checked in as Sue · Check out"; Control sees everyone from the activity log.
import { useEffect, useState } from 'react';
import { getSession, setRole, setSession, type Role } from './auth';
import { roleById } from '@site/lib/volunteers';
import { getBackend, type Kind } from './backend';

const KEY = 'invitational.vol';
export interface VolRec { name: string; job: string; at: string; out?: string }
export function getVol(): VolRec | null { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { return null; } }
function setVol(v: VolRec | null) {
  try { if (v) localStorage.setItem(KEY, JSON.stringify(v)); else localStorage.removeItem(KEY); } catch { /* private mode */ }
  try { dispatchEvent(new Event('invitational-vol')); } catch { /* not in a browser */ }
}
export function useVol() {
  const [v, setV] = useState(getVol());
  useEffect(() => { const f = () => setV(getVol()); addEventListener('invitational-vol', f); return () => removeEventListener('invitational-vol', f); }, []);
  return v;
}
async function write(kind: Kind, job: string, name: string) {
  const s = getSession(); if (!s) throw new Error('Scan the QR code at volunteer check-in first.');
  const b = await getBackend(s); await b.add({ kind, text: job, actorName: name });
}
export async function volCheckIn(name: string, job: string) {
  const s = getSession(); if (s) setSession({ ...s, display: name });
  await write('VOL_IN', job, name); setVol({ name, job, at: new Date().toISOString() });
}
export async function volChangeJob(job: string) { const v = getVol(); if (!v) return; await write('VOL_JOB', job, v.name); setVol({ ...v, job }); }
export async function volCheckOut() { const v = getVol(); if (!v) return; await write('VOL_OUT', v.job, v.name); setVol({ ...v, out: new Date().toISOString() }); }
/** The crew code word this phone signed in with (to show the check-in QR on the volunteer check-in job page) */
export const crewWord = () => { const s = getSession(); return s?.token.startsWith('crew:') ? s.token.split(':')[1] : null; };
/** Which screens a job gets: parking jobs and the director check-in tables use the parking app, band guides the guide screen. */
export const roleForJob = (job: string): Role => job.startsWith('director-checkin') || roleById(job)?.group === 'parking' ? 'staff' : job === 'band-guide' ? 'guide' : 'crew';

/** Parking posts for the jobs that have one (the parking app opens at that post) */
export const JOB_POST: Record<string, string> = { 'gate-a': 'Gate A', 'gate-a-truck': 'Gate A', 'gate-b1': 'Gate B', 'gate-b2': 'Spectator lot', crossing: 'Student crossing',
  'gate-c': 'Gate C', 'gate-c-truck': 'Gate C', 'gate-d': 'Gate D', 'gate-d2': 'Gate D', 'gate-e': 'Gate E', 'parking-lead': 'Truck lots', shuttle: 'Shuttle',
  'director-checkin-ab': 'Check-in A/B', 'director-checkin-c': 'Check-in C' };
/** the parking app's post for a job; plain "Parking crew" (post not known yet) can pick Roaming in the app */
export const postForJob = (job: string) => JOB_POST[job] ?? (job === 'parking' ? 'Roaming' : undefined);
/** After check-in: parking and director check-in phones go to the parking app (post set), guides to the guide screen, everyone else to the job page */
// Control (VALHALLA) filling in for a job keeps its Control sign-in and opens the job's screen the same way (Nov 6, Jarrett).
export async function landAfterCheckIn(job: string) {
  setRole(roleForJob(job)); const s = getSession(); const r = s?.role === 'control' ? roleForJob(job) : s?.role;
  if (s && r === 'staff') { const post = JOB_POST[job]; if (post) { try { const b = await getBackend(s); await b.add({ kind: 'POST', text: post, data: { job } }); } catch { /* picks it on the screen */ } } return '#/staff'; }
  if (r === 'guide' && job === 'band-guide') return '#/guide';
  if (job === 'setup-crew') return '#/setup';
  return `#/crew/${job}`;
}
/** Control's way into a job (Nov 6): check in for one, or change to another if already checked in */
export const workJobHref = (v = getVol()) => v && !v.out ? '#/hello/change' : '#/hello';
