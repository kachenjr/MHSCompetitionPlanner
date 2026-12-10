import { createRoot } from 'react-dom/client';
import App from './App';
import { INTERNAL_URL } from './lib/edition';
import '@fontsource/bebas-neue/400.css';
import '@fontsource/anton/400.css';
import './styles.css';

// Sign-in (?t=) and crew (?crew=) links that point at the public site: send them to the internal site with the same code.
if (/[?&](t|crew)=/.test(location.search)) location.replace(INTERNAL_URL + location.search + location.hash);
else createRoot(document.getElementById('root')!).render(<App />);
