// cloudflare-worker/src/worker.js
// Single Cloudflare Worker serving Static Assets + Server-Enforced API + D1 Hash-Chained Audit Log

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

async function sha256Hex(str) {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str));
    return Array.from(new Uint8Array(digest)).map(b => b.toString(16).padStart(2, '0')).join('');
}

async function getJwks(teamDomain) {
    const now = Date.now();
    if (jwksCache && now - jwksFetchedAt < 300000) return jwksCache;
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

    const header = decodeJwtPart(parts[0]);
    const payload = decodeJwtPart(parts[1]);
    const nowSec = Math.floor(Date.now() / 1000);

    if (!payload.exp || payload.exp < nowSec) return null;
    if (payload.iss !== `https://${teamDomain}`) return null;

    const auds = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
    if (!allowedAuds.some(a => a && auds.includes(a))) return null;

    const keys = await getJwks(teamDomain);
    const jwk = keys.find(k => k.kid === header.kid);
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
    if (!origin) return true; // Non-browser or same-origin navigation without Origin
    const url = new URL(request.url);
    return origin === url.origin;
}

async function appendAuditLog(env, actorEmail, clientIp, action, detailsObj, risk = 'LOW') {
    const lastRow = await env.DB.prepare('SELECT row_hash FROM audit_log ORDER BY id DESC LIMIT 1').first();
    const prevHash = lastRow ? lastRow.row_hash : 'GENESIS_0000000000000000';
    const timestamp = new Date().toISOString();
    const detailsJson = JSON.stringify(detailsObj || {});
    const rowHash = await sha256Hex(`${prevHash}|${timestamp}|${actorEmail}|${clientIp}|${action}|${detailsJson}|${risk}`);

    await env.DB.prepare(
        'INSERT INTO audit_log (prev_hash, row_hash, timestamp, actor_email, client_ip, action, details_json, risk) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
    ).bind(prevHash, rowHash, timestamp, actorEmail, clientIp, action, detailsJson, risk).run();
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
        await appendAuditLog(env, email, clientIp, 'ACCESS_DENIED', { reason: 'Inactive or unlisted staff' }, 'HIGH');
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
        const path = url.pathname;

        // CSRF origin guard for state-changing API calls
        if (path.startsWith('/api/') && ['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method)) {
            if (!isSameOrigin(request)) {
                return jsonResponse({ ok: false, error: 'Forbidden: Cross-origin write blocked.' }, 403);
            }
        }

        // Public quote verification endpoint (non-PII)
        if (path === '/api/verify' && request.method === 'GET') {
            const code = (url.searchParams.get('code') || '').trim().toUpperCase();
            if (!code || code.length < 6) return jsonResponse({ ok: false, error: 'Invalid verification code' }, 400);
            const q = await env.DB.prepare(
                'SELECT quote_no, system_type, capacity_kw, net_amount, status, created_at FROM quotes WHERE verify_code = ?'
            ).bind(code).first();
            if (!q) return jsonResponse({ ok: false, error: 'Quotation code not found' }, 404);
            return jsonResponse({ ok: true, quote: q });
        }

        // Protect /admin, /admin.html, and /api/admin/* at the edge
        if (path === '/admin' || path === '/admin.html' || path.startsWith('/api/admin')) {
            const auth = await authenticateRequest(request, env, true);
            if (auth.error) return auth.error;

            if (path === '/api/admin/dashboard' && request.method === 'GET') {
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

            if (path === '/api/admin/staff' && request.method === 'POST') {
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

                await env.DB.prepare(
                    'INSERT INTO staff (id, email, name, role, discount_cap, active, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
                ).bind(id, email, name, role, discountCap, active, now, now).run();

                await appendAuditLog(env, auth.email, auth.clientIp, 'STAFF_ADDED', { targetEmail: email, role }, 'LOW');
                return jsonResponse({ ok: true, id });
            }

            if (path.startsWith('/api/admin/staff/') && request.method === 'PATCH') {
                const staffId = path.split('/').pop();
                const target = await env.DB.prepare('SELECT * FROM staff WHERE id = ?').bind(staffId).first();
                if (!target) return jsonResponse({ ok: false, error: 'Staff member not found' }, 404);

                const body = await request.json();
                const active = body.active !== undefined ? (body.active ? 1 : 0) : target.active;
                const role = ['owner', 'manager', 'rep'].includes(body.role) ? body.role : target.role;
                const discountCap = role === 'owner' ? 100 : (role === 'manager' ? 15 : 5);

                // Prevent owner from revoking themselves
                if (target.email.toLowerCase() === auth.email && active === 0) {
                    return jsonResponse({ ok: false, error: 'Cannot revoke your own active Owner account.' }, 400);
                }

                await env.DB.prepare('UPDATE staff SET active = ?, role = ?, discount_cap = ?, updated_at = ? WHERE id = ?')
                    .bind(active, role, discountCap, new Date().toISOString(), staffId).run();

                await appendAuditLog(
                    env,
                    auth.email,
                    auth.clientIp,
                    active ? 'STAFF_UPDATED' : 'STAFF_REVOKED',
                    { staffId, email: target.email, role, active },
                    active ? 'LOW' : 'HIGH'
                );
                return jsonResponse({ ok: true });
            }

            if (path.startsWith('/api/admin/staff/') && request.method === 'DELETE') {
                const staffId = path.split('/').pop();
                const target = await env.DB.prepare('SELECT * FROM staff WHERE id = ?').bind(staffId).first();
                if (!target) return jsonResponse({ ok: false, error: 'Staff member not found' }, 404);
                if (target.email.toLowerCase() === auth.email) {
                    return jsonResponse({ ok: false, error: 'Cannot delete your own Owner account.' }, 400);
                }
                await env.DB.prepare('DELETE FROM staff WHERE id = ?').bind(staffId).run();
                await appendAuditLog(env, auth.email, auth.clientIp, 'STAFF_DELETED', { staffId, email: target.email }, 'MEDIUM');
                return jsonResponse({ ok: true });
            }

            if (path.startsWith('/api/admin/quotes/') && request.method === 'PATCH') {
                const quoteNo = decodeURIComponent(path.split('/').pop());
                const body = await request.json();
                const status = ['approved', 'rejected', 'pending_approval'].includes(body.status) ? body.status : null;
                if (!status) return jsonResponse({ ok: false, error: 'Invalid status' }, 400);
                await env.DB.prepare('UPDATE quotes SET status = ? WHERE quote_no = ?').bind(status, quoteNo).run();
                await appendAuditLog(env, auth.email, auth.clientIp, 'QUOTE_STATUS_UPDATED', { quoteNo, status }, 'MEDIUM');
                return jsonResponse({ ok: true });
            }

            if (path === '/api/admin/audit/verify' && request.method === 'GET') {
                const rows = (await env.DB.prepare('SELECT * FROM audit_log ORDER BY id ASC').all()).results || [];
                let expectedPrev = 'GENESIS_0000000000000000';
                for (const r of rows) {
                    if (r.prev_hash !== expectedPrev) {
                        return jsonResponse({ ok: false, tamperedAtId: r.id, reason: 'prev_hash mismatch' }, 500);
                    }
                    const recomputed = await sha256Hex(`${r.prev_hash}|${r.timestamp}|${r.actor_email}|${r.client_ip}|${r.action}|${r.details_json}|${r.risk}`);
                    if (recomputed !== r.row_hash) {
                        return jsonResponse({ ok: false, tamperedAtId: r.id, reason: 'row_hash mismatch' }, 500);
                    }
                    expectedPrev = r.row_hash;
                }
                return jsonResponse({ ok: true, verifiedRows: rows.length });
            }
        }

        // Staff API endpoints
        if (path.startsWith('/api/')) {
            const auth = await authenticateRequest(request, env, false);
            if (auth.error) return auth.error;

            if (path === '/api/me' && request.method === 'GET') {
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

            if (path === '/api/quotes' && request.method === 'POST') {
                const body = await request.json();
                const sysType = ['ongrid', 'offgrid', 'hybrid'].includes(body.systemType) ? body.systemType : 'ongrid';
                const capacityKw = Math.max(0.5, Number(body.capacityKW) || 5.0);

                // Authoritative server-side pricing floor & discount cap check
                const rule = await env.DB.prepare('SELECT * FROM pricing_rules WHERE system_type = ?').bind(sysType).first();
                const defaultGross = capacityKw * (rule ? rule.base_rate_per_kw : 55000);
                const costFloor = capacityKw * (rule ? rule.cost_floor_per_kw : 45000);

                const gross = Number(body.grossAmount) > 0 ? Number(body.grossAmount) : defaultGross;
                const discount = Math.max(0, Number(body.discount) || 0);
                const discountPct = gross > 0 ? Number(((discount / gross) * 100).toFixed(2)) : 0;
                const net = Math.max(0, gross - discount);

                const overCap = discountPct > auth.staff.discount_cap;
                const belowFloor = net < costFloor;
                const needsApproval = (overCap || belowFloor) && auth.staff.role !== 'owner';
                const status = needsApproval ? 'pending_approval' : 'approved';

                const year = new Date().getUTCFullYear();
                const seqRow = await env.DB.prepare('SELECT COUNT(*) AS cnt FROM quotes').first();
                const seq = String((seqRow ? seqRow.cnt : 0) + 1).padStart(4, '0');
                const quoteNo = `EFF-${year}-${seq}`;
                const verifyCode = crypto.randomUUID().replace(/-/g, '').slice(0, 12).toUpperCase();
                const now = new Date().toISOString();

                await env.DB.prepare(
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
                ).run();

                await appendAuditLog(
                    env,
                    auth.email,
                    auth.clientIp,
                    'PROPOSAL_CREATED',
                    { quoteNo, verifyCode, sysType, capacityKw, net, discountPct, overCap, belowFloor, status },
                    needsApproval ? 'HIGH' : 'LOW'
                );

                return jsonResponse({ ok: true, quoteNo, verifyCode, status, overCap, belowFloor });
            }

            return jsonResponse({ ok: false, error: 'Not found' }, 404);
        }

        // Static asset serving with strict security headers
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
