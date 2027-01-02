import "jsr:@supabase/functions-js/edge-runtime.d.ts";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS, GET",
  "Content-Type": "application/json",
};

function reply(status: number, body: Record<string, unknown>) {
  return new Response(JSON.stringify(body), { status, headers: cors });
}

async function sha256(value: string): Promise<string> {
  const bytes = new TextEncoder().encode(value);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
  if (req.method === "GET") {
    return reply(200, { ok: true, service: "tradingview-test-bridge", mode: "paper_evidence_only" });
  }
  if (req.method !== "POST") return reply(405, { ok: false, error: "METHOD_NOT_ALLOWED" });

  const expected = Deno.env.get("TRADINGVIEW_WEBHOOK_SECRET");
  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (!expected || expected.length < 24 || !supabaseUrl || !serviceKey) {
    return reply(503, { ok: false, error: "BRIDGE_NOT_CONFIGURED" });
  }

  const contentLength = Number(req.headers.get("content-length") || "0");
  if (contentLength > 16_384) return reply(413, { ok: false, error: "PAYLOAD_TOO_LARGE" });

  let input: Record<string, unknown>;
  try {
    const raw = await req.text();
    if (raw.length > 16_384) return reply(413, { ok: false, error: "PAYLOAD_TOO_LARGE" });
    input = JSON.parse(raw);
  } catch {
    return reply(400, { ok: false, error: "INVALID_JSON" });
  }

  const supplied = typeof input.token === "string" ? input.token : "";
  const a = new TextEncoder().encode(supplied);
  const b = new TextEncoder().encode(expected);
  if (a.length !== b.length || !crypto.subtle.timingSafeEqual) {
    // Deno's WebCrypto does not expose timingSafeEqual; compare a digest instead.
    const [ha, hb] = await Promise.all([sha256(supplied), sha256(expected)]);
    if (ha !== hb) return reply(401, { ok: false, error: "UNAUTHORIZED" });
  } else {
    const [ha, hb] = await Promise.all([sha256(supplied), sha256(expected)]);
    if (ha !== hb) return reply(401, { ok: false, error: "UNAUTHORIZED" });
  }

  const signal = String(input.signal || "").toUpperCase();
  const symbol = String(input.symbol || "").trim().toUpperCase();
  const timeframe = String(input.timeframe || "").trim();
  const barTimeRaw = String(input.bar_time || "");
  const barTime = new Date(barTimeRaw);
  const allowed = new Set(["BUY", "SELL", "NO_TRADE", "TRAP", "SIDEWAYS", "SPIKE_RISK", "EXIT_WARNING"]);
  if (!allowed.has(signal) || !symbol || symbol.length > 40 || !timeframe || timeframe.length > 12 ||
      !barTimeRaw || Number.isNaN(barTime.getTime())) {
    return reply(422, { ok: false, error: "INVALID_SIGNAL_FIELDS" });
  }

  const safePayload = { ...input };
  delete safePayload.token;
  const eventId = String(input.event_id || `${symbol}:${timeframe}:${barTime.toISOString()}:${signal}`).slice(0, 160);
  const canonical = JSON.stringify({ eventId, symbol, timeframe, signal, barTime: barTime.toISOString(), safePayload });
  const eventHash = await sha256(canonical);
  const price = input.price === undefined || input.price === null || input.price === "" ? null : Number(input.price);
  if (price !== null && (!Number.isFinite(price) || price <= 0)) {
    return reply(422, { ok: false, error: "INVALID_PRICE" });
  }

  const row = {
    event_hash: eventHash,
    event_id: eventId,
    source: "tradingview",
    symbol,
    exchange: input.exchange ? String(input.exchange).slice(0, 40) : null,
    timeframe,
    signal,
    bar_time: barTime.toISOString(),
    price,
    payload: safePayload,
    processing_status: "RECEIVED",
  };

  const response = await fetch(`${supabaseUrl}/rest/v1/tradingview_test_events?on_conflict=event_hash`, {
    method: "POST",
    headers: {
      "apikey": serviceKey,
      "Authorization": `Bearer ${serviceKey}`,
      "Content-Type": "application/json",
      "Prefer": "resolution=ignore-duplicates,return=representation",
    },
    body: JSON.stringify(row),
  });
  if (!response.ok) {
    const detail = await response.text();
    console.error("tradingview bridge insert failed", response.status, detail.slice(0, 500));
    return reply(502, { ok: false, error: "STORAGE_WRITE_FAILED" });
  }
  const inserted = await response.json();
  return reply(200, {
    ok: true,
    duplicate: !Array.isArray(inserted) || inserted.length === 0,
    event_id: eventId,
    stored: Array.isArray(inserted) && inserted.length > 0,
    mode: "paper_evidence_only",
  });
});
