// Finals (AA, Nov 7): the top ten's check-in, warm-up and performance times come from the event (events/<id>/app/finals.ts, typed
// from the CompetitionSuite finals logistical schedule). Each finalist becomes its own band entry, "<School> (finals)", so the band guides
// app keeps the finals walk apart from the prelims one (a guide's taps and assignment are per band name). Finals warm-up
// areas are assigned again (A, B, C in turn), so the walk lines from prelims are only reused when the area is the same.
import { BANDS, EXTRA_BANDS, type Band } from './site';
import { FINALS_AWARDS_AT, FINALS_FROM as FROM, FINALS_ROWS as ROWS } from '@event/app/finals';

/** from then on the guides' band list is the finalists (never, for an event without finals) */
export const FINALS_FROM = ROWS.length ? FROM : Infinity;
const t = (s: string) => { const m = s.match(/(\d+):(\d+)\s*([AP])M/i)!; const h = (+m[1] % 12) + (m[3].toUpperCase() === 'P' ? 12 : 0); return (h - 10) * 60 + +m[2]; };
export const FINALS_AWARDS = t(FINALS_AWARDS_AT);
export const FINALS: Band[] = ROWS.flatMap(([name, ci, walk, wu, area, stad, water, gate, perf]) => {
  const b = BANDS.find(x => x.name === name); if (!b) return [];
  const same = area === b.wu;
  return [{ ...b, name: `${name} (finals)`, logo: b.logo === undefined ? name.toLowerCase().replace(/[^a-z0-9]+/g, '_') : b.logo,
    checkin: t(ci), wu: area as Band['wu'], wustart: t(wu), perform: t(perf),
    walkToWU: same ? b.walkToWU : null, walkToField: same ? b.walkToField : null,
    timeline: [
      { key: 'checkin', t: t(ci), label: 'Check in by' },
      { key: 'leave_for_wu', t: t(walk), label: `Leave trucks for Warm-up ${area}` },
      { key: 'wu_start', t: t(wu), label: `Warm-up ${area} starts` },
      { key: 'leave_for_field', t: t(stad), label: 'Warm-up ends: walk to the stadium' },
      { key: 'water', t: t(water), label: 'Water' },
      { key: 'at_gate', t: t(gate), label: 'At the gate' },
      { key: 'perform', t: t(perf), label: 'Perform (finals)' },
      { key: 'back_to_trucks', t: t(perf) + 10, label: 'Off the field' },
      { key: 'awards', t: FINALS_AWARDS, label: 'Finals awards' },
    ] }];
});
EXTRA_BANDS.push(...FINALS);
