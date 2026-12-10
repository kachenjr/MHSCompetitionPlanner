import { type ClientSchema, a, defineData } from '@aws-amplify/backend';
import { tokenAuth } from '../functions/token-auth/resource';

/**
 * Two tables:
 *  Activity      — append-only event log (check-ins, bay/truck status, guide assignments, band moves, messages).
 *                  Every open screen subscribes to new Activity and rebuilds the live state from the log.
 *  GuidePosition — one row per band guide with the latest GPS fix (updated in place, every ~15 s while sharing).
 *  LotStatus     — public snapshot of Lot B for the General information page: one row per lane (id = lane, status open|filling|full)
 *                  plus id 'lot' (status full|open). Written by signed-in cards next to the LANE / LOT_FULL Activity; readable with
 *                  the public API key (read only), so spectators see it without signing in.
 * Every signed-in token (control / staff / guide) can read and write; screens are role-specific in the app.
 */
const schema = a.schema({
  Activity: a
    .model({
      kind: a.string().required(),   // CHECKIN | BAY_LEFT | BAY_ISSUE | BAY_CLEAR | TRUCK_GONE | TRUCK_BACK | GUIDE_ASSIGN | BAND_MOVE | MESSAGE | UNDO | HELLO
                                     // | POST (text = gate) | CHECKOUT (school left site) | LANE (bay = lane, text = status) | LOT_FULL (text = full|open)
      band: a.string(),
      bay: a.string(),
      truck: a.string(),
      to: a.string(),                // MESSAGE target: all | role:staff | role:guide | role:control | user:<name>
      text: a.string(),
      data: a.string(),              // JSON string for anything extra
      actor: a.string().required(),  // the card's label (Parking 3, Guide 7)
      actorName: a.string(),         // the name the person typed on first sign-in
      actorRole: a.string().required(),
      at: a.datetime().required(),
    })
    .authorization((allow) => [allow.custom()]),
  GuidePosition: a
    .model({
      id: a.id().required(),         // the guide's name
      band: a.string(),
      lat: a.float(),
      lon: a.float(),
      acc: a.float(),
      at: a.datetime(),
    })
    .authorization((allow) => [allow.custom()]),
  LotStatus: a
    .model({
      id: a.id().required(),         // lane id ("4", "HC") or "lot"
      status: a.string().required(),
      by: a.string(),
      at: a.datetime().required(),
    })
    .authorization((allow) => [allow.custom(), allow.publicApiKey().to(['read'])]),
});

export type Schema = ClientSchema<typeof schema>;

export const data = defineData({
  schema,
  authorizationModes: {
    defaultAuthorizationMode: 'lambda',
    lambdaAuthorizationMode: { function: tokenAuth, timeToLiveInSeconds: 300 },
    apiKeyAuthorizationMode: { expiresInDays: 365 },   // public, read-only: LotStatus only
  },
});
