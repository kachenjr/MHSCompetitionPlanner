import { defineBackend } from '@aws-amplify/backend';
import { Stack } from 'aws-cdk-lib';
import { StringParameter } from 'aws-cdk-lib/aws-ssm';
import { data } from './data/resource';
import { tokenAuth } from './functions/token-auth/resource';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

/** Event-day backend: one AppSync API (Amplify Data) guarded by a role-code check (Lambda authorizer). No user pools. */
const backend = defineBackend({ data, tokenAuth });

// Codes: the Control word, and the volunteer day codes, each with its own window (see functions/token-auth/handler.ts). They live
// only in AWS Parameter Store, under the name in events/<id>/event.json "backend.codesParam" (one per event: two events' backends in
// one AWS account can't share a name). The first value below has NO words at all, so nothing signs in until you set the words in the
// console (Systems Manager -> Parameter Store -> that name). A word that was ever in git counts as public, so none is here (AA's
// lesson: its event word was never set and the seed word stayed live). A deploy keeps your console value unless the text below
// changes, so never edit it once an event's backend is deployed.
const EV = JSON.parse(readFileSync(fileURLToPath(new URL('../../current-event/event.json', import.meta.url)), 'utf8'));
const fn = backend.tokenAuth.resources.lambda;
const codes = new StringParameter(Stack.of(fn), 'Codes', {
  parameterName: EV.backend.codesParam,
  description: `${EV.short} codes (JSON): {"control": "...", "days": [{"word": "...", "from": "<ISO time>", "to": "<ISO time>"}]}`,
  stringValue: JSON.stringify({ control: [], days: [], note: 'No words yet: set them here (see engine/site/amplify/functions/token-auth/handler.ts)' }),
});
codes.grantRead(fn);
backend.tokenAuth.addEnvironment('CODES_PARAM', codes.parameterName);
