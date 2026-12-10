// AA finals (Jarrett, Nov 7, from the CompetitionSuite finals logistical schedule, posted after prelims awards): the top ten's
// check-in, warm-up and performance times, typed in at 5:42 PM. The engine turns each row into a "<School> (finals)" band entry
// (engine/site/src/lib/finals.ts). An event without finals exports FINALS_ROWS = []. © 2026 Short Guy Studios.

/** from prelims awards (4:30 PM, minutes after 10:00) the guides' band list is the finalists */
export const FINALS_FROM = 390;
export const FINALS_AWARDS_AT = '9:45 PM';
//            school                  check in   walk to WU  warm-up    area  walk to stadium  water      at gate    perform
export const FINALS_ROWS: [string, string, string, string, string, string, string, string, string][] = [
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
