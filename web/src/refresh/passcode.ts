// The passcode that guards on-demand refreshes (ADR-0013). Feed makes it on the reader's device; Vercel
// stores only its salted hash. The page and the server function share this file, so both read a passcode
// the same way. It is always 125 random bits, so one SHA-256 is enough: there is nothing to guess from.

/** Crockford's base 32: no i, l, o or u, which are easily misread. */
const ALPHABET = "0123456789abcdefghjkmnpqrstvwxyz"
const PASSCODE_CHARS = 25
const GROUP_CHARS = 5
const SALT_BYTES = 16
/** The longest text read as a passcode, so nothing sent from outside is worked on for long. */
const MAX_TYPED_CHARS = 100
const HASH_FORMAT = /^v1\.([0-9a-f]{32})\.([0-9a-f]{64})$/

/** What was typed as the 25 plain characters, forgiving case, spaces, dashes and look-alikes; null if it cannot be one. */
export function readPasscode(typed: string): string | null {
  if (typed.length > MAX_TYPED_CHARS) return null
  const plain = typed
    .toLowerCase()
    .replace(/[\s\u2010-\u2015-]/g, "")
    .replace(/o/g, "0")
    .replace(/[il]/g, "1")
  if (plain.length !== PASSCODE_CHARS) return null
  return Array.from(plain).every((char) => ALPHABET.includes(char)) ? plain : null
}

/** A new random passcode, in five groups of five. */
export function makePasscode(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(PASSCODE_CHARS))
  const chars = Array.from(bytes, (byte) => ALPHABET.charAt(byte & 31)).join("")
  return (chars.match(new RegExp(`.{${GROUP_CHARS}}`, "g")) ?? []).join("-")
}

function toHex(bytes: Uint8Array): string {
  return Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("")
}

async function digest(salt: string, passcode: string): Promise<string> {
  const text = new TextEncoder().encode(`${salt}.${passcode}`)
  return toHex(new Uint8Array(await crypto.subtle.digest("SHA-256", text)))
}

/** The value to store in Vercel for `passcode`: "v1.<salt>.<hash>". */
export async function hashPasscode(passcode: string): Promise<string> {
  const salt = toHex(crypto.getRandomValues(new Uint8Array(SALT_BYTES)))
  return `v1.${salt}.${await digest(salt, readPasscode(passcode) ?? "")}`
}

export function isPasscodeHash(stored: string): boolean {
  return HASH_FORMAT.test(stored)
}

/** Whether `typed` is the passcode `stored` was made from, compared in constant time. */
export async function passcodeMatches(typed: string, stored: string): Promise<boolean> {
  const passcode = readPasscode(typed)
  const [, salt, expected] = HASH_FORMAT.exec(stored) ?? []
  if (passcode === null || salt === undefined || expected === undefined) return false
  const actual = await digest(salt, passcode)
  let difference = 0
  for (let at = 0; at < expected.length; at++) difference |= actual.charCodeAt(at) ^ expected.charCodeAt(at)
  return difference === 0
}
