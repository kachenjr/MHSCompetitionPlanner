import { defineBackend } from '@aws-amplify/backend';
import { Stack } from 'aws-cdk-lib';
import { StringParameter } from 'aws-cdk-lib/aws-ssm';
import { data } from './data/resource';
import { tokenAuth } from './functions/token-auth/resource';

/** Event-day backend: one AppSync API (Amplify Data) guarded by a role-code check (Lambda authorizer). No user pools. */
const backend = defineBackend({ data, tokenAuth });

// Codes (Oct 29): the Control word, and ONE day code for every volunteer that only works from dayFrom to dayTo (the day before
// through event day). These are only the FIRST values: change them in the AWS console (Systems Manager -> Parameter Store ->
// /aa-championships/codes). A deploy keeps your console value unless the text below changes, so leave it alone after that.
// The parameter name is per event: two events' backends in one AWS account can't share a name.
const fn = backend.tokenAuth.resources.lambda;
const codes = new StringParameter(Stack.of(fn), 'Codes', {
  parameterName: '/aa-championships/codes',
  description: 'AA Championships codes (JSON): control word, the one volunteer day code, and when the day code works (dayFrom..dayTo).',
  stringValue: JSON.stringify({ control: 'VALHALLA', day: 'DOWNBEAT', dayFrom: '2026-11-06T00:00:00-05:00', dayTo: '2026-11-08T02:00:00-05:00' }),
});
codes.grantRead(fn);
backend.tokenAuth.addEnvironment('CODES_PARAM', codes.parameterName);
