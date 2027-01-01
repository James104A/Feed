# Refresh on demand

Pull down at the top of Feed and let go. That starts the same `refresh` workflow as the timetable, and new stories appear about 3 minutes later. With VoiceOver or a keyboard, use the "Get new stories" button, which is hidden until it is focused. It works only at Feed's Vercel address.

Feed is public, so this needs a passcode, as [ADR-0013](adr/0013-publish-on-vercel-and-keep-keys-in-server-functions.md) decided. You enter it once on each device.

## Set it up (about 10 minutes, once)

You store two values in Vercel. Do not put either one in this repository or in a chat.

1. **Make the passcode.** Open Feed at its Vercel address, pull down, then tap **Make a new passcode**. Save the passcode in your password manager. Copy the `FEED_PASSCODE_HASH` value. Then tap **Keep the passcode on this device**.
2. **Store the hash.** In [Vercel, project `feed`, Settings, Environment Variables](https://vercel.com/james-frauens-projects/feed/settings/environment-variables), add `FEED_PASSCODE_HASH` with the value you copied. Choose the **Production** environment and mark it **Sensitive**.
3. **Make a GitHub token.** Open [GitHub's new token page](https://github.com/settings/personal-access-tokens/new?name=Feed+refresh&description=Lets+Feed+start+its+refresh&expires_in=365&actions=write). Under **Repository access**, choose **Only select repositories** and pick **Feed**. Under **Permissions**, check that **Actions** is **Read and write**, then generate the token.
4. **Store the token.** In the same Vercel page, add `FEED_GITHUB_TOKEN` with the token as its value, for **Production**, marked **Sensitive**.
5. **Publish once.** Vercel gives new values only to new deployments. Open [the refresh workflow](https://github.com/James104A/Feed/actions/workflows/refresh.yml) and choose **Run workflow**, or wait for the next scheduled refresh.

## Later

- **The token expires** on the date you chose. Feed then says that GitHub refused its token. Repeat steps 3 to 5.
- **Lost phone or passcode:** repeat steps 1, 2 and 5. The old passcode stops working. To make a new one in Feed, pull down on a device that has no passcode kept.

## Limits

| Limit | Value | Why |
|---|---|---|
| Between refreshes by hand | 5 minutes | One refresh takes about 3 |
| Refreshes by hand in 24 hours | 40 | Each is one Vercel publish; the free plan allows 100 a day, and the timetable uses up to 36 |
| Wrong passcodes | 20 a minute for each running copy of the function | Slows a guesser down |

A refresh by hand keeps the same daily limits on paid work as a scheduled one, because those are counted in the saved state. If a refresh is already running, Feed waits for that one.
