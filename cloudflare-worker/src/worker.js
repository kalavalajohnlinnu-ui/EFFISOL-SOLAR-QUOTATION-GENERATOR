// cloudflare-worker/src/worker.js
// Single Cloudflare Worker: Deny-by-Default Auth, Server-Recomputed Pricing, HMAC Hash-Chained D1 Audit Log

const GENESIS_HASH = 'GENESIS_EFFISOL_2026';

const SECURITY_HEADERS = {
    'X-Frame-Options': 'DENY',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
    'Content-Security-Policy': "default-src 'self'; connect-src 'self'; style-src 'self' https://fonts.googleapis.com 'unsafe-inline'; font-src https://fonts.gstatic.com; script-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none';"
};

let jwksCache = null;
let jwksFetchedAt = 0;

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

async function computeAuditHash(env, fieldsArray) {
    const payload = JSON.stringify(fieldsArray);
    const data = new TextEncoder().encode(payload);

    if (env.AUDIT_HMAC_SECRET) {
        const key = await crypto.subtle.importKey(
            'raw',
            new TextEncoder().encode(env.AUDIT_HMAC_SECRET),
            { name: 'HMAC', hash: 'SHA-256' },
            false,
            ['sign']
        );
        const sig = await crypto.subtle.sign('HMAC', key, data);
        return Array.from(new Uint8Array(sig)).map(b => b.toString(16).padStart(2, '0')).join('');
    }

    const digest = await crypto.subtle.digest('SHA-256', data);
    return Array.from(new Uint8Array(digest)).map(b => b.toString(16).padStart(2, '0')).join('');
}

async function getJwks(teamDomain, forceRefresh = false) {
    const now = Date.now();
    if (!forceRefresh && jwksCache && now - jwksFetchedAt < 300000) return jwksCache;
    // Throttle forced refreshes on unknown kid to at most once per 30s
    if (forceRefresh && jwksCache && now - jwksFetchedAt < 30000) return jwksCache;

    const res = await fetch(`https://${teamDomain}/cdn-cgi/access/certs`);
    if (!res.ok) throw new Error('JWKS fetch failed');
    const data = await res.json();
    jwksCache = data.keys || [];
    jwksFetchedAt = now;
    return jwksCache;
}

