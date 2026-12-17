// cloudflare-worker/src/worker.js
// Single Cloudflare Worker: Google OIDC + PKCE, D1 __Host-session, Deny-by-Default, HMAC Hash-Chained Audit Log

const GENESIS_HASH = 'GENESIS_EFFISOL_2026';
const OFFICIAL_PAYEE_LABEL = 'EffiSol Energy Solutions (Verify bank/UPI only on official company domain)';
const GOOGLE_JWKS_URL = 'https://www.googleapis.com/oauth2/v3/certs';
const GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token';

const SECURITY_HEADERS = {
    'X-Frame-Options': 'DENY',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
    'Content-Security-Policy': "default-src 'self'; connect-src 'self'; style-src 'self' https://fonts.googleapis.com 'unsafe-inline'; font-src https://fonts.gstatic.com; script-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none';"
};

let jwksCache = null;
let jwksTimerFetchedAt = 0;
let jwksForceFetchedAt = 0;

function isConfigured(val) {
    return typeof val === 'string' && val.trim().length > 0 && !val.startsWith('REPLACE_WITH_');
}

function b64uEncode(bytes) {
    let bin = '';
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function b64uToBytes(b64u) {
    const pad = '='.repeat((4 - (b64u.length % 4)) % 4);
    const b64 = (b64u + pad).replace(/-/g, '+').replace(/_/g, '/');
    const raw = atob(b64);
    const arr = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) arr[i] = raw.charCodeAt(i);
    return arr;
}

function decodeJwtPart(b64u) {
    return JSON.parse(new TextDecoder().decode(b64uToBytes(b64u)));
}

function randomBase64Url(byteLen = 32) {
    const buf = new Uint8Array(byteLen);
    crypto.getRandomValues(buf);
    return b64uEncode(buf);
}

async function sha256Hex(str) {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str));
    return Array.from(new Uint8Array(digest)).map(b => b.toString(16).padStart(2, '0')).join('');
}

async function hmacSign(secret, dataStr) {
    if (!isConfigured(secret)) throw new Error('Missing HMAC secret');
    const key = await crypto.subtle.importKey(
        'raw',
        new TextEncoder().encode(secret),
        { name: 'HMAC', hash: 'SHA-256' },
        false,
        ['sign']
    );
    const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(dataStr));
    return b64uEncode(new Uint8Array(sig));
}

async function hmacVerify(secret, dataStr, sigB64u) {
    const expected = await hmacSign(secret, dataStr);
    if (expected.length !== sigB64u.length) return false;
    let diff = 0;
    for (let i = 0; i < expected.length; i++) diff |= expected.charCodeAt(i) ^ sigB64u.charCodeAt(i);
    return diff === 0;
}

async function computeAuditHash(env, fieldsArray) {
    if (!isConfigured(env.AUDIT_HMAC_SECRET)) throw new Error('Missing AUDIT_HMAC_SECRET');
    const payload = JSON.stringify(fieldsArray);
    const key = await crypto.subtle.importKey(
        'raw',
        new TextEncoder().encode(env.AUDIT_HMAC_SECRET),
        { name: 'HMAC', hash: 'SHA-256' },
        false,
        ['sign']
    );
    const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(payload));
    return Array.from(new Uint8Array(sig)).map(b => b.toString(16).padStart(2, '0')).join('');
}

function parseCookies(cookieHeader) {
    const out = {};
    if (!cookieHeader) return out;
    for (const part of cookieHeader.split(';')) {
        const idx = part.indexOf('=');
        if (idx > 0) {
            const k = part.slice(0, idx).trim();
            const v = part.slice(idx + 1).trim();
            out[k] = v;
        }
    }
    return out;
}

// Strict origin-only returnTo validation (rejects //evil.com, /\evil.com, external URLs)
function sanitizeReturnTo(raw, origin) {
    if (!raw || typeof raw !== 'string') return '/';
    const trimmed = raw.trim();
    if (!trimmed.startsWith('/') || trimmed.startsWith('//') || trimmed.startsWith('/\\') || trimmed.includes('\\')) {
        return '/';
    }
    try {
        const resolved = new URL(trimmed, origin);
        if (resolved.origin !== origin) return '/';
        return resolved.pathname + resolved.search;
    } catch {
        return '/';
    }
}

async function getGoogleJwks(forceRefresh = false) {
    const now = Date.now();
    if (!forceRefresh && jwksCache && now - jwksTimerFetchedAt < 300000) return jwksCache;
    if (forceRefresh && jwksCache && now - jwksForceFetchedAt < 30000) return jwksCache;

    const res = await fetch(GOOGLE_JWKS_URL);
    if (!res.ok) throw new Error('Google JWKS fetch failed');
    const data = await res.json();
    jwksCache = data.keys || [];
    jwksTimerFetchedAt = now;
    if (forceRefresh) jwksForceFetchedAt = now;
    return jwksCache;
}

