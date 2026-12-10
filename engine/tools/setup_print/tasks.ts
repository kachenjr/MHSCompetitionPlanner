// the setup list as JSON for make.py (Nov 6)
import { DAYS, TASK_KINDS, dayOf, tasksFor } from '../../internal/src/data/setupTasks';
console.log(JSON.stringify({ tasks: tasksFor('setup').map(t => ({ ...t, day: dayOf(t) })), days: DAYS, kinds: TASK_KINDS }));
