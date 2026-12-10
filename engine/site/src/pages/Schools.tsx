import { useState } from 'react';
import { BANDS, fmtT, slug } from '../lib/site';
import { PageHead, Sponsor } from '../components/Brand';

export default function Schools() {
  const [q, setQ] = useState('');
  const list = [...BANDS].sort((a, b) => a.name.localeCompare(b.name)).filter(b => b.name.toLowerCase().includes(q.toLowerCase()));
  return (<section>
    <PageHead back={{ href: '#/', label: 'Home' }} eyebrow="Visiting schools" title="Pick your school">
      <p>Each school’s page is its director packet: schedule, truck and bus routes, and how the band moves through the day, with a PDF to download.</p>
    </PageHead>
    <Sponsor />
    <input className="search" placeholder="Search schools" value={q} onChange={e => setQ(e.target.value)} autoFocus aria-label="Search schools" />
    <ul className="schools">
      {list.map(b => <li key={b.name}><a href={`#/school/${slug(b.name)}`}><b>{b.name}</b><span>Class {b.cls}{b.host ? ' (Exhibition) · host band' : ''}</span><em>{fmtT(b.perform)}</em></a></li>)}
    </ul>
  </section>);
}
