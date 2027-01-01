// Turns a function that answers Web requests into a Vercel Node function. Vercel's Node runtime hands it a
// request and a response; the answer is written back on the response. The request's method, address and
// Authorization header are all that is passed on.

// Only the address's path and query are read, so its own part is fixed.
const ORIGIN = "https://feed.invalid";

function addressOf(path) {
  try {
    return new URL(path || "/", ORIGIN);
  } catch {
    return new URL("/", ORIGIN); // nothing in it, so the function refuses it
  }
}

module.exports = (answerTo) =>
  async function handler(req, res) {
    const { authorization } = req.headers;
    const headers =
      authorization === undefined ? {} : { Authorization: authorization };
    const answer = await answerTo(
      new Request(addressOf(req.url), { method: req.method, headers }),
    );
    res.statusCode = answer.status;
    answer.headers.forEach((value, name) => res.setHeader(name, value));
    res.end(Buffer.from(await answer.arrayBuffer()));
  };
