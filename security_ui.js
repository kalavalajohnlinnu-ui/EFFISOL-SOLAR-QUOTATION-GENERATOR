// security_ui.js - Strict CSP-Safe Event Dispatcher, POST Logout & Google OIDC Session Bridge
// Eliminates all 'unsafe-inline', 'unsafe-eval', and client-side PIN fallbacks.

(function () {
    'use strict';

    function executeHandlerString(code, el, event) {
        if (!code) return;
        const statements = code.split(';').map(s => s.trim()).filter(Boolean);

        for (const stmt of statements) {
            if (stmt.startsWith("if(event.key==='Enter')")) continue;

            if (stmt === "this.dataset.manualOverride='true'") {
                if (el && el.dataset) el.dataset.manualOverride = 'true';
                continue;
            }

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

    // POST /auth/logout via fetch (form-action 'none' blocks HTML forms)
    window.effisolCloudSignOut = async function () {
        try {
            if (typeof window.clearAllFormData === 'function') {
                window.clearAllFormData();
            }
            sessionStorage.clear();
            await fetch('/auth/logout', { method: 'POST', credentials: 'same-origin' });
        } catch (e) {}
        window.location.href = '/login';
    };

    async function checkWorkerSession() {
        try {
            const res = await fetch('/api/me', {
                method: 'GET',
                headers: { 'Accept': 'application/json' },
                cache: 'no-store'
            });

            if (res.status === 401 || res.status === 403) {
                window.location.href = '/login';
                return;
            }

            if (res.ok) {
                const data = await res.json();
                if (data && data.authenticated && data.user) {
                    window.__EFFISOL_AUTH_USER = data.user;
                    const badge = document.getElementById('cf-auth-user-badge');
                    if (badge) {
                        badge.textContent = `✓ ${data.user.email} (${data.user.role.toUpperCase()} • Max ${data.user.discount_cap}% Disc)`;
                        badge.style.display = 'inline-flex';
                    }
                }
            }
        } catch (e) {}
    }

    function initSecurityUI() {
        bindDeclarativeHandlers();
        const signOutBtn = document.getElementById('btn-cf-signout');
        if (signOutBtn) {
            signOutBtn.addEventListener('click', window.effisolCloudSignOut);
        }
        checkWorkerSession();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initSecurityUI);
    } else {
        initSecurityUI();
    }
})();
