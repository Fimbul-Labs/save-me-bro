# Email
Last reviewed: 2026-12-22   Sources: NCSC Top tips for staying secure online: Protect your accounts (v2.0, 2026); NCSC Setting up 2-Step Verification; NCSC Hacked accounts (respond and recover); NIST SP 800-63B-4 sec. 3.1.1.2; ENISA Cyber Hygiene

## Why it matters
The email account is the key to almost every other account, because "forgot
password" links go there. Someone who controls the email can take over the
rest. That is why it comes first.

## Before you start
Time and what you need: About 15 minutes. Have ready: the phone, paper and a pen.
Rule 2 applies before changing the email password or turning on two-step login.
If the user pasted their password in the chat, your reply still says, in
that same reply, what the new one must be: a long passphrase (three or more
random words), used nowhere else, typed only on the real site, never here.
1. Ask the user to open the email account's security or account settings
   (often called "Security", "Account" or "Sign-in & security") and find the
   recovery details: a recovery phone number and a recovery email address.
2. Ask them to check that the recovery phone is their current number and the
   recovery email is another address they can still open. They should not tell
   you the number or address, only whether it is right.
3. If the service offers backup or recovery codes, they print them or write them
   on paper and keep them at home with important papers. Do not ask where.
4. Wait for "done" before any step below.

## Steps
One instruction per message. Ask what they see before the next one.
1. **Unique password.** If the email password is used anywhere else, or is
   short, change it to a long passphrase: three or more random words, at least
   15 characters in total. A password manager can create and store it (see
   `passwords.md`). It must not be used on any other account.
2. **Two-step login.** Turn on the extra sign-in check. Follow `mfa.md`
   (recovery first, then the strongest method the user will keep).
3. **Recovery details.** Already done in "Before you start". Confirm again if
   anything changed.
4. **Forwarding and filters.** In the settings, look for "forwarding",
   "filters" or "rules". Anything the user did not set up themselves, such as
   mail forwarded to an unknown address, or rules that delete or hide mail,
   should be removed. Criminals use these to read mail and hide warnings.
5. **Signed-in devices.** Look for a list of devices or sessions signed in to
   the account ("devices", "recent activity", "where you're signed in"). Sign
   out any device the user does not recognize. If they think someone else is
   already in the account, that is an incident: SKILL.md rule 10.
6. **Security alerts.** If the service sends a security alert, check it by
   opening the app or typing the address yourself, not through a link in the
   alert.

## Check it worked
- Ask the user to sign out on one device and sign back in. They should be asked
  for the new password and the second step.
- Confirm in plain words: "Your email now needs your password and your phone,
  and you have a way back in if you lose the phone."

## Common problems
- **They do not know their current password.** Use the provider's official
  "forgot password" process. Never guess or work around it (rule 11).
- **Recovery phone is an old number.** Update it first, before anything else.
- **Several email accounts.** Start with the one used for banking and shopping.
  Do the others later.
- **Account shared with a partner or family member.** Suggest each person has
  their own account. Do not help access an account that is not theirs.

## Good enough vs. better
- Good enough: a unique long password, text-message codes, recovery details
  current.
- Better: a passkey or authenticator app as second step, recovery codes on
  paper at home, forwarding rules and devices checked twice a year.