async function verifyGoogleIdToken(idToken, expectedClientId, expectedNonce) {
    if (!idToken || !isConfigured(expectedClientId)) return null;
    const parts = idToken.split('.');
    if (parts.length !== 3) return null;

    let header, payload;
    try {
        header = decodeJwtPart(parts[0]);
        payload = decodeJwtPart(parts[1]);
    } catch {
        return null;
    }

    if (header.alg !== 'RS256' || !header.kid || header.jku || header.x5u) return null;
    const nowSec = Math.floor(Date.now() / 1000);
    if (typeof payload.exp !== 'number' || payload.exp < nowSec) return null;
    if (!['https://accounts.google.com', 'accounts.google.com'].includes(payload.iss)) return null;
    if (payload.aud !== expectedClientId) return null;
    if (!expectedNonce || payload.nonce !== expectedNonce) return null;
    if (payload.email_verified !== true || !payload.email || !payload.sub) return null;

    let keys = await getGoogleJwks(false);
    let jwk = keys.find(k => k.kid === header.kid);
    if (!jwk) {
        keys = await getGoogleJwks(true);
        jwk = keys.find(k => k.kid === header.kid);
    }
    if (!jwk) return null;

    const key = await crypto.subtle.importKey(
        'jwk',
        jwk,
        { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
        false,
        ['verify']
    );
    const ok = await crypto.subtle.verify(
        'RSASSA-PKCS1-v1_5',
        key,
        b64uToBytes(parts[2]),
        new TextEncoder().encode(`${parts[0]}.${parts[1]}`)
    );
    return ok ? payload : null;
}

function jsonResponse(body, status = 200, extraHeaders = {}) {
    return new Response(JSON.stringify(body), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            'Cache-Control': 'private, no-store',
            ...SECURITY_HEADERS,
            ...extraHeaders
        }
    });
}

function htmlResponse(html, status = 200, extraHeaders = {}) {
    return new Response(html, {
        status,
        headers: {
            'Content-Type': 'text/html; charset=utf-8',
            'Cache-Control': 'private, no-store',
            ...SECURITY_HEADERS,
            ...extraHeaders
        }
    });
}

function isSameOrigin(request) {
    const origin = request.headers.get('Origin');
    if (!origin) return true;
    const url = new URL(request.url);
    return origin === url.origin;
}

function normalizePath(rawPathname) {
    try {
        return decodeURIComponent(rawPathname).replace(/\/+/g, '/').toLowerCase();
    } catch {
        return rawPathname.toLowerCase();
    }
}

function maskName(name) {
    const clean = String(name || '').trim();
    if (!clean) return 'C***';
    return clean.split(/\s+/).map(w => w.length <= 1 ? w : w[0] + '*'.repeat(Math.min(4, w.length - 1))).join(' ');
}

function maskPhone(phone) {
    const digits = String(phone || '').replace(/\D/g, '');
    if (digits.length < 4) return 'Not provided';
    return '*'.repeat(Math.max(4, digits.length - 4)) + digits.slice(-4);
}

async function checkAuthRateLimit(env, ip) {
    const nowSec = Math.floor(Date.now() / 1000);
    const windowSec = 300; // 5 minutes, 30 requests per IP (supports shared mobile carrier IPs)
    const row = await env.DB.prepare('SELECT window_start, count FROM auth_rate_limits WHERE ip = ?').bind(ip).first();
    if (!row || nowSec - row.window_start > windowSec) {
        await env.DB.prepare(
            'INSERT INTO auth_rate_limits (ip, window_start, count) VALUES (?, ?, 1) ON CONFLICT(ip) DO UPDATE SET window_start = ?, count = 1'
        ).bind(ip, nowSec, nowSec).run();
        return true;
    }
    if (row.count >= 30) return false;
    await env.DB.prepare('UPDATE auth_rate_limits SET count = count + 1 WHERE ip = ?').bind(ip).run();
    return true;
}

async function batchWithAudit(env, extraStatements, actorEmail, clientIp, action, detailsObj, risk = 'LOW') {
    for (let attempt = 0; attempt < 35; attempt++) {
        const lastRow = await env.DB.prepare('SELECT row_hash FROM audit_log ORDER BY id DESC LIMIT 1').first();
        const prevHash = lastRow ? lastRow.row_hash : GENESIS_HASH;
        const timestamp = new Date().toISOString();
        const detailsJson = JSON.stringify(detailsObj || {});
        const rowHash = await computeAuditHash(env, [prevHash, timestamp, actorEmail, clientIp, action, detailsJson, risk]);

        const auditStmt = env.DB.prepare(
            'INSERT INTO audit_log (prev_hash, row_hash, timestamp, actor_email, client_ip, action, details_json, risk) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
        ).bind(prevHash, rowHash, timestamp, actorEmail, clientIp, action, detailsJson, risk);

        try {
            return await env.DB.batch([...extraStatements, auditStmt]);
        } catch (err) {
            const msg = String(err && err.message || err);
            if (msg.includes('audit_log.prev_hash') || msg.includes('UNIQUE constraint failed')) {
                await new Promise(r => setTimeout(r, 2 + Math.floor(Math.random() * 12)));
                continue;
            }
            throw err;
        }
    }
    throw new Error('audit chain busy');
}

