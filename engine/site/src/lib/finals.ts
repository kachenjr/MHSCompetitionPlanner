// Finals (Jarrett, Nov 7, from the CompetitionSuite finals logistical schedule, posted after prelims awards): the top ten's
// check-in, warm-up and performance times. Each finalist becomes its own band entry, "<School> (finals)", so the band guides
// app keeps the finals walk apart from the prelims one (a guide's taps and assignment are per band name). Finals warm-up
// areas are assigned again (A, B, C in turn), so the walk lines from prelims are only reused when the area is the same.
import { BANDS, EXTRA_BANDS, type Band } from './site';

/** from prelims awards (4:30 PM) the guides' band list is the finalists */
export const FINALS_FROM = 390;
const t = (s: string) => { const m = s.match(/(\d+):(\d+)\s*([AP])M/i)!; const h = (+m[1] % 12) + (m[3].toUpperCase() === 'P' ? 12 : 0); return (h - 10) * 60 + +m[2]; };
//            school                  check in   walk to WU  warm-up    area  walk to stadium  water      at gate    perform
const ROWS: [string, string, string, string, string, string, string, string, string][] = [
  ['Simon Kenton', '4:50 PM', '5:45 PM', '5:50 PM', 'A', '6:35 PM', '6:40 PM', '6:50 PM', '7:00 PM'],
  ['Monrovia', '5:05 PM', '6:00 PM', '6:05 PM', 'B', '6:50 PM', '6:55 PM', '7:05 PM', '7:15 PM'],
  ['Mason County', '5:20 PM', '6:15 PM', '6:20 PM', 'C', '7:05 PM', '7:10 PM', '7:20 PM', '7:30 PM'],
  ['Colerain', '5:35 PM', '6:30 PM', '6:35 PM', 'A', '7:20 PM', '7:25 PM', '7:35 PM', '7:45 PM'],
  ['Batesville', '5:50 PM', '6:45 PM', '6:50 PM', 'B', '7:35 PM', '7:40 PM', '7:50 PM', '8:00 PM'],
  ['Finneytown', '6:20 PM', '7:15 PM', '7:20 PM', 'C', '8:05 PM', '8:10 PM', '8:20 PM', '8:30 PM'],
  ['Martha Layne Collins', '6:35 PM', '7:30 PM', '7:35 PM', 'A', '8:20 PM', '8:25 PM', '8:35 PM', '8:45 PM'],
  ['Hart County', '6:50 PM', '7:45 PM', '7:50 PM', 'B', '8:35 PM', '8:40 PM', '8:50 PM', '9:00 PM'],
  ['Highlands', '7:05 PM', '8:00 PM', '8:05 PM', 'C', '8:50 PM', '8:55 PM', '9:05 PM', '9:15 PM'],
  ['Taylor', '7:20 PM', '8:15 PM', '8:20 PM', 'A', '9:05 PM', '9:10 PM', '9:20 PM', '9:30 PM'],
];
export const FINALS_AWARDS = t('9:45 PM');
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
