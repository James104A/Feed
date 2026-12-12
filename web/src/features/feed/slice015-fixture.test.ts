import slice015Fixture from "../../../e2e/fixtures/feed-slice015.json"
import { feedSchemaErrors } from "@/test/schema"

// FR-01, AC-01 (ADR-0010, ADR-0011): the fixture the AC-01 Playwright spec serves is a feed the
// contract allows, so a contract change that breaks it fails the web tests.
describe("the slice's e2e fixture matches the feed.json contract", () => {
  test("web/e2e/fixtures/feed-slice015.json validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(slice015Fixture)).toEqual([])
  })
})
