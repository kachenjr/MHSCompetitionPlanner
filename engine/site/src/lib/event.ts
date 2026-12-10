// The event this build is for: names, date, venue and links in one place (Nov 2: the AA Championships; the next event edits this file).
// Times of day come from site.json (pkg/build_site_data.py); this file is only the words around them. © 2026 Short Guy Studios.
export const EVENT = {
  name: 'MSBA Class AA Championships',
  short: 'AA Championships',
  brandTop: 'MSBA', brandSub: 'Class AA Championships',
  date: 'Saturday, November 7, 2026', dateShort: 'Nov 7, 2026',
  venue: 'Miamisburg High School', address: '1860 Belvo Rd, Miamisburg, OH 45342',
  bands: 'Twenty-six bands in prelims, the top ten back for finals under the lights',
  /** CompetitionSuite spectator schedule (Jarrett, Nov 3) */
  schedule: 'https://schedules.competitionsuite.com/9532b473-4fe0-4fa3-a294-8a12dbbb6633_standard.htm',
  /** SignUpGenius link for volunteers; null hides the sign-up buttons and open-spot counts until it exists (Jarrett, Nov 2). */
  signup: 'https://www.signupgenius.com/go/9040E49A5A72EA0FE3-65502538-2026#/' as string | null,   // the AA sign-up (Jarrett, Nov 6)
  sponsor: true,   // Kettering Health
  /** prelims awards, finals, finals awards: minutes after 10:00, as in site.json */
  prelimsAwards: 390, finalsStart: 540, finalsAwards: 705,
  /** the rows between and after the bands on the CompetitionSuite schedule (Nov 3), minutes after 10:00 */
  scheduleRows: [{ t: 90, label: 'Lunch break' }, { t: 240, label: 'Break' }, { t: 390, label: 'Prelims awards', bold: true }, { t: 405, label: 'Finals directors meetings' },
    { t: 540, label: 'Finals: first performance (top ten)', bold: true }, { t: 705, label: 'Finals awards', bold: true }] as { t: number; label: string; bold?: boolean }[],
};
