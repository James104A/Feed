// The relay as a Vercel function (SLICE-039, FR-20). It holds no key and reads no setting (INV-08). The
// publishing script bundles it with the relay's sources.
const { default: relay } = require("../../api/relay.ts");
const nodeFunction = require("./node-function.cjs");

module.exports = nodeFunction((request) => relay.fetch(request));