async function verifyAccessJwt(token, teamDomain, allowedAuds) {
    if (!token || !teamDomain) return null;
    const parts = token.split('.');
    if (parts.length !== 3) return null;

    let header, payload;
    try {
        header = decodeJwtPart(parts[0]);
        payload = decodeJwtPart(parts[1]);
    } catch {
        return null;
    }

    // Pin RS256 and require kid, exp, iss, aud, email
    if (header.alg !== 'RS256' || !header.kid) return null;
    const nowSec = Math.floor(Date.now() / 1000);
    if (typeof payload.exp !== 'number' || payload.exp < nowSec) return null;
    if (payload.iss !== `https://${teamDomain}`) return null;
    if (!payload.email || typeof payload.email !== 'string') return null;

    const auds = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
    if (!allowedAuds.some(a => a && !a.startsWith('REPLACE_WITH_') && auds.includes(a))) return null;

    let keys = await getJwks(teamDomain, false);
    let jwk = keys.find(k => k.kid === header.kid);
    if (!jwk) {
        keys = await getJwks(teamDomain, true);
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

function jsonResponse(body, status = 200) {
    return new Response(JSON.stringify(body), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            'Cache-Control': 'no-store',
            ...SECURITY_HEADERS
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

async function authenticateRequest(request, env, requireAdminAud = false) {
    const token = request.headers.get('Cf-Access-Jwt-Assertion');
    const allowedAuds = requireAdminAud
        ? [env.CF_ACCESS_ADMIN_AUD]
        : [env.CF_ACCESS_AUD, env.CF_ACCESS_ADMIN_AUD];

    const claims = await verifyAccessJwt(token, env.CF_ACCESS_TEAM_DOMAIN, allowedAuds);
    if (!claims || !claims.email) {
        return { error: jsonResponse({ ok: false, error: 'Unauthorized: Valid Cloudflare Access JWT required.' }, 401) };
    }

    const email = String(claims.email).toLowerCase();
    const staff = await env.DB.prepare('SELECT * FROM staff WHERE LOWER(email) = ?').bind(email).first();

    if (!staff || staff.active !== 1) {
        const clientIp = request.headers.get('CF-Connecting-IP') || '0.0.0.0';
        try {
            await batchWithAudit(env, [], email, clientIp, 'ACCESS_DENIED', { reason: 'Inactive or unlisted staff' }, 'HIGH');
        } catch {}
        return { error: jsonResponse({ ok: false, error: 'Access Revoked or Not Authorized.' }, 403) };
    }

    if (requireAdminAud && staff.role !== 'owner') {
        return { error: jsonResponse({ ok: false, error: 'Forbidden: Owner role required.' }, 403) };
    }

    return { staff, email, clientIp: request.headers.get('CF-Connecting-IP') || '0.0.0.0' };
}

export default {
    async fetch(request, env) {
        const url = new URL(request.url);
        const normPath = normalizePath(url.pathname);

        // 1. CSRF origin guard for state-changing API calls
        if (normPath.startsWith('/api/') && ['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method)) {
            if (!isSameOrigin(request)) {
                return jsonResponse({ ok: false, error: 'Forbidden: Cross-origin write blocked.' }, 403);
            }
        }

        // 2. Public Quote Verification Endpoint (EXEMPT from Access JWT, GET only, 128-bit code)
        if (normPath === '/api/verify' && request.method === 'GET') {
            const code = (url.searchParams.get('code') || '').trim().toUpperCase();
            if (!/^[A-F0-9]{12,32}$/.test(code)) {
                return jsonResponse({ ok: false, error: 'Invalid verification code format' }, 400);
            }
            const q = await env.DB.prepare(
                'SELECT quote_no, system_type, capacity_kw, net_amount, status, created_at FROM quotes WHERE verify_code = ?'
            ).bind(code).first();
            if (!q) return jsonResponse({ ok: false, error: 'Quotation code not found' }, 404);
            return jsonResponse({ ok: true, quote: q });
        }

        // 3. Protect ALL /admin* routes (including /admin, /admin/, /%61dmin, /admin.html, /admin.js, /admin.css, /api/admin/*)
        const isAdminRoute = normPath === '/admin' || normPath.startsWith('/admin/') || normPath.startsWith('/admin.') || normPath.startsWith('/api/admin');
        if (isAdminRoute) {
            const auth = await authenticateRequest(request, env, true);
            if (auth.error) return auth.error;

            if (normPath === '/api/admin/dashboard' && request.method === 'GET') {
                const staffRes = await env.DB.prepare('SELECT * FROM staff ORDER BY created_at DESC').all();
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

                const stmt = env.DB.prepare('UPDATE staff SET active = ?, role = ?, discount_cap = ?, updated_at = ? WHERE id = ?')
                    .bind(active, role, discountCap, new Date().toISOString(), staffId);

                await batchWithAudit(
                    env, [stmt], auth.email, auth.clientIp,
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
                const stmt = env.DB.prepare('DELETE FROM staff WHERE id = ?').bind(staffId);
                await batchWithAudit(env, [stmt], auth.email, auth.clientIp, 'STAFF_DELETED', { staffId, email: target.email }, 'MEDIUM');
                return jsonResponse({ ok: true });
            }

            if (normPath.startsWith('/api/admin/quotes/') && request.method === 'PATCH') {
                const quoteNo = decodeURIComponent(url.pathname.split('/').pop());
                const body = await request.json();
                const status = ['approved', 'rejected', 'pending_approval'].includes(body.status) ? body.status : null;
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

            // Serve admin static assets only after Owner JWT + role check passed
            const adminAsset = await env.ASSETS.fetch(request);
            const h = new Headers(adminAsset.headers);
            Object.entries(SECURITY_HEADERS).forEach(([k, v]) => h.set(k, v));
            return new Response(adminAsset.body, { status: adminAsset.status, statusText: adminAsset.statusText, headers: h });
        }

        // 4. Staff API Endpoints
        if (normPath.startsWith('/api/')) {
            const auth = await authenticateRequest(request, env, false);
            if (auth.error) return auth.error;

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

            // Reps can read ONLY their own quotes
            if (normPath === '/api/quotes' && request.method === 'GET') {
                const res = await env.DB.prepare(
                    'SELECT quote_no, verify_code, customer_name, system_type, capacity_kw, gross_amount, discount_amount, discount_pct, net_amount, status, created_at FROM quotes WHERE LOWER(staff_email) = ? ORDER BY id DESC LIMIT 100'
                ).bind(auth.email).all();
                return jsonResponse({ ok: true, quotes: res.results || [] });
            }

            if (normPath === '/api/quotes' && request.method === 'POST') {
                const body = await request.json();
                const sysType = body.systemType;
                if (!['ongrid', 'offgrid', 'hybrid'].includes(sysType)) {
                    return jsonResponse({ ok: false, error: 'Invalid systemType' }, 400);
                }

                // Strict finite & range validation (prevents NaN < floor === false bypass)
                const capacityKw = Number(body.capacityKW);
                const discount = body.discount === undefined || body.discount === '' ? 0 : Number(body.discount);
                if (!Number.isFinite(capacityKw) || capacityKw < 0.5 || capacityKw > 5000) {
                    return jsonResponse({ ok: false, error: 'Invalid capacityKW (must be 0.5 to 5000)' }, 400);
                }
                if (!Number.isFinite(discount) || discount < 0 || discount > 100000000) {
                    return jsonResponse({ ok: false, error: 'Invalid discount amount' }, 400);
                }

                // Recompute gross & net strictly on server from pricing_rules
                const rule = await env.DB.prepare('SELECT * FROM pricing_rules WHERE system_type = ?').bind(sysType).first();
                if (!rule) return jsonResponse({ ok: false, error: 'Pricing rule missing' }, 500);

                const gross = Math.round(capacityKw * rule.base_rate_per_kw);
                const costFloor = Math.round(capacityKw * rule.cost_floor_per_kw);
                if (discount > gross) {
                    return jsonResponse({ ok: false, error: 'Discount cannot exceed gross system price' }, 400);
                }

                const net = gross - discount;
                const discountPct = gross > 0 ? Number(((discount / gross) * 100).toFixed(2)) : 0;

                const overCap = discountPct > auth.staff.discount_cap;
                const belowFloor = net < costFloor;
                const needsApproval = (overCap || belowFloor) && auth.staff.role !== 'owner';
                const status = needsApproval ? 'pending_approval' : 'approved';

                const year = new Date().getUTCFullYear();
                const verifyCode = crypto.randomUUID().replace(/-/g, '').toUpperCase(); // Full 128-bit random
                const shortSuffix = verifyCode.slice(0, 6);
                const quoteNo = `EFF-${year}-${shortSuffix}`;
                const now = new Date().toISOString();

                const quoteStmt = env.DB.prepare(
                    `INSERT INTO quotes (quote_no, verify_code, staff_email, customer_name, customer_phone, city, system_type, capacity_kw, gross_amount, discount_amount, discount_pct, net_amount, status, client_ip, created_at)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
                ).bind(
                    quoteNo,
                    verifyCode,
                    auth.email,
                    String(body.customerName || 'Customer').slice(0, 120),
                    String(body.phone || '').slice(0, 30),
                    String(body.city || '').slice(0, 80),
                    sysType,
                    capacityKw,
                    gross,
                    discount,
                    discountPct,
                    net,
                    status,
                    auth.clientIp,
                    now
                );

                await batchWithAudit(
                    env,
                    [quoteStmt],
                    auth.email,
                    auth.clientIp,
                    'PROPOSAL_CREATED',
                    { quoteNo, verifyCode, sysType, capacityKw, gross, net, discountPct, overCap, belowFloor, status },
                    needsApproval ? 'HIGH' : 'LOW'
                );

                return jsonResponse({
                    ok: true,
                    quoteNo,
                    verifyCode,
                    grossAmount: gross,
                    discountAmount: discount,
                    discountPct,
                    netAmount: net,
                    status,
                    overCap,
                    belowFloor
                });
            }

            return jsonResponse({ ok: false, error: 'Not found' }, 404);
        }

        // 5. Deny-by-default for all static assets once Zero Trust Access AUD is configured
        const accessConfigured = env.CF_ACCESS_AUD && !env.CF_ACCESS_AUD.startsWith('REPLACE_WITH_');
        if (accessConfigured) {
            const auth = await authenticateRequest(request, env, false);
            if (auth.error) return auth.error;
        }

        const assetRes = await env.ASSETS.fetch(request);
        const newHeaders = new Headers(assetRes.headers);
        Object.entries(SECURITY_HEADERS).forEach(([k, v]) => newHeaders.set(k, v));
        return new Response(assetRes.body, {
            status: assetRes.status,
            statusText: assetRes.statusText,
            headers: newHeaders
        });
    }
};
