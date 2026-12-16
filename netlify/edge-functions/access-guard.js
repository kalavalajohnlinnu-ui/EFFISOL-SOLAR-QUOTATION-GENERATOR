// netlify/edge-functions/access-guard.js
// Verifies Cloudflare Zero Trust Access JWT (Cf-Access-Jwt-Assertion) on every request
// Blocks direct hits to *.netlify.app and deploy-preview URLs that bypass Cloudflare.

let cachedJwks = null;
let cachedJwksAt = 0;

function base64UrlToUint8Array(b64u) {
    const pad = '='.repeat((4 - (b64u.length % 4)) % 4);
    const b64 = (b64u + pad).replace(/-/g, '+').replace(/_/g, '/');
    const raw = atob(b64);
    const arr = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) arr[i] = raw.charCodeAt(i);
    return arr;
}

function decodeJwtPart(b64u) {
    const bytes = base64UrlToUint8Array(b64u);
    return JSON.parse(new TextDecoder().decode(bytes));
}

async function getJwks(teamDomain) {
    const now = Date.now();
    if (cachedJwks && now - cachedJwksAt < 300000) return cachedJwks;
    const res = await fetch(`https://${teamDomain}/cdn-cgi/access/certs`);
    if (!res.ok) throw new Error('Failed to fetch Cloudflare Access JWKS');
    const data = await res.json();
    cachedJwks = data.keys || [];
    cachedJwksAt = now;
    return cachedJwks;
}

async function verifyAccessJwt(token, teamDomain, expectedAud) {
    const parts = token.split('.');
    if (parts.length !== 3) return null;

    const header = decodeJwtPart(parts[0]);
    const payload = decodeJwtPart(parts[1]);

    const nowSec = Math.floor(Date.now() / 1000);
    if (!payload.exp || payload.exp < nowSec) return null;
    if (payload.iss !== `https://${teamDomain}`) return null;

    const audList = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
    if (!audList.includes(expectedAud)) return null;

    const keys = await getJwks(teamDomain);
    const jwk = keys.find(k => k.kid === header.kid);
    if (!jwk) return null;

    const cryptoKey = await crypto.subtle.importKey(
        'jwk',
        jwk,
        { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
        false,
        ['verify']
    );

    const data = new TextEncoder().encode(`${parts[0]}.${parts[1]}`);
    const sig = base64UrlToUint8Array(parts[2]);
    const valid = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', cryptoKey, sig, data);

    return valid ? payload : null;
}

export default async (request, context) => {
    const teamDomain = Deno.env.get('CF_ACCESS_TEAM_DOMAIN');
    const expectedAud = Deno.env.get('CF_ACCESS_AUD');

    // Enforce strict origin lock once Cloudflare Access env vars are configured in Netlify
    if (!teamDomain || !expectedAud) {
        return context.next();
    }

    const token = request.headers.get('Cf-Access-Jwt-Assertion');
    if (!token) {
        return new Response('403 Forbidden: Direct origin access blocked. Use the official portal domain.', {
            status: 403,
            headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }
        });
    }

    try {
        const claims = await verifyAccessJwt(token, teamDomain, expectedAud);
        if (!claims) {
            return new Response('403 Forbidden: Invalid or expired Access token.', {
                status: 403,
                headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }
            });
        }
        return context.next();
    } catch (err) {
        return new Response('403 Forbidden: Access token verification error.', {
            status: 403,
            headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }
        });
    }
};
