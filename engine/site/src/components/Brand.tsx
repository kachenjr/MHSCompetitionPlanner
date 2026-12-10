/** Show-theme pieces from the 2026 MSBA Class AA Championships shirt art (Northwest Designs Ink, used with permission): the dark
 *  stage with red and gold fireworks, the red-and-gold wave, and the page header band. © 2026 Short Guy Studios. */
import type { ReactNode } from 'react';
import { EVENT } from '../lib/event';

const BASE = './';   // vite base is './' and routes are hash-only, so relative asset URLs always resolve
export const ART = `${BASE}brand/msba-aa-1200.webp`;
export const ART_SM = `${BASE}brand/msba-aa-600.webp`;
export const M_LOGO = `${BASE}brand/aa-64.png`;   // the MSBA AA mark (header, footer)

/** The shirt art. Transparent background: it is meant to sit on the dark stage. */
export function ShowArt({ className = '' }: { className?: string }) {
  return <img className={'showart ' + className} src={ART} srcSet={`${ART_SM} 600w, ${ART} 1200w`} sizes="(max-width: 640px) 92vw, 560px"
    width={1200} height={1018} alt={`${EVENT.name} ${EVENT.date}`} decoding="async" />;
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

/** Site footer: the AA mark and the event line. */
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

/** Sponsor: Kettering Health Network. On the home page, General information, the visiting schools list, school pages and Made finals?.
 *  Nov 5 (Jarrett): the logo links to Kettering Sports Medicine, with its phone number under the logo (tap to call). */
const SPONSOR_URL = 'https://ketteringhealth.org/services-treatments/orthopedics/sports-medicine/';
export function Sponsor() {
  return (<div className="sponsor">
    <a className="sponsorlink" href={SPONSOR_URL} target="_blank" rel="noopener" aria-label="Supported by Kettering Health Network: Sports Medicine (opens ketteringhealth.org)">
      <img src={`${BASE}brand/kettering-health-logo.svg`} width={200} height={58} alt="Kettering Health" />
      <span>Supported by Kettering Health Network</span>
    </a>
    <a className="sponsortel" href="tel:+19373953920">Kettering Sports Medicine <b>(937) 395-3920</b></a>
  </div>);
}
