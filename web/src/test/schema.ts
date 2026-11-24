import Ajv2020 from "ajv/dist/2020"
import feedSchema from "../../../contracts/feed.schema.json"

// ADR-0010 / ADR-0011: test fixtures are validated against the feed.json contract.
// Formats are not checked (no ajv-formats), as ADR-0011 decides.
const ajv = new Ajv2020({ strict: false, validateFormats: false, allErrors: true })
const validateFeed = ajv.compile(feedSchema)

/** Returns the schema violations of a feed.json value; an empty list means it is valid. */
export function feedSchemaErrors(value: unknown): string[] {
  if (validateFeed(value)) return []
  return (validateFeed.errors ?? []).map((error) => `${error.instancePath || "/"} ${error.message}`)
}
