/**
 * Shared events-storage configuration for teamfightmanager2.org.
 *
 * This module is the single gate between the site's code and its event
 * store. It declares which D1 binding POST /api/_site/events (and any
 * server-only writer the Worker adds later) may touch:
 *
 * - EVENTS_DB_BINDING must match wrangler.jsonc ("DB"). The deploy agent
 *   resolves the all-zero placeholder database_id to the real database
 *   named EVENTS_DB_NAME in the owner's account (creating it if missing).
 * - The binding is referenced only through this declared name.
 *   FORBIDDEN_EVENT_BINDINGS (BILLING_DB), any preview database and any
 *   other site's database are never event targets, and all unrelated
 *   bindings in the deployment are left untouched.
 * - If the deployment has no such binding, resolveEventsD1 returns null and
 *   callers fail closed (answer without storing) instead of writing to an
 *   unauthorized store; activating events storage then requires a
 *   separately authorized event target.
 *
 * It also holds the one shared reporting helper (recordSiteEvent) that
 * writes rows into shipsite_events: exactly one additive insert per event
 * that actually happened, with id "<prefix>_<16 lowercase hex>" and
 * occurred_at taken from the server clock. No deletion, no cleanup, no
 * trigger: a 90-day purge requires its own explicit owner authorization
 * and is never a side effect of an insert.
 */

/** D1 binding name in wrangler.jsonc ("DB" -> teamfightmanager2-events). */
export const EVENTS_DB_BINDING = 'DB';

/** D1 database backing the binding; the name the deploy agent ensures. */
export const EVENTS_DB_NAME = 'teamfightmanager2-events';

/** Bindings that must never be used for events, whatever the deployment has. */
export const FORBIDDEN_EVENT_BINDINGS = ['BILLING_DB'] as const;

/** The plan's key events for this tool site; page_view first. */
export const KEY_EVENT_NAMES = [
  'page_view',
  'task_start',
  'task_complete',
  'export',
  'cta_click',
] as const;

/** Valid browser event name (measurement contract). */
export const EVENT_NAME_RE = /^[a-z][a-z0-9_]{1,39}$/;

/** Valid session visit id: 16 lowercase hex characters. */
export const SID_RE = /^[0-9a-f]{16}$/;

/**
 * Server-only funnel names. Only the Worker's own checkout/payment code may
 * write these, with "evs_" ids. The public route refuses them with 400 and
 * stores nothing: a browser can send anything, and a payment the page
 * reported is no payment.
 */
export const SERVER_ONLY_EVENT_NAMES = [
  'checkout_started',
  'checkout_completed',
  'checkout_error',
  'checkout_expired',
  'payment_failed',
  'purchase',
  'refund',
  'paid_task',
] as const;

export const EVENT_ID_PREFIX_BROWSER = 'evt';
export const EVENT_ID_PREFIX_SERVER = 'evs';

/** Minimal structural D1 types, so no external type package is needed. */
export interface D1PreparedStatementLike {
  bind(...values: unknown[]): { run(): Promise<unknown> };
}

export interface D1DatabaseLike {
  prepare(query: string): D1PreparedStatementLike;
}

function looksLikeD1(value: unknown): value is D1DatabaseLike {
  return (
    typeof value === 'object' &&
    value !== null &&
    typeof (value as { prepare?: unknown }).prepare === 'function'
  );
}

/**
 * Resolve the site's own event D1 binding exactly as declared above. Only
 * the declared binding name is a candidate: FORBIDDEN_EVENT_BINDINGS
 * (BILLING_DB), preview databases and unrelated bindings are excluded by
 * construction because they are never read. Returns null when the declared
 * binding is absent; callers must fail closed.
 */
export function resolveEventsD1(env: Record<string, unknown>): D1DatabaseLike | null {
  const candidate = env[EVENTS_DB_BINDING];
  return looksLikeD1(candidate) ? candidate : null;
}

/** "<prefix>_" + 16 lowercase hex characters, from 8 random bytes. */
export function generateEventId(prefix: string): string {
  const bytes = new Uint8Array(8);
  crypto.getRandomValues(bytes);
  let hex = '';
  for (const byte of bytes) hex += byte.toString(16).padStart(2, '0');
  return prefix + '_' + hex;
}

export interface SiteEventInput {
  name: string;
  path: string;
  props: Record<string, unknown>;
  /** Visit id in session mode after consent; empty in aggregate mode. */
  sid?: string;
}

/**
 * The one shared reporting helper for shipsite_events. page_view and each
 * key funnel event are recorded once per occurrence, at the moment the
 * route (or a server-only Worker writer) actually receives them; nothing is
 * synthesized on page load. The insert is strictly additive.
 */
export async function recordSiteEvent(
  d1: D1DatabaseLike,
  event: SiteEventInput,
  options: { idPrefix?: string } = {}
): Promise<{ id: string; occurredAt: string }> {
  const id = generateEventId(options.idPrefix ?? EVENT_ID_PREFIX_BROWSER);
  const occurredAt = new Date().toISOString(); // the Worker's ISO time
  await d1
    .prepare(
      'INSERT INTO shipsite_events (id, name, path, props, occurred_at, sid) ' +
        'VALUES (?, ?, ?, ?, ?, ?)'
    )
    .bind(
      id,
      event.name,
      event.path,
      JSON.stringify(event.props ?? {}),
      occurredAt,
      event.sid ?? ''
    )
    .run();
  return { id, occurredAt };
}
