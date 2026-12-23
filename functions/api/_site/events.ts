/**
 * POST /api/_site/events — Pages Function for teamfightmanager2.org.
 *
 * The live route previously answered 405 because static assets have no POST
 * handler. This Pages Function answers it: it accepts the measurement kit's
 * single {name, path, props, sid} payload (sid empty in aggregate mode),
 * validates it, and stores exactly one row in shipsite_events through the
 * site's own D1 binding declared in ./events-storage-config ("DB" ->
 * teamfightmanager2-events; never BILLING_DB, never a preview database or
 * another site's database; unrelated bindings are untouched).
 *
 * - id: "evt_" + 16 lowercase hex characters, generated here.
 * - occurred_at: this Worker's ISO time; browser-supplied times are ignored.
 * - Requests carrying Shipsite's x-shipsite-probe or x-shipsite-qa-visit
 *   header are stored with props.probe = 1, so checks are never counted as
 *   visitor traffic.
 * - Server-only payment funnel names (checkout_started, purchase, ...) are
 *   refused with 400 and stored nowhere: only the Worker's checkout and
 *   payment webhook code writes those, with "evs_" ids.
 *
 * Strictly additive storage: no deletion, no cleanup, no trigger. A 90-day
 * purge needs its own explicit owner authorization and is never a side
 * effect of an insert.
 */
import {
  EVENTS_DB_NAME,
  EVENT_ID_PREFIX_BROWSER,
  EVENT_NAME_RE,
  SERVER_ONLY_EVENT_NAMES,
  SID_RE,
  recordSiteEvent,
  resolveEventsD1,
} from './events-storage-config';

const SERVER_ONLY_EVENTS = new Set<string>(SERVER_ONLY_EVENT_NAMES);

const MAX_PROPS_KEYS = 16;
const MAX_PROP_VALUE_CHARS = 120;
const MAX_PATH_CHARS = 512;
const PROP_KEY_RE = /^[a-z][a-z0-9_]{0,39}$/;

interface RequestContext {
  request: Request;
  env: Record<string, unknown>;
}

function json(data: unknown, status: number): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8' },
  });
}

/** Page path only: no query string, bounded length. */
function sanitizePath(value: unknown): string | null {
  if (typeof value !== 'string') return null;
  let path = value.trim();
  const queryStart = path.indexOf('?');
  if (queryStart !== -1) path = path.slice(0, queryStart);
  if (!path.startsWith('/') || path.length > MAX_PATH_CHARS) return null;
  return path;
}

/**
 * Keep only a few short scalar props (site_version_id, moment, offer_id,
 * ms, retry, probe, ...). Nested objects and anything longer are dropped:
 * props stay short values, never what the visitor typed or uploaded.
 */
function sanitizeProps(value: unknown): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    return {};
  }
  const props: Record<string, unknown> = {};
  for (const [key, raw] of Object.entries(value as Record<string, unknown>)) {
    if (!PROP_KEY_RE.test(key) || Object.keys(props).length >= MAX_PROPS_KEYS) {
      continue;
    }
    if (typeof raw === 'number' && Number.isFinite(raw)) {
      props[key] = raw;
    } else if (typeof raw === 'boolean') {
      props[key] = raw;
    } else if (typeof raw === 'string') {
      const text = raw.trim().slice(0, MAX_PROP_VALUE_CHARS);
      if (text) props[key] = text;
    }
  }
  return props;
}

/** Session-mode visit id as the page sent it; anything else stays empty. */
function sanitizeSid(value: unknown): string {
  if (typeof value !== 'string') return '';
  const sid = value.trim();
  return SID_RE.test(sid) ? sid : '';
}

export async function onRequestPost(context: RequestContext): Promise<Response> {
  const d1 = resolveEventsD1(context.env);
  if (!d1) {
    // Fail closed: no authorized event target in this deployment. Never
    // fall through to BILLING_DB, a preview database or another site.
    return json(
      { ok: false, error: 'events_storage_unavailable', database: EVENTS_DB_NAME },
      503
    );
  }

  let body: unknown;
  try {
    body = await context.request.json();
  } catch {
    return json({ ok: false, error: 'invalid_json' }, 400);
  }
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return json({ ok: false, error: 'invalid_payload' }, 400);
  }
  const payload = body as Record<string, unknown>;

  const name = typeof payload.name === 'string' ? payload.name.trim() : '';
  if (!EVENT_NAME_RE.test(name)) {
    return json({ ok: false, error: 'invalid_name' }, 400);
  }
  if (SERVER_ONLY_EVENTS.has(name)) {
    // Refused, nothing stored: payments are recorded by the Worker itself.
    return json({ ok: false, error: 'server_only_event_name' }, 400);
  }

  const path = sanitizePath(payload.path);
  if (!path) {
    return json({ ok: false, error: 'invalid_path' }, 400);
  }

  const props = sanitizeProps(payload.props);
  const headers = context.request.headers;
  if (
    headers.get('x-shipsite-probe') !== null ||
    headers.get('x-shipsite-qa-visit') !== null
  ) {
    props.probe = 1;
  }

  const sid = sanitizeSid(payload.sid);
  // The visit id lives in the sid column only; per-visit identifiers such
  // as attempt_id are never retained in aggregate mode.
  delete props.sid;
  if (!sid) delete props.attempt_id;

  try {
    const { id } = await recordSiteEvent(
      d1,
      { name, path, props, sid },
      { idPrefix: EVENT_ID_PREFIX_BROWSER }
    );
    return json({ ok: true, id }, 200);
  } catch {
    return json({ ok: false, error: 'storage_failed' }, 500);
  }
}
