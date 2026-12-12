// The relay as a Vercel function (SLICE-039, FR-20). Vercel's Node runtime hands it a request and a response;
// this turns the request into the Web request the relay answers and writes the relay's answer back.
// It holds no key and reads no setting (INV-08). The publishing script bundles it with the relay's sources.
const { default: relay } = require("../../api/relay.ts")

// The relay reads only the method and the query of a request, so the address's own part is fixed.
const ORIGIN = "https://feed.invalid"

function addressOf(path) {
  try {
    return new URL(path || "/", ORIGIN)
  } catch {
    return new URL("/", ORIGIN) // no link in it, so the relay refuses it
  }
}

module.exports = async function handler(req, res) {
  const request = new Request(addressOf(req.url), { method: req.method })
  const answer = await relay.fetch(request)
  res.statusCode = answer.status
  answer.headers.forEach((value, name) => res.setHeader(name, value))
  res.end(Buffer.from(await answer.arrayBuffer()))
}