async function authenticateSession(request, env) {
    if (!isConfigured(env.GOOGLE_CLIENT_ID) || !isConfigured(env.GOOGLE_CLIENT_SECRET) || !isConfigured(env.AUDIT_HMAC_SECRET)) {
        return { error: jsonResponse({ ok: false, error: 'Service Unavailable: Google OAuth or HMAC secret not configured.' }, 503) };
    }

    const cookies = parseCookies(request.headers.get('Cookie'));
    const rawToken = cookies['__Host-session'];
    if (!rawToken || rawToken.length < 32) {
        return { unauthenticated: true };
    }

    const tokenHash = await sha256Hex(rawToken);
    const session = await env.DB.prepare('SELECT * FROM sessions WHERE token_hash = ?').bind(tokenHash).first();
    if (!session) return { unauthenticated: true };

    // Enforce D1 expiry
    if (new Date(session.expires_at).getTime() <= Date.now()) {
        await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(tokenHash).run();
        return { unauthenticated: true };
    }

    const staff = await env.DB.prepare('SELECT * FROM staff WHERE id = ?').bind(session.staff_id).first();
    const clientIp = request.headers.get('CF-Connecting-IP') || '0.0.0.0';

    if (!staff || staff.active !== 1) {
        await env.DB.prepare('DELETE FROM sessions WHERE staff_id = ?').bind(session.staff_id).run();
        return { error: jsonResponse({ ok: false, error: 'Access Revoked or Not Authorized.' }, 403) };
    }

    return { staff, email: staff.email.toLowerCase(), clientIp, tokenHash };
}

function renderLoginPage(errorMsg = '', returnTo = '/') {
    const safeErr = errorMsg ? `<div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);color:#fca5a5;padding:12px;border-radius:8px;margin-bottom:16px;font-size:14px;">${errorMsg.replace(/[<>&"]/g, '')}</div>` : '';
    const href = `/auth/start?returnTo=${encodeURIComponent(returnTo)}`;
    return htmlResponse(`<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EffiSol Portal — Sign In</title>
</head>
<body style="margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0a0e17;color:#f8fafc;font-family:system-ui,-apple-system,sans-serif;padding:24px;">
  <div style="max-width:420px;width:100%;background:#111827;border:1px solid rgba(255,255,255,0.1);border-radius:16px;padding:32px;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,0.6);">
    <div style="display:inline-block;background:rgba(56,189,248,0.12);color:#38bdf8;border:1px solid rgba(56,189,248,0.3);font-size:12px;font-weight:700;padding:4px 12px;border-radius:999px;margin-bottom:16px;">RESTRICTED ACCESS</div>
    <h1 style="margin:0 0 8px;font-size:24px;">EffiSol Proposal Studio</h1>
    <p style="margin:0 0 24px;color:#94a3b8;font-size:14px;line-height:1.5;">Sign in with your approved Google account (2-Step Verification required).</p>
    ${safeErr}
    <a href="${href}" style="display:inline-block;width:100%;box-sizing:border-box;background:linear-gradient(135deg,#38bdf8,#0284c7);color:#fff;text-decoration:none;font-weight:700;padding:14px 20px;border-radius:10px;font-size:15px;">Sign in with Google</a>
    <p style="margin:20px 0 0;color:#64748b;font-size:12px;">Authorized personnel only. All logins and quotes are logged.</p>
  </div>
</body>
</html>`, errorMsg ? 403 : 200);
}

