import { useState } from 'react';
import { describe, forMe, useLive } from '../lib/live';
import { askNotify, notifyPermission } from '../lib/notify';
import { fmtShort } from '@site/lib/site';
import type { Activity } from '../lib/backend';
import { personLabel } from '../lib/auth';
import { key } from '@site/lib/event';

export function ConnBar() {
  const { backend, ready, error } = useLive(); const [perm, setPerm] = useState(notifyPermission());
  return (<div className="connbar">
    <span className={'dot ' + (error ? 'bad' : ready ? 'ok' : 'wait')} />
    {error ? `Connection problem: ${error}` : !ready ? 'Connecting…' : backend?.mode === 'cloud' ? 'Live' : 'Rehearsal mode (this browser only)'}
    {perm === 'default' && <button className="link" onClick={async () => setPerm(await askNotify())}>Turn on alerts</button>}
    {perm === 'denied' && <span className="muted"> · alerts blocked in browser settings</span>}
  </div>);
}

export function Inbox({ limit = 6 }: { limit?: number }) {
  const { live, s } = useLive();
  const msgs = live.feed.filter(a => forMe(a, s)).slice(0, limit);
  if (!msgs.length) return null;
  return (<div className="card inbox"><h3>Messages</h3>{msgs.map(m => <div key={m.id} className="msg"><b>{personLabel(m.actor, m.actorName)}</b> <small>{fmtShort(m.et)}</small><p>{m.text}</p></div>)}</div>);
}

export function Feed({ items, onUndo, limit = 40 }: { items: Activity[]; onUndo?: (a: Activity) => void; limit?: number }) {
  return (<ul className="feed">{items.slice(0, limit).map(a => <li key={a.id} className={'k-' + a.kind + (a.kind === 'HELLO' ? ' quiet' : '')}>
    <small>{fmtShort(a.et)}</small><span>{a.kind === 'MESSAGE' ? <>✉ {personLabel(a.actor, a.actorName)} → {a.to?.replace(/^(role|user):/, '')}: {a.text}</> : describe(a)}</span>
    <em>{a.kind === 'MESSAGE' ? '' : a.kind === 'HELLO' ? a.actor : personLabel(a.actor, a.actorName)}</em>{onUndo && a.kind !== 'MESSAGE' && a.kind !== 'HELLO' && <button className="link" onClick={() => onUndo(a)}>undo</button>}
  </li>)}</ul>);
}

export function Sheet({ title, onClose, children }: { title: string; onClose: () => void; children: React.ReactNode }) {
  return (<div className="sheetbg" onClick={onClose}><div className="sheet" onClick={e => e.stopPropagation()} role="dialog" aria-label={title}>
    <div className="sheethead"><h3>{title}</h3><button className="link" onClick={onClose} aria-label="Close">✕</button></div>{children}</div></div>);
}

/** "What's your name?" — asked on first sign-in, and again when the name in the top bar is tapped. */
export function NamePrompt({ card, roleLabel, initial = '', onSave, onClose }: { card: string; roleLabel: string; initial?: string; onSave: (name: string) => void; onClose?: () => void }) {
  const [v, setV] = useState(initial); const ok = v.trim().length >= 2;
  const save = (e: React.FormEvent) => { e.preventDefault(); if (ok) onSave(v.trim().replace(/\s+/g, ' ').slice(0, 40)); };
  return (<div className="sheetbg" onClick={onClose}><form className="sheet nameprompt" onSubmit={save} onClick={e => e.stopPropagation()} role="dialog" aria-label="Your name">
    <div className="sheethead"><h3>What’s your name?</h3>{onClose && <button type="button" className="link" onClick={onClose} aria-label="Close">✕</button>}</div>
    <p className="muted">So control can see who’s doing what. You’re signed in as {roleLabel} (this phone shows as <b>{card}</b>).</p>
    <input autoFocus value={v} onChange={e => setV(e.target.value)} placeholder="First and last name" autoComplete="name" autoCapitalize="words" maxLength={40} aria-label="Your name" />
    <button className="btn primary big" type="submit" disabled={!ok}>{initial ? 'Save' : 'Continue'}</button>
  </form></div>);
}

/** Header envelope: messages for me (to everyone, my role or me), with an unread count, for anyone who missed the pop-up. */
const readKey = (name: string) => key('msgRead.') + name;
const getRead = (name: string) => { try { return localStorage.getItem(readKey(name)) ?? ''; } catch { return ''; } };
export function MsgButton() {
  const { live, s } = useLive(); const [open, setOpen] = useState(false); const [read, setRead] = useState(() => getRead(s.name));
  const msgs = live.feed.filter(a => forMe(a, s));   // newest first
  const unread = msgs.filter(m => m.at > read).length;
  const show = () => { setOpen(true); const top = msgs[0]?.at ?? ''; if (top > read) { setRead(top); try { localStorage.setItem(readKey(s.name), top); } catch { /* private mode */ } } };
  return (<>
    <button className={'msgbtn' + (unread ? ' unread' : '')} onClick={show} aria-label={unread ? `Messages, ${unread} new` : 'Messages'} title="Messages">
      <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2" fill="none" stroke="currentColor" strokeWidth="2" /><path d="M3 6.5l9 6.5 9-6.5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" /></svg>
      {unread > 0 && <b className="msgcount">{unread > 9 ? '9+' : unread}</b>}
    </button>
    {open && <Sheet title="Messages" onClose={() => setOpen(false)}>
      {msgs.length ? <div className="inbox">{msgs.map(m => <div key={m.id} className={'msg' + (m.at > read ? ' new' : '')}><b>{personLabel(m.actor, m.actorName)}</b> <small>{fmtShort(m.et)}{m.to && m.to !== 'all' ? ` · to ${m.to.replace(/^(role|user):/, '')}` : ''}</small><p>{m.text}</p></div>)}</div>
        : <p className="muted">No messages yet. Messages from Control show up here, and pop up on screen when they arrive.</p>}
    </Sheet>}
  </>);
}
