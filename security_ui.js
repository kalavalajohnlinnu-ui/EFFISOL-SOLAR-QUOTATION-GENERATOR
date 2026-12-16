// security_ui.js - Strict CSP-Safe Event Dispatcher, Sign-Out, Modals & Cloudflare Access Session Bridge
// Eliminates all 'unsafe-inline' and 'unsafe-eval' requirements from index.html.

(function () {
    'use strict';

    // 1. Strict Allowlisted Statement Executor (No eval, No new Function)
    function executeHandlerString(code, el, event) {
        if (!code) return;
        const statements = code.split(';').map(s => s.trim()).filter(Boolean);

        for (const stmt of statements) {
            // Special case: onkeydown="if(event.key==='Enter') verifyStaffPIN()"
            if (stmt.startsWith("if(event.key==='Enter')")) {
                if (event && event.key === 'Enter' && typeof window.verifyStaffPIN === 'function') {
                    window.verifyStaffPIN();
                }
                continue;
            }

            // Special case: this.dataset.manualOverride='true'
            if (stmt === "this.dataset.manualOverride='true'") {
                if (el && el.dataset) el.dataset.manualOverride = 'true';
                continue;
            }

            // Standard function call: fnName(arg1, arg2, ...)
            const match = stmt.match(/^([a-zA-Z0-9_]+)\((.*)\)$/);
            if (!match) continue;

            const fnName = match[1];
            const argsRaw = match[2].trim();
            const fn = window[fnName];
            if (typeof fn !== 'function') continue;

            if (!argsRaw) {
                fn.call(el);
                continue;
            }

            const args = argsRaw.split(',').map(a => {
                const t = a.trim();
                if (t === 'this') return el;
                if (t === 'this.value') return el ? el.value : '';
                if (t === 'event') return event;
                if ((t.startsWith("'") && t.endsWith("'")) || (t.startsWith('"') && t.endsWith('"'))) {
                    return t.slice(1, -1);
                }
                if (t === 'true') return true;
                if (t === 'false') return false;
                if (!isNaN(Number(t))) return Number(t);
                return t;
            });

            fn.apply(el, args);
        }
    }

    function bindDeclarativeHandlers() {
        const events = ['click', 'change', 'input', 'keydown'];
        events.forEach(evtName => {
            const attr = `data-on-${evtName}`;
            document.querySelectorAll(`[${attr}]`).forEach(el => {
                if (el.dataset[`bound_${evtName}`]) return;
                el.dataset[`bound_${evtName}`] = '1';
                el.addEventListener(evtName, function (event) {
                    executeHandlerString(el.getAttribute(attr), el, event);
                });
            });
        });
    }

    // 2. Privacy & Cookie Modals (moved out of inline <script>)
    window.openPrivacyModal = function (e) {
        if (e) e.preventDefault();
        const modal = document.getElementById('privacy-policy-modal');
        if (modal) modal.style.display = 'flex';
    };
    window.closePrivacyModal = function () {
        const modal = document.getElementById('privacy-policy-modal');
        if (modal) modal.style.display = 'none';
    };
    window.openCookieModal = function (e) {
        if (e) e.preventDefault();
        const modal = document.getElementById('cookie-disclosure-modal');
        if (modal) modal.style.display = 'flex';
    };
    window.closeCookieModal = function () {
        const modal = document.getElementById('cookie-disclosure-modal');
        if (modal) modal.style.display = 'none';
    };

    // 3. Cloudflare Access Sign-Out (/cdn-cgi/access/logout)
    window.effisolCloudSignOut = function () {
        try {
            if (typeof window.clearAllFormData === 'function') {
                window.clearAllFormData();
            }
            sessionStorage.clear();
        } catch (e) {}

        // If served via HTTPS (Cloudflare Access / production domain), hit Cloudflare's logout endpoint
        if (window.location.protocol === 'https:' && !window.location.hostname.endsWith('.netlify.app')) {
            window.location.href = '/cdn-cgi/access/logout';
            return;
        }

        // Local/staging fallback: lock the gate immediately
        const gate = document.getElementById('staff-access-gate');
        if (gate) gate.style.display = 'flex';
    };

    // 4. Cloudflare Worker /api/me Identity Bridge
    async function checkCloudflareWorkerSession() {
        if (window.location.protocol === 'file:') return;
        try {
            const res = await fetch('/api/me', {
                method: 'GET',
                headers: { 'Accept': 'application/json' },
                cache: 'no-store'
            });
            if (res.status === 404) return; // Running on static Netlify/local without Worker API

            if (res.status === 403) {
                const gate = document.getElementById('staff-access-gate');
                const err = document.getElementById('gate_error_msg');
                if (gate) gate.style.display = 'flex';
                if (err) err.textContent = '🚫 Access Revoked or Not Authorized. Contact the Business Owner.';
                return;
            }

            if (res.ok) {
                const data = await res.json();
                if (data && data.authenticated && data.user) {
                    window.__EFFISOL_AUTH_USER = data.user;
                    // Auto-unlock staff PIN gate because Cloudflare Access + D1 verified the user
                    const gate = document.getElementById('staff-access-gate');
                    if (gate) gate.style.display = 'none';

                    // Show verified user badge in top bar if present
                    const badge = document.getElementById('cf-auth-user-badge');
                    if (badge) {
                        badge.textContent = `✓ ${data.user.email} (${data.user.role.toUpperCase()} • Max ${data.user.discount_cap}% Disc)`;
                        badge.style.display = 'inline-flex';
                    }
                }
            }
        } catch (e) {
            // Static/offline mode — keep PIN gate active
        }
    }

    function initSecurityUI() {
        bindDeclarativeHandlers();
        const signOutBtn = document.getElementById('btn-cf-signout');
        if (signOutBtn) {
            signOutBtn.addEventListener('click', window.effisolCloudSignOut);
        }
        checkCloudflareWorkerSession();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initSecurityUI);
    } else {
        initSecurityUI();
    }
})();
