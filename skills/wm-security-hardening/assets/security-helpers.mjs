// Web Master security helpers (Node 18+, ES module, no dependencies).
// CSP and security-header builder, HTML escaping, SSRF-safe URL validation, private-address detection, filename sanitising.
// These reduce common mistakes; they do not replace code review, framework protections or a proper audit.

import { randomBytes } from 'node:crypto';

export const generateNonce = () => randomBytes(16).toString('base64');

/** Build a Content-Security-Policy string. Start strict, then add only the origins you actually use. */
export function buildCsp({ nonce, script = [], style = [], img = [], connect = [], font = [], frame = [], media = [], reportUri, allowInlineStyles = false } = {}) {
  const q = (arr) => arr.filter(Boolean).join(' ');
  const d = [
    ["default-src", "'self'"],
    ["script-src", q(["'self'", nonce ? `'nonce-${nonce}'` : '', "'strict-dynamic'", ...script])],
    ["style-src", q(["'self'", allowInlineStyles ? "'unsafe-inline'" : (nonce ? `'nonce-${nonce}'` : ''), ...style])],
    ["img-src", q(["'self'", 'data:', 'blob:', ...img])],
    ["font-src", q(["'self'", ...font])],
    ["connect-src", q(["'self'", ...connect])],
    ["media-src", q(["'self'", ...media])],
    ["frame-src", q(frame.length ? frame : ["'none'"])],
    ["object-src", "'none'"],
    ["base-uri", "'self'"],
    ["form-action", "'self'"],
    ["frame-ancestors", "'none'"],
    ["upgrade-insecure-requests", ''],
  ];
  if (reportUri) d.push(['report-uri', reportUri]);
  return d.map(([k, v]) => (v ? `${k} ${v}` : k)).join('; ');
}

/** Response headers for an HTML document. Adjust the CSP options for your third parties. */
export function securityHeaders({ nonce, csp = {}, hsts = true } = {}) {
  return {
    'content-security-policy': buildCsp({ nonce, ...csp }),
    ...(hsts ? { 'strict-transport-security': 'max-age=63072000; includeSubDomains' } : {}),
    'x-content-type-options': 'nosniff',
    'referrer-policy': 'strict-origin-when-cross-origin',
    'permissions-policy': 'camera=(), microphone=(), geolocation=(), payment=()',
    'cross-origin-opener-policy': 'same-origin',
    'x-frame-options': 'DENY',
  };
}

const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
/** Escape text for HTML element content and quoted attributes. Frameworks do this by default: do not bypass it. */
export const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => ESC[c]);

/** True for loopback, private, link-local, CGNAT, multicast, unspecified and IPv6 unique-local/link-local addresses. */
export function isPrivateAddress(ip) {
  const s = String(ip).trim().toLowerCase();
  const mapped = s.match(/^::ffff:(\d+\.\d+\.\d+\.\d+)$/);
  if (mapped) return isPrivateAddress(mapped[1]);
  const v4 = s.match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/);
  if (v4) {
    const [a, b] = v4.slice(1).map(Number);
    return a === 0 || a === 10 || a === 127 || (a === 100 && b >= 64 && b <= 127) || (a === 169 && b === 254) || (a === 172 && b >= 16 && b <= 31) ||
      (a === 192 && b === 168) || (a === 192 && b === 0) || (a === 198 && (b === 18 || b === 19)) || a >= 224;
  }
  if (s.includes(':')) return s === '::1' || s === '::' || s.startsWith('fc') || s.startsWith('fd') || s.startsWith('fe8') || s.startsWith('fe9') || s.startsWith('fea') || s.startsWith('feb') || s.startsWith('ff');
  return false;
}

/** Validate a user-supplied URL before the server fetches it (SSRF defence, first layer).
 *  Also resolve DNS yourself, check every returned address with isPrivateAddress(), and connect to the checked IP. */
export function validateOutboundUrl(input, { allowedHosts, allowHttp = false } = {}) {
  let u;
  try { u = new URL(String(input)); } catch { throw new Error('invalid URL'); }
  if (!(u.protocol === 'https:' || (allowHttp && u.protocol === 'http:'))) throw new Error('protocol not allowed');
  if (u.username || u.password) throw new Error('credentials in URL not allowed');
  const host = u.hostname.toLowerCase().replace(/^\[|\]$/g, '');
  if (host === 'localhost' || host.endsWith('.localhost') || host.endsWith('.local') || host.endsWith('.internal') || host.endsWith('.lan')) throw new Error('internal host not allowed');
  if (isPrivateAddress(host)) throw new Error('private address not allowed');
  if (/^0x[0-9a-f]+$/i.test(host) || /^\d+$/.test(host)) throw new Error('numeric host not allowed');
  if (allowedHosts && !allowedHosts.some((h) => host === h || host.endsWith('.' + h))) throw new Error('host not in allowlist');
  return u;
}

/** Safe filename for storage or download: no paths, no control characters, limited length, no leading dots. */
export function sanitizeFilename(name, max = 100) {
  const base = String(name).replace(/[\\/]+/g, '_').replace(/[^\w.\- ]+/g, '_').replace(/^\.+/, '').trim().slice(0, max);
  return base || 'file';
}
