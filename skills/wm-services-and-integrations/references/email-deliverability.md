# Email deliverability

Reliable email depends on DNS records and sending behaviour. Formats below are the standard shapes; replace placeholders with the values your provider gives you, and verify current mailbox-provider requirements (they change).

## Contents
1. Use a dedicated sending domain
2. SPF
3. DKIM
4. DMARC
5. Rollout order
6. Sending practices
7. Testing and monitoring

## 1. Use a dedicated sending domain

Send transactional mail from a subdomain such as `mail.example.test` so reputation problems do not affect your main domain; keep the visible From address consistent and replyable.

## 2. SPF

One TXT record per domain that lists permitted senders:

```
mail.example.test.  TXT  "v=spf1 include:<provider-spf-domain> ~all"
```

Only one SPF record may exist per domain; avoid exceeding ten DNS lookups; add each new sending service to the same record.

## 3. DKIM

The provider gives you one or more selector records (TXT or CNAME):

```
<selector>._domainkey.mail.example.test.  CNAME  <selector>.<provider-dkim-domain>.
```

Enable signing in the provider dashboard after DNS propagates; rotate keys according to provider guidance.

## 4. DMARC

```
_dmarc.example.test.  TXT  "v=DMARC1; p=none; rua=mailto:dmarc-reports@example.test; adkim=s; aspf=s"
```

Start with `p=none` to receive reports, fix misaligned senders, then move to `p=quarantine` and finally `p=reject` when all legitimate mail passes. Alignment means the visible From domain matches the SPF or DKIM domain.

## 5. Rollout order

1. Verify the domain with the provider and add DKIM and SPF.
2. Add DMARC with `p=none` and a reporting mailbox.
3. Send test messages to several mailbox providers; check headers for `spf=pass`, `dkim=pass`, `dmarc=pass`.
4. Read DMARC reports for a few weeks; fix unknown senders.
5. Tighten the DMARC policy.

## 6. Sending practices

- Separate transactional and marketing streams.
- Warm up volume gradually on new domains and IPs.
- Collect explicit consent, include a visible unsubscribe link and, for marketing mail, support one-click unsubscribe headers as providers require.
- Remove hard bounces and repeated non-openers; keep complaint rates very low.
- Avoid URL shorteners, misleading subjects and image-only emails; include plain text parts.
- Keep the content relevant and expected; send receipts and resets immediately.

## 7. Testing and monitoring

Send to seed addresses at major providers, inspect authentication results in message headers, use the provider's event webhooks for bounces and complaints (verify signatures), alert when bounce or complaint rates rise, and re-test after any DNS or provider change.