export default {
    async fetch(request, env) {
        const url = new URL(request.url);
        const normPath = normalizePath(url.pathname);
        const clientIp = request.headers.get('CF-Connecting-IP') || '0.0.0.0';

        // 1. Public Quote Verification Endpoint (ONLY public business endpoint, GET only, 128-bit code)
        if (normPath === '/api/verify' && request.method === 'GET') {
            const code = (url.searchParams.get('code') || '').trim().toUpperCase();
            if (!/^[A-F0-9]{32}$/.test(code)) {
                return jsonResponse({ ok: false, error: 'Invalid 128-bit verification code format' }, 400);
            }
            const q = await env.DB.prepare(
                'SELECT quote_no, masked_customer, masked_phone, system_type, capacity_kw, components_summary, net_amount, valid_until, status, created_at FROM quotes WHERE verify_code = ?'
            ).bind(code).first();
            if (!q) return jsonResponse({ ok: false, error: 'Quotation code not found' }, 404);

            let effectiveStatus = q.status;
            if (effectiveStatus === 'approved' && q.valid_until && new Date(q.valid_until).getTime() < Date.now()) {
                effectiveStatus = 'expired';
            }

            return jsonResponse({
                ok: true,
                quote: {
                    quote_no: q.quote_no,
                    status: effectiveStatus,
                    masked_customer: q.masked_customer,
                    masked_phone: q.masked_phone,
                    system_type: q.system_type,
                    capacity_kw: q.capacity_kw,
                    components_summary: q.components_summary,
                    net_amount: q.net_amount,
                    valid_until: q.valid_until,
                    official_payee: OFFICIAL_PAYEE_LABEL,
                    created_at: q.created_at
                }
            });
        }

        // 2. Auth Routes (exact paths only)
        if (normPath === '/login' && request.method === 'GET') {
            if (!isConfigured(env.GOOGLE_CLIENT_ID) || !isConfigured(env.GOOGLE_CLIENT_SECRET) || !isConfigured(env.AUDIT_HMAC_SECRET)) {
                return jsonResponse({ ok: false, error: 'Service Unavailable: Google OAuth or HMAC secret not configured.' }, 503);
            }
            const returnTo = sanitizeReturnTo(url.searchParams.get('returnTo'), url.origin);
            return renderLoginPage('', returnTo);
        }

        if (normPath === '/auth/start' && request.method === 'GET') {
            if (!isConfigured(env.GOOGLE_CLIENT_ID) || !isConfigured(env.GOOGLE_CLIENT_SECRET) || !isConfigured(env.AUDIT_HMAC_SECRET)) {
                return jsonResponse({ ok: false, error: 'Service Unavailable: Auth not configured.' }, 503);
            }
            const allowed = await checkAuthRateLimit(env, clientIp);
            if (!allowed) return jsonResponse({ ok: false, error: 'Too many login attempts. Try again in 5 minutes.' }, 429);

            const returnTo = sanitizeReturnTo(url.searchParams.get('returnTo'), url.origin);
            const state = randomBase64Url(24);
            const nonce = randomBase64Url(24);
            const codeVerifier = randomBase64Url(32);

            const challengeDigest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(codeVerifier));
            const codeChallenge = b64uEncode(new Uint8Array(challengeDigest));

            const oauthPayload = b64uEncode(new TextEncoder().encode(JSON.stringify({
                state,
                nonce,
                codeVerifier,
                returnTo,
                exp: Math.floor(Date.now() / 1000) + 300
            })));
            const oauthSig = await hmacSign(env.AUDIT_HMAC_SECRET, oauthPayload);
            const oauthCookie = `__Host-oauth=${oauthPayload}.${oauthSig}; Secure; HttpOnly; Path=/; SameSite=Lax; Max-Age=300`;

            const googleUrl = new URL('https://accounts.google.com/o/oauth2/v2/auth');
            googleUrl.searchParams.set('client_id', env.GOOGLE_CLIENT_ID);
            googleUrl.searchParams.set('redirect_uri', `${url.origin}/auth/callback`);
            googleUrl.searchParams.set('response_type', 'code');
            googleUrl.searchParams.set('scope', 'openid email profile');
            googleUrl.searchParams.set('state', state);
            googleUrl.searchParams.set('nonce', nonce);
            googleUrl.searchParams.set('code_challenge', codeChallenge);
            googleUrl.searchParams.set('code_challenge_method', 'S256');
            googleUrl.searchParams.set('prompt', 'select_account');

            return new Response(null, {
                status: 302,
                headers: {
                    'Location': googleUrl.toString(),
                    'Set-Cookie': oauthCookie,
                    'Cache-Control': 'private, no-store',
                    ...SECURITY_HEADERS
                }
            });
        }

        if (normPath === '/auth/callback' && request.method === 'GET') {
            if (!isConfigured(env.GOOGLE_CLIENT_ID) || !isConfigured(env.GOOGLE_CLIENT_SECRET) || !isConfigured(env.AUDIT_HMAC_SECRET)) {
                return jsonResponse({ ok: false, error: 'Service Unavailable: Auth not configured.' }, 503);
            }
            const allowed = await checkAuthRateLimit(env, clientIp);
            if (!allowed) return jsonResponse({ ok: false, error: 'Too many login attempts.' }, 429);

            const clearOauthCookie = '__Host-oauth=; Secure; HttpOnly; Path=/; SameSite=Lax; Max-Age=0';
            const code = url.searchParams.get('code');
            const stateParam = url.searchParams.get('state');
            const cookies = parseCookies(request.headers.get('Cookie'));
            const oauthRaw = cookies['__Host-oauth'];

            if (!code || !stateParam || !oauthRaw || !oauthRaw.includes('.')) {
                return renderLoginPage('Invalid or expired login session. Please try again.');
            }

            const [oauthPayload, oauthSig] = oauthRaw.split('.', 2);
            const sigValid = await hmacVerify(env.AUDIT_HMAC_SECRET, oauthPayload, oauthSig);
            if (!sigValid) {
                return htmlResponse('Invalid OAuth state signature.', 403, { 'Set-Cookie': clearOauthCookie });
            }

            let oauthData;
            try {
                oauthData = JSON.parse(new TextDecoder().decode(b64uToBytes(oauthPayload)));
            } catch {
                return htmlResponse('Corrupt OAuth state.', 400, { 'Set-Cookie': clearOauthCookie });
            }

            if (!oauthData.exp || oauthData.exp < Math.floor(Date.now() / 1000) || oauthData.state !== stateParam) {
                return htmlResponse('OAuth state expired or mismatched.', 403, { 'Set-Cookie': clearOauthCookie });
            }

            // Exchange authorization code + PKCE code_verifier for tokens
            const tokenRes = await fetch(GOOGLE_TOKEN_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: new URLSearchParams({
                    code,
                    client_id: env.GOOGLE_CLIENT_ID,
                    client_secret: env.GOOGLE_CLIENT_SECRET,
                    redirect_uri: `${url.origin}/auth/callback`,
                    grant_type: 'authorization_code',
                    code_verifier: oauthData.codeVerifier
                })
            });

            if (!tokenRes.ok) {
                return htmlResponse('Google token exchange failed.', 401, { 'Set-Cookie': clearOauthCookie });
            }
            const tokenJson = await tokenRes.json();
            const claims = await verifyGoogleIdToken(tokenJson.id_token, env.GOOGLE_CLIENT_ID, oauthData.nonce);
            if (!claims) {
                return htmlResponse('Invalid Google ID token.', 401, { 'Set-Cookie': clearOauthCookie });
            }

            const email = String(claims.email).toLowerCase();
            const sub = String(claims.sub);
            const staff = await env.DB.prepare('SELECT * FROM staff WHERE LOWER(email) = ?').bind(email).first();

            if (!staff || staff.active !== 1) {
                try {
                    await batchWithAudit(env, [], email, clientIp, 'LOGIN_DENIED', { reason: 'Not in allowlist or revoked', sub }, 'HIGH');
                } catch {}
                return renderLoginPage(`Access Denied: ${email} is not approved. Contact the Owner.`, '/');
            }

            // Bind google_sub on first login; enforce match on all subsequent logins
            const statements = [];
            if (!staff.google_sub) {
                statements.push(
                    env.DB.prepare('UPDATE staff SET google_sub = ?, updated_at = ? WHERE id = ?')
                        .bind(sub, new Date().toISOString(), staff.id)
                );
            } else if (staff.google_sub !== sub) {
                await batchWithAudit(env, [], email, clientIp, 'LOGIN_SUB_MISMATCH', { expected: staff.google_sub, got: sub }, 'HIGH');
                return renderLoginPage('Security Alert: Google account identity mismatch.', '/');
            }

            // Issue fresh 256-bit session token, store only SHA-256 hash in D1
            const sessionToken = randomBase64Url(32);
            const tokenHash = await sha256Hex(sessionToken);
            const ttlMs = staff.role === 'owner' ? 2 * 3600 * 1000 : 12 * 3600 * 1000;
            const nowIso = new Date().toISOString();
            const expiresIso = new Date(Date.now() + ttlMs).toISOString();

            statements.push(
                env.DB.prepare(
                    'INSERT INTO sessions (token_hash, staff_id, email, role, expires_at, created_at) VALUES (?, ?, ?, ?, ?, ?)'
                ).bind(tokenHash, staff.id, email, staff.role, expiresIso, nowIso)
            );

            await batchWithAudit(env, statements, email, clientIp, 'USER_LOGIN', { role: staff.role, sub }, 'LOW');

            const sessionCookie = `__Host-session=${sessionToken}; Secure; HttpOnly; Path=/; SameSite=Lax; Max-Age=${Math.floor(ttlMs / 1000)}`;
            const headers = new Headers({
                'Location': sanitizeReturnTo(oauthData.returnTo, url.origin),
                'Cache-Control': 'private, no-store',
                ...SECURITY_HEADERS
            });
            headers.append('Set-Cookie', clearOauthCookie);
            headers.append('Set-Cookie', sessionCookie);

            return new Response(null, { status: 302, headers });
        }

        if (normPath === '/auth/logout' && request.method === 'POST') {
            if (!isSameOrigin(request)) {
                return jsonResponse({ ok: false, error: 'Forbidden: Cross-origin logout blocked.' }, 403);
            }
            const cookies = parseCookies(request.headers.get('Cookie'));
            const rawToken = cookies['__Host-session'];
            if (rawToken && env.DB) {
                const tokenHash = await sha256Hex(rawToken);
                await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(tokenHash).run();
            }
            const clearCookie = '__Host-session=; Secure; HttpOnly; Path=/; SameSite=Lax; Max-Age=0';
            return jsonResponse({ ok: true }, 200, { 'Set-Cookie': clearCookie });
        }

        // 3. CSRF origin + Content-Type guard for state-changing API calls
        if (normPath.startsWith('/api/') && ['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method)) {
            if (!isSameOrigin(request)) {
                return jsonResponse({ ok: false, error: 'Forbidden: Cross-origin write blocked.' }, 403);
            }
            if (['POST', 'PUT', 'PATCH'].includes(request.method)) {
                const ct = (request.headers.get('Content-Type') || '').toLowerCase();
                if (!ct.includes('application/json')) {
                    return jsonResponse({ ok: false, error: 'Unsupported Media Type: application/json required.' }, 415);
                }
            }
        }

        // 4. Authenticate session for ALL protected routes (Deny by default!)
        const auth = await authenticateSession(request, env);
        if (auth.error) return auth.error;
        if (auth.unauthenticated) {
            if (normPath.startsWith('/api/')) {
                return jsonResponse({ ok: false, error: 'Unauthorized: Sign in required.' }, 401);
            }
            const accept = request.headers.get('Accept') || '';
            if (accept.includes('text/html') || normPath === '/' || normPath.endsWith('.html') || normPath === '/admin' || normPath === '/admin/') {
                const dest = `/login?returnTo=${encodeURIComponent(url.pathname + url.search)}`;
                return new Response(null, {
                    status: 302,
                    headers: { 'Location': dest, 'Cache-Control': 'private, no-store', ...SECURITY_HEADERS }
                });
            }
            return jsonResponse({ ok: false, error: 'Unauthorized' }, 401);
        }

        // 5. Protect ALL /admin* routes (Owner role required)
        const isAdminRoute = normPath === '/admin' || normPath.startsWith('/admin/') || normPath.startsWith('/admin.') || normPath.startsWith('/api/admin');
        if (isAdminRoute) {
            if (auth.staff.role !== 'owner') {
                return jsonResponse({ ok: false, error: 'Forbidden: Owner role required.' }, 403);
            }

            if (normPath === '/api/admin/dashboard' && request.method === 'GET') {
                const staffRes = await env.DB.prepare('SELECT id, email, google_sub, name, role, discount_cap, active, created_at, updated_at FROM staff ORDER BY created_at DESC').all();
                const quotesRes = await env.DB.prepare('SELECT * FROM quotes ORDER BY id DESC LIMIT 200').all();
                const auditRes = await env.DB.prepare('SELECT * FROM audit_log ORDER BY id DESC LIMIT 200').all();
                return jsonResponse({
                    ok: true,
                    ownerEmail: auth.email,
                    staff: staffRes.results || [],
                    quotations: quotesRes.results || [],
                    auditLogs: auditRes.results || []
                });
            }

            if (normPath === '/api/admin/staff' && request.method === 'POST') {
                const body = await request.json();
                const email = String(body.email || '').trim().toLowerCase();
                const name = String(body.name || '').trim();
                if (!email || !email.includes('@') || !name) {
                    return jsonResponse({ ok: false, error: 'Valid name and email are required.' }, 400);
                }
                const role = ['owner', 'manager', 'rep'].includes(body.role) ? body.role : 'rep';
                const discountCap = role === 'owner' ? 100 : (role === 'manager' ? 15 : 5);
                const active = body.active === 0 ? 0 : 1;
                const now = new Date().toISOString();
                const id = 'staff-' + crypto.randomUUID();

                const stmt = env.DB.prepare(
                    'INSERT INTO staff (id, email, name, role, discount_cap, active, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
                ).bind(id, email, name, role, discountCap, active, now, now);

                await batchWithAudit(env, [stmt], auth.email, auth.clientIp, 'STAFF_ADDED', { targetEmail: email, role }, 'LOW');
                return jsonResponse({ ok: true, id });
            }

            if (normPath.startsWith('/api/admin/staff/') && request.method === 'PATCH') {
                const staffId = url.pathname.split('/').pop();
                const target = await env.DB.prepare('SELECT * FROM staff WHERE id = ?').bind(staffId).first();
                if (!target) return jsonResponse({ ok: false, error: 'Staff member not found' }, 404);

                const body = await request.json();
                const active = body.active !== undefined ? (body.active ? 1 : 0) : target.active;
                const role = ['owner', 'manager', 'rep'].includes(body.role) ? body.role : target.role;
                const discountCap = role === 'owner' ? 100 : (role === 'manager' ? 15 : 5);

                if (target.email.toLowerCase() === auth.email && active === 0) {
                    return jsonResponse({ ok: false, error: 'Cannot revoke your own active Owner account.' }, 400);
                }

                const stmts = [
                    env.DB.prepare('UPDATE staff SET active = ?, role = ?, discount_cap = ?, updated_at = ? WHERE id = ?')
                        .bind(active, role, discountCap, new Date().toISOString(), staffId)
                ];
                if (active === 0) {
                    // Instant session termination on revocation
                    stmts.push(env.DB.prepare('DELETE FROM sessions WHERE staff_id = ?').bind(staffId));
                }

                await batchWithAudit(
                    env, stmts, auth.email, auth.clientIp,
                    active ? 'STAFF_UPDATED' : 'STAFF_REVOKED',
                    { staffId, email: target.email, role, active },
                    active ? 'LOW' : 'HIGH'
                );
                return jsonResponse({ ok: true });
            }

            if (normPath.startsWith('/api/admin/staff/') && request.method === 'DELETE') {
                const staffId = url.pathname.split('/').pop();
                const target = await env.DB.prepare('SELECT * FROM staff WHERE id = ?').bind(staffId).first();
                if (!target) return jsonResponse({ ok: false, error: 'Staff member not found' }, 404);
                if (target.email.toLowerCase() === auth.email) {
                    return jsonResponse({ ok: false, error: 'Cannot delete your own Owner account.' }, 400);
                }
                const stmts = [
                    env.DB.prepare('DELETE FROM sessions WHERE staff_id = ?').bind(staffId),
                    env.DB.prepare('DELETE FROM staff WHERE id = ?').bind(staffId)
                ];
                await batchWithAudit(env, stmts, auth.email, auth.clientIp, 'STAFF_DELETED', { staffId, email: target.email }, 'MEDIUM');
                return jsonResponse({ ok: true });
            }

            if (normPath.startsWith('/api/admin/quotes/') && request.method === 'PATCH') {
                const quoteNo = decodeURIComponent(url.pathname.split('/').pop());
                const body = await request.json();
                const status = ['approved', 'rejected', 'pending_approval', 'cancelled'].includes(body.status) ? body.status : null;
                if (!status) return jsonResponse({ ok: false, error: 'Invalid status' }, 400);
                const stmt = env.DB.prepare('UPDATE quotes SET status = ? WHERE quote_no = ?').bind(status, quoteNo);
                await batchWithAudit(env, [stmt], auth.email, auth.clientIp, 'QUOTE_STATUS_UPDATED', { quoteNo, status }, 'MEDIUM');
                return jsonResponse({ ok: true });
            }

            if (normPath === '/api/admin/audit/verify' && request.method === 'GET') {
                const rows = (await env.DB.prepare('SELECT * FROM audit_log ORDER BY id ASC').all()).results || [];
                let expectedPrev = GENESIS_HASH;
                for (const r of rows) {
                    if (r.prev_hash !== expectedPrev) {
                        return jsonResponse({ ok: false, tamperedAtId: r.id, reason: 'prev_hash mismatch' }, 500);
                    }
                    const recomputed = await computeAuditHash(env, [r.prev_hash, r.timestamp, r.actor_email, r.client_ip, r.action, r.details_json, r.risk]);
                    if (recomputed !== r.row_hash) {
                        return jsonResponse({ ok: false, tamperedAtId: r.id, reason: 'row_hash mismatch' }, 500);
                    }
                    expectedPrev = r.row_hash;
                }
                return jsonResponse({ ok: true, verifiedRows: rows.length, latestHash: expectedPrev });
            }

            const adminAsset = await env.ASSETS.fetch(request);
            const h = new Headers(adminAsset.headers);
            Object.entries(SECURITY_HEADERS).forEach(([k, v]) => h.set(k, v));
            h.set('Cache-Control', 'private, no-store');
            return new Response(adminAsset.body, { status: adminAsset.status, statusText: adminAsset.statusText, headers: h });
        }

        // 6. Staff API Endpoints
        if (normPath.startsWith('/api/')) {
            if (normPath === '/api/me' && request.method === 'GET') {
                return jsonResponse({
                    ok: true,
                    authenticated: true,
                    user: {
                        email: auth.staff.email,
                        name: auth.staff.name,
                        role: auth.staff.role,
                        discount_cap: auth.staff.discount_cap
                    }
                });
            }

            if (normPath === '/api/quotes' && request.method === 'GET') {
                const res = await env.DB.prepare(
                    'SELECT quote_no, verify_code, customer_name, system_type, capacity_kw, gross_amount, discount_amount, discount_pct, net_amount, valid_until, status, created_at FROM quotes WHERE LOWER(staff_email) = ? ORDER BY id DESC LIMIT 100'
                ).bind(auth.email).all();
                return jsonResponse({ ok: true, quotes: res.results || [] });
            }

            if (normPath === '/api/quotes' && request.method === 'POST') {
                const body = await request.json();
                const sysType = body.systemType;
                if (!['ongrid', 'offgrid', 'hybrid'].includes(sysType)) {
                    return jsonResponse({ ok: false, error: 'Invalid systemType' }, 400);
                }

                const capacityKw = Number(body.capacityKW);
                const discount = body.discount === undefined || body.discount === '' ? 0 : Number(body.discount);
                if (!Number.isFinite(capacityKw) || capacityKw < 0.5 || capacityKw > 5000) {
                    return jsonResponse({ ok: false, error: 'Invalid capacityKW (must be 0.5 to 5000)' }, 400);
                }
                if (!Number.isFinite(discount) || discount < 0 || discount > 100000000) {
                    return jsonResponse({ ok: false, error: 'Invalid discount amount' }, 400);
                }

                const idempKey = body.idempotencyKey ? String(body.idempotencyKey).slice(0, 64) : null;
                if (idempKey) {
                    const existing = await env.DB.prepare(
                        'SELECT quote_no, verify_code, gross_amount, discount_amount, discount_pct, net_amount, status FROM quotes WHERE idempotency_key = ? AND LOWER(staff_email) = ?'
                    ).bind(idempKey, auth.email).first();
                    if (existing) {
                        return jsonResponse({
                            ok: true,
                            deduplicated: true,
                            quoteNo: existing.quote_no,
                            verifyCode: existing.verify_code,
                            grossAmount: existing.gross_amount,
                            discountAmount: existing.discount_amount,
                            discountPct: existing.discount_pct,
                            netAmount: existing.net_amount,
                            status: existing.status
                        });
                    }
                }

                const oneMinAgo = new Date(Date.now() - 60000).toISOString();
                const rateRow = await env.DB.prepare(
                    'SELECT COUNT(*) AS cnt FROM quotes WHERE LOWER(staff_email) = ? AND created_at > ?'
                ).bind(auth.email, oneMinAgo).first();
                if (rateRow && rateRow.cnt >= 10) {
                    return jsonResponse({ ok: false, error: 'Rate limit exceeded: max 10 quotes per minute.' }, 429);
                }

                const rule = await env.DB.prepare('SELECT * FROM pricing_rules WHERE system_type = ?').bind(sysType).first();
                if (!rule || !Number.isFinite(rule.base_rate_per_kw) || !Number.isFinite(rule.cost_floor_per_kw)) {
                    return jsonResponse({ ok: false, error: 'Pricing rule unavailable' }, 500);
                }

                const gross = Math.round(capacityKw * rule.base_rate_per_kw);
                const costFloor = Math.round(capacityKw * rule.cost_floor_per_kw);
                if (discount > gross) {
                    return jsonResponse({ ok: false, error: 'Discount cannot exceed gross system price' }, 400);
                }

                const net = gross - discount;
                const discountPct = gross > 0 ? Number(((discount / gross) * 100).toFixed(2)) : 0;
                if (discountPct < 0 || discountPct > 100) {
                    return jsonResponse({ ok: false, error: 'Discount percentage out of range (0-100)' }, 400);
                }

                const overCap = discountPct > auth.staff.discount_cap;
                const belowFloor = net < costFloor;
                const needsApproval = (overCap || belowFloor) && auth.staff.role !== 'owner';
                const status = needsApproval ? 'pending_approval' : 'approved';

                const year = new Date().getUTCFullYear();
                const verifyCode = crypto.randomUUID().replace(/-/g, '').toUpperCase();
                const quoteNo = `EFF-${year}-${verifyCode.slice(0, 6)}`;
                const now = new Date().toISOString();
                const validUntil = body.validUntil ? String(body.validUntil).slice(0, 32) : new Date(Date.now() + 15 * 86400000).toISOString().slice(0, 10);

                const custRaw = String(body.customerName || 'Customer').slice(0, 120);
                const phoneRaw = String(body.phone || '').slice(0, 30);
                const componentsSummary = String(body.componentsSummary || `${capacityKw} kW ${sysType}`).slice(0, 240);

                const quoteStmt = env.DB.prepare(
                    `INSERT INTO quotes (quote_no, verify_code, idempotency_key, staff_email, customer_name, masked_customer, customer_phone, masked_phone, city, system_type, capacity_kw, components_summary, gross_amount, discount_amount, discount_pct, net_amount, valid_until, status, client_ip, created_at)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
                ).bind(
                    quoteNo, verifyCode, idempKey, auth.email, custRaw, maskName(custRaw), phoneRaw, maskPhone(phoneRaw),
                    String(body.city || '').slice(0, 80), sysType, capacityKw, componentsSummary,
                    gross, discount, discountPct, net, validUntil, status, auth.clientIp, now
                );

                await batchWithAudit(
                    env, [quoteStmt], auth.email, auth.clientIp, 'PROPOSAL_CREATED',
                    { quoteNo, verifyCode, sysType, capacityKw, gross, net, discountPct, overCap, belowFloor, status },
                    needsApproval ? 'HIGH' : 'LOW'
                );

                return jsonResponse({
                    ok: true, quoteNo, verifyCode, grossAmount: gross, discountAmount: discount,
                    discountPct, netAmount: net, validUntil, officialPayee: OFFICIAL_PAYEE_LABEL, status, overCap, belowFloor
                });
            }

            return jsonResponse({ ok: false, error: 'Not found' }, 404);
        }

        // 7. Protected Static Assets (sent with Cache-Control: private, no-store)
        const assetRes = await env.ASSETS.fetch(request);
        const newHeaders = new Headers(assetRes.headers);
        Object.entries(SECURITY_HEADERS).forEach(([k, v]) => newHeaders.set(k, v));
        newHeaders.set('Cache-Control', 'private, no-store');
        return new Response(assetRes.body, {
            status: assetRes.status,
            statusText: assetRes.statusText,
            headers: newHeaders
        });
    }
};
