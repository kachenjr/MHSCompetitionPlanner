// Setup / teardown checklist for this event: one person per task, and the same list runs in reverse for teardown. The page, the
// Control card and the job page read it through engine/internal/src/lib/setup.ts. Times are minutes after 10:00 AM on the event
// day (8:00 AM = -120; 6:00 PM the night before = -960). `at` = map dot in site feet. Example tasks: AA's list
// (events/2026-11-07-aa-championships/app/setupTasks.ts). © 2026 Short Guy Studios.
import type { Day, SetupTask, TaskKind } from '@internal/lib/setup';

/** setup the night before starts here (6:00 PM); delete the 'fri' day below if everything goes out the morning of */
export const FRI_START = -960;
/** before this the checklist is a practice run: taps stay on the phone */
export const PRACTICE_UNTIL = FRI_START - 60;
export const DAYS: Day[] = [
  { id: 'fri', title: 'The night before', sub: 'To be planned.' },
  { id: 'sat', title: 'The morning of', sub: 'To be planned.' }];
export const SETUP_WHEN = 'The night before, then the morning of', TEARDOWN_WHEN = 'After awards';
export const NIGHT_BEFORE_STEPS: string[] = ['Open the setup checklist and pick a task that isn’t taken. Each task says where to get it and where it goes.'];
export const SETUP_PREVIEW = 'The whole list, so you can see it ahead of time. On the day, pick one in the checklist and tap “I’m on it” so nobody doubles up.';
export const TASK_KINDS: { id: TaskKind; title: string }[] = [
  { id: 'table', title: 'Tables' }, { id: 'sign', title: 'Signs' }, { id: 'cone', title: 'Cones and barricades' }, { id: 'other', title: 'Everything else' }];
export const TASKS: SetupTask[] = [];
/** after this the teardown list opens by default (minutes after 10:00: 600 = 8:00 PM) */
export const TEARDOWN_FROM = 600;
