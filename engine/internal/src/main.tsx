import { createRoot } from 'react-dom/client';
import App from './App';
import { consumeUrlCode, ROLE_HOME } from './lib/auth';
import { consumeCrewCode } from './lib/crew';
import { getVol } from './lib/vol';
import '@fontsource/bebas-neue/400.css';
import '@fontsource/anton/400.css';
import '@site/styles.css';

consumeCrewCode();   // ?crew=CODE: the shared volunteer link
// Sign-in link: ?t=CODEWORD -> check it with the server, remember it, and go straight to that crew's screen
const hadCode = /[?&]t=/.test(location.search);
consumeUrlCode().then(s => {
  // The one volunteer QR sign (day code) starts with the welcome: name, kind of job, job; it then opens the right screen.
  // Control and phones already checked in go straight to their screen (a crew job page phone gets "welcome back").
  const v = getVol(); const welcome = s && s.role !== 'control' && (!v || v.out);
  if (s && (!location.hash || location.hash === '#/' || location.hash === '#/signin')) location.hash = welcome ? '#/hello' : ROLE_HOME[s.role];
  else if (hadCode && !s) location.hash = '#/signin';
});
createRoot(document.getElementById('root')!).render(<App />);
