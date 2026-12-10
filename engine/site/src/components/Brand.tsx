/** Show-theme pieces: the event's art on the dark stage, the two-color wave, and the page header band. The art, mark and colors
 *  are the event's (event.json "brand" and "theme"); AA's came from its shirt art. © 2026 Short Guy Studios. */
import type { ReactNode } from 'react';
import { EVENT } from '../lib/event';
import { SPONSOR } from '@school/school';

const BASE = './';   // vite base is './' and routes are hash-only, so relative asset URLs always resolve
const B = EVENT.brand ?? {};
export const ART = B.art ? BASE + B.art : null;
export const ART_SM = B.artSmall ? BASE + B.artSmall : ART;
export const M_LOGO = BASE + (B.mark ?? 'icon.svg');   // the event's mark (header, footer)

/** The event art (transparent background, meant to sit on the dark stage); until an event has art, its name as a title card. */
export function ShowArt({ className = '' }: { className?: string }) {
  if (!ART) return <div className={'showart titlecard ' + className}><b>{EVENT.brandTop}</b><span>{EVENT.brandSub}</span></div>;
  const [w, h] = B.artSize ?? [1200, 1018];
  return <img className={'showart ' + className} src={ART} srcSet={ART_SM && ART_SM !== ART ? `${ART_SM} 600w, ${ART} 1200w` : undefined} sizes="(max-width: 640px) 92vw, 560px"
    width={w} height={h} alt={`${EVENT.name} ${EVENT.date}`} decoding="async" />;
}

/** Red-and-gold wave bars (the shirt's red and gold inks). Deterministic, so it never jitters between renders. */
export function Wave({ bars = 96, className = '' }: { bars?: number; className?: string }) {
  const h = (i: number) => {
    const x = i / (bars - 1);
    const env = 0.25 + 0.75 * Math.pow(Math.sin(Math.PI * x), 1.6);              // swell in the middle
    const ripple = 0.55 + 0.45 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.43)); // uneven bars
    return Math.max(0.08, env * ripple);
  };
  const w = 4, gap = 2, H = 40, W = bars * (w + gap);
  // red at the edges, gold through the middle
  return (<svg className={'wave ' + className} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" aria-hidden>
    {Array.from({ length: bars }, (_, i) => { const bh = h(i) * H; const mid = Math.abs(i / (bars - 1) - 0.5) < 0.17;
      return <rect key={i} x={i * (w + gap)} y={(H - bh) / 2} width={w} height={bh} rx={1.5} fill={mid ? 'var(--teal)' : 'var(--purple)'} />; })}
  </svg>);
}

/** Dark star-field band at the top of a public page. */
export function PageHead({ eyebrow, title, back, children }: { eyebrow?: string; title: ReactNode; back?: { href: string; label: string }; children?: ReactNode }) {
  return (<div className="pagehead">
    {back && <a href={back.href} className="back">← {back.label}</a>}
    {eyebrow && <p className="eyebrow">{eyebrow}</p>}
    <h1>{title}</h1>
    {children}
  </div>);
}

/** The copyright line (Jarrett, Oct 29): small, on every page. */
export const COPYRIGHT = '© 2026 Short Guy Studios. All rights reserved.';
export function Copyright() { return <p className="copyright">{COPYRIGHT}</p>; }

/** Site footer: the event mark and the event line. */
export function SiteFooter() {
  return (<footer className="sitefoot">
    <Wave bars={64} />
    <div><img src={M_LOGO} width={28} height={28} alt="" /><span>{EVENT.name} · {EVENT.date} · {EVENT.venue}</span></div>
    <Copyright />
  </footer>);
}

/** Small icons for the home page choices, drawn in the shirt's colors. */
export function FlagIcon() {
  return (<svg viewBox="0 0 64 64" width="56" height="56" aria-hidden>
    <line x1="14" y1="6" x2="22" y2="60" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
    <path d="M16 10c10-4 18 6 30 1 4-1.5 8 0 10 3-4 1-6 4-5 8-10 6-19-4-31 3z" fill="var(--purple)" />
    <path d="M44 18l6-1-3 5z" fill="#fff" opacity=".85" />
  </svg>);
}
export function StarIcon() {
  return (<svg viewBox="0 0 64 64" width="56" height="56" aria-hidden>
    <path d="M32 4l8.2 18.6 20.3 2-15.3 13.5 4.5 19.9L32 47.7 14.3 58l4.5-19.9L3.5 24.6l20.3-2z" fill="var(--teal)" stroke="currentColor" strokeWidth="3" strokeLinejoin="round" />
    <circle cx="32" cy="23" r="2.8" fill="#000" /><path d="M32 30.5v11" stroke="#000" strokeWidth="4.5" strokeLinecap="round" />
  </svg>);
}

/** The sponsor (school/school.ts; shown when event.json "sponsor" is true). On the home page, General information, the visiting
 *  schools list, school pages and Made finals?. Nov 5 (Jarrett): the logo links to the sponsor, with a tap-to-call number under it. */
export function Sponsor() {
  if (!EVENT.sponsor) return null;
  const S = SPONSOR;
  return (<div className="sponsor">
    <a className="sponsorlink" href={S.url} target="_blank" rel="noopener" aria-label={`${S.line} (opens ${new URL(S.url).hostname})`}>
      <img src={BASE + S.logo} width={S.logoSize[0]} height={S.logoSize[1]} alt={S.name} />
      <span>{S.line}</span>
    </a>
    <a className="sponsortel" href={`tel:${S.tel}`}>{S.telLabel} <b>{S.telShow}</b></a>
  </div>);
}
