import { defineFunction } from '@aws-amplify/backend';

export const tokenAuth = defineFunction({
  name: 'token-auth',
  entry: './handler.ts',
  timeoutSeconds: 5,
});
