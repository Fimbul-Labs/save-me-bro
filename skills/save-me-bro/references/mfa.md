# Two-step login (MFA)
Last reviewed: 2026-12-22   Sources: NCSC Setting up 2-Step Verification (2SV); NCSC Top tips for staying secure online: Protect your accounts and Protect your devices (v2.0, 2026); EFF SSD How to: Enable Two-factor Authentication; NIST SP 800-63B-4 sec. 3.1.3.3 and 3.2.5; ENISA Cyber Hygiene; CISA Secure Our World: Turn On MFA

## Why it matters
With two-step login, a stolen password is not enough: the criminal also needs
the user's phone or key. It stops most account takeovers. Names the user may
see: two-step verification, 2-step, two-factor, 2FA, MFA, passkey.

## Before you start
Time and what you need: About 10 minutes per account. Have ready: the phone, paper and a pen for the recovery codes.
Rule 2 applies. Your first reply asks this question, both parts together, and
you wait for "yes" to both before the enabling step: "Have you checked your
recovery phone and email, and have you saved the backup codes on paper? (If
the service shows codes only during setup, have paper ready and write them
down the moment they appear, before finishing.)" Details:
1. Recovery details on the account are current (recovery phone and email).
2. When the service offers backup or recovery codes, the user saves them before
   or right after turning the feature on: printed or written on paper, kept at
   home with important papers. Not in a photo, not in email, not in this chat.
   Do not ask where they are kept.
3. If possible, add a second way in as well, such as a second trusted device.
4. Warn before any screenshot: never capture the QR code shown during setup, or
   any codes (rule 1).
5. Once both are confirmed, give the enabling step in that same reply.

## Steps
Order of strength, strongest first. Pick the strongest one the user will keep.
1. **Passkey or security key.** Strongest; cannot be tricked by fake websites.
   A passkey uses the phone or computer's screen lock. A security key is a small
   device bought separately.
2. **Authenticator app.** An app that shows a new six-digit code every 30
   seconds. Install it only from the phone's official app store. Suggest one
   that can back up its codes, so a lost phone does not lock them out.
3. **Text message (SMS) codes.** The weakest kind, but far better than nothing.
   If it is the only option, use it, and protect the phone number
   (`money-identity.md`, number lock).
4. **None.** Avoid where possible.

Accounts in order: email, bank, the password manager's account, the main cloud
account (photos, files), social media. For each: find the security settings,
look for "two-step", "2-step verification" or "two-factor", follow the
service's own setup, save the codes, then test.

## Never share a code
A real bank, company or government agency will never ask the user to read out, forward
or type in a code for a sign-in they did not start themselves. If anyone asks
for a code, it is a scam. Do not approve a sign-in request on the phone that
the user did not start.

## Prepare for losing the phone
Backup codes still work if the phone is lost, so this is the preparation:
1. Recovery codes for important accounts on paper at home, kept current.
2. The lost-device feature on (`devices.md`), so the phone can be locked or
   erased from elsewhere.
3. A second way in where the service allows it, such as a second trusted
   device, or an authenticator app that backs up its codes.

## Before changing or giving away a phone
1. Check recovery codes are on paper and current.
2. If an authenticator app is used, move or back up its codes to the new phone
   using the app's own transfer feature, and check sign-in works on the new
   phone before wiping the old one.
3. Keep the old phone until all important accounts work with the new one.

## Check it worked
- Sign out, sign back in: the second step is asked for.
- Confirm: "Your bank account now needs your phone as well as your password."

## Common problems
- **Already lost the phone with the authenticator app.** That is an incident
  (SKILL.md rule 10): point to the saved recovery codes, or each service's
  official recovery process, and nothing more.
- **Stuck at the QR code.** Ask them to describe the screen in words instead of
  sending a picture of it.
- **Codes do not arrive by text.** Check signal and that the phone number on
  the account is current.

## Good enough vs. better
- Good enough: text-message codes on email and bank, recovery codes on paper.
- Better: passkeys or an authenticator app on all important accounts.
