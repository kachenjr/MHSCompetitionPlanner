import { dismiss, useToasts } from '../lib/notify';

export function Toasts() {
  const t = useToasts();
  return (<div className="toasts" aria-live="polite">
    {t.map(x => <div key={x.id} className={'toast ' + (x.tone || 'info')} onClick={() => dismiss(x.id)} role="status"><b>{x.title}</b>{x.body && <span>{x.body}</span>}</div>)}
  </div>);
}
