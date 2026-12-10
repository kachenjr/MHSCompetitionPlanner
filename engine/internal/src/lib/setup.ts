// Setup / teardown checklist: the logic. The tasks, days and times are the event's (events/<id>/app/setupTasks.ts); the page, the
// Control card and the activity feed all read them through here. Times are minutes after 10:00 AM on the event day (the night
// before is below -600: 6:00 PM the day before = -960). © 2026 Short Guy Studios.
import type { Pt } from '@site/lib/site';
import type { Live } from './live';
import * as E from '@event/app/setupTasks';

export type TaskKind = 'table' | 'sign' | 'cone' | 'other';
export type Phase = 'setup' | 'teardown';
export interface SetupTask {
  id: string; kind: TaskKind; title: string; qty: string; from: string; where: string; by?: number; note?: string; at?: Pt;
  back: string;     // teardown: where it goes back to
  photo?: string;   // a sign's photo ('signs/<name>.jpg' in the event's public/); without one the page draws the sign
  only?: Phase;     // a task for just one list (AA, Nov 6: the barricades come down at teardown only)
}
export type Day = { id: 'fri' | 'sat'; title: string; sub: string };

export const TASKS: SetupTask[] = E.TASKS;
export const DAYS: Day[] = E.DAYS;
export const TASK_KINDS: { id: TaskKind; title: string }[] = E.TASK_KINDS;
/** before this the checklist is a practice run: taps stay on the phone (Jarrett, Nov 4) */
export const PRACTICE_UNTIL: number = E.PRACTICE_UNTIL;
/** after this the teardown list opens by default */
export const TEARDOWN_FROM: number = E.TEARDOWN_FROM;
export const SETUP_WHEN: string = E.SETUP_WHEN, TEARDOWN_WHEN: string = E.TEARDOWN_WHEN;
export const NIGHT_BEFORE_STEPS: string[] = E.NIGHT_BEFORE_STEPS;
export const SETUP_PREVIEW: string = E.SETUP_PREVIEW;

/** a task's day: the night before or the morning of */
export const dayOf = (t: SetupTask) => (t.by ?? 0) < -600 ? 'fri' : 'sat';
/** the tasks on one list: everything, except a task meant only for the other one */
export const tasksFor = (phase: Phase) => TASKS.filter(t => !t.only || t.only === phase);
export const taskById = (id: string) => TASKS.find(t => t.id === id);
export const taskState = (L: Live, phase: Phase, id: string) => L.tasks[`${phase}:${id}`];
export function progress(L: Live, phase: Phase) {
  const ts = tasksFor(phase); const st = ts.map(t => taskState(L, phase, t.id)); return { done: st.filter(x => x?.state === 'done').length, on: st.filter(x => x?.state === 'on').length, total: ts.length };
}
