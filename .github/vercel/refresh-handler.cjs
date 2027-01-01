// Pull down to refresh as a Vercel function, at /api/refresh (ADR-0013). Its two values are stored only in
// Vercel's settings for the project and are read here when it runs; none is in the bundle.
const { refresh } = require("../../api/refresh.ts");
const nodeFunction = require("./node-function.cjs");

module.exports = nodeFunction((request) =>
  refresh(request, {
    passcodeHash: process.env.FEED_PASSCODE_HASH,
    githubToken: process.env.FEED_GITHUB_TOKEN,
  }),
);
