// Lambda authorizer with a mocked Parameter Store. Run from site/: npx tsx scripts/authtest.mts
import { SSMClient } from '@aws-sdk/client-ssm';
const H = 3600_000, now = Date.now();
let value = JSON.stringify({ control: 'VALHALLA', day: ['DOWNBEAT', 'old word'], dayFrom: new Date(now - H).toISOString(), dayTo: new Date(now + H).toISOString() });
let fail = false; let calls = 0;
(SSMClient.prototype as any).send = async () => { calls++; if (fail) throw new Error('ssm down'); return { Parameter: { Value: value } }; };
const mod: any = await import(new URL('../amplify/functions/token-auth/handler.ts', import.meta.url).href);
const run = async (t: string) => (await mod.handler({ authorizationToken: t }, {} as any, () => {})).isAuthorized;
const cases: [string, boolean][] = [['crew:DOWNBEAT', true], ['crew:down beat', true], ['crew:OLDWORD', true], ['control:VALHALLA', true],
  ['control:DOWNBEAT', false], ['crew:VALHALLA', false], ['staff:DOWNBEAT', false], ['DOWNBEAT', false], ['crew:', false], ['', false]];
for (const [t, want] of cases) console.log((await run(t)) === want ? 'OK  ' : 'FAIL', JSON.stringify(t), want);
console.log('ssm calls (cached):', calls);
const c = await mod.codes();
console.log(!mod.allowed(c, 'crew', 'DOWNBEAT', now - 2 * H) ? 'OK   day code refused before dayFrom' : 'FAIL before window');
console.log(!mod.allowed(c, 'crew', 'DOWNBEAT', now + 2 * H) ? 'OK   day code refused after dayTo' : 'FAIL after window');
console.log(mod.allowed(c, 'control', 'VALHALLA', now + 99 * H) ? 'OK   control works any time' : 'FAIL control');
fail = true; console.log((await run('crew:DOWNBEAT')) ? 'OK   ssm down keeps last good list' : 'FAIL ssm down');
