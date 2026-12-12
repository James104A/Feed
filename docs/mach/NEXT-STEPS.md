# Feed: go-live guide

_Last updated 2026-12-05._ Everything below can be done from the GitHub app or Safari on your iPad. It takes about 30 minutes, most of it the Anthropic and Reddit sign-ups.

## Where things stand

- **Merged:** Epic 1 (live feed, refresh and publish), Epic 2 (dedupe, Claude's "why", ranking), most of Epic 3 (new-first, keep your place, topic chips, broken-feed banner), Reddit, and three rounds of hardening. The last of them keeps your keys and GitHub's write token away from any step that handles outside content.
- **Still in the factory, will land after you go live:** Reddit text posts (013), settings-file checks (014), pictures (015), dark mode and visit stats (016), back-within-30-minutes (SLICE-028), follow-ups (019) and a flaky-test fix (025). Merging them later needs nothing from you except the usual sign-offs.

## If you start a new Claude Code session on this repo

MACH 0.50 is no longer stored in the repo. A fresh cloud session needs it reinstalled once (it takes about 2 minutes; Claude can do it for you). Just say "reinstall MACH", or:

```
git clone --depth 1 --branch v0.50.8 https://github.com/swiftj/mach-harness /tmp/mach && (cd /tmp/mach && VERSION=release make mach-linux) && /tmp/mach/apps/mach/bin/mach-linux-amd64 install
```

MACH's tickets and work-in-progress also live only on the machine (`.factory/`), as before.

## Steps

1. **Make the repo public** (free GitHub Pages needs it). GitHub → your **Feed** repo → **Settings → General**, scroll to the bottom → **Change visibility → Public**.
   - Nothing secret is in the repo. Keys live only in GitHub Secrets (step 4), and CI scans every push for leaked secrets.
2. **Turn on leak protection:** **Settings → Code security** → enable **Secret scanning** and **Push protection**.
3. **Turn on Pages:** **Settings → Pages** → *Build and deployment* → Source: **GitHub Actions**.
4. **Add your Anthropic key** (for Claude's "why read this" and ranking):
   1. In Safari, go to console.anthropic.com → **API Keys → Create Key** and copy it.
   2. **Billing → Limits** → set a monthly limit of **$5**.
   3. In GitHub: **Settings → Secrets and variables → Actions → New repository secret**. Name `ANTHROPIC_API_KEY`, value: the key.
5. **Reddit keys (optional, but Reddit usually blocks GitHub's servers without them):**
   1. reddit.com/prefs/apps → **create another app** → choose **script**. Any name; redirect URI `http://localhost:8080`.
   2. Copy the ID under the app name and the **secret**.
   3. Add two repository secrets, `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET`.
   4. If Reddit asks for approval, request personal, non-commercial use.
   - Skip this step and Feed still works: subreddits use their public feed when Reddit allows it, and show as "failing" when it doesn't.
6. **Merge to `main`.** GitHub only runs the 30-minute schedule from the default branch. Tell me "open the pull request to main", and I'll open it from `claude/magical-wright-tqv6w8`. Then, in the GitHub app: **Pull requests → open it → Merge**.
7. **Run the first refresh by hand:** **Actions → refresh → Run workflow** (branch `main`).
8. **Check the first run** (about 3 minutes). Tap into it. These five jobs should all be green:
   - **guard**: decides it's due (a hand-started run always is).
   - **refresh**: builds the feed and page.
   - **save**: saves the feed's memory to a new `data` branch. *This is the step the tests couldn't prove off GitHub.* If it's red, copy me its log.
   - **publish**: puts the site live. Its summary shows your Pages address, something like `https://james104a.github.io/feed/`.
   - **keepalive** is skipped on most runs. That's normal.

   Then also:
   - Open **Code → branches** and confirm a `data` branch exists.
   - Open **Actions → ci**. The latest run should be green.
   - Start **Run workflow** twice in quick succession. The second should wait as *queued* until the first finishes, never both running at once.
9. **On your iPhone:** open the Pages address in Safari → **Share → Add to Home Screen**. Put the icon exactly where Instagram or Reddit was, and move those apps to a folder on the last page.

10. **Once Reddit text posts land (013), one iPhone check:** tap "View thread" on a Reddit text post. It should open old.reddit.com in Safari, not the Reddit app. If it opens the app, tell me and the link gets removed.

After that, Feed refreshes itself about every 30 minutes from 6am to midnight Eastern. If something looks off, the status line at the top says when it last updated and how many sources are failing; tap it to see which.
