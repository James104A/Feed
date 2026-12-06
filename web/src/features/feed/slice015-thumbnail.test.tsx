import { fireEvent, render, screen } from "@testing-library/react"
import { makeItem } from "@/test/feedFixture"
import type { FeedItem } from "./feed"
import { pictureOf } from "./picture"
import { Thumbnail } from "./Thumbnail"

const PICTURE = "https://example.com/a.jpg"
const LONGEST = `https://example.com/${"a".repeat(2048 - "https://example.com/".length)}`

// The cases below send values the contract forbids, on purpose, to see them refused at run time.
function itemWithImage(image: unknown) {
  return { ...makeItem(), image } as FeedItem
}

// SLICE-015 FR-01 (R1): the page uses an item's picture only when it is an absolute http(s) link.
describe("pictureOf (FR-01, FR-03)", () => {
  test.each([
    ["an https link", PICTURE],
    ["an http link", "http://example.com/a.jpg"],
    ["a link with a query", "https://example.com/a.jpg?w=640&s=abc"],
    ["a link of exactly 2048 characters", LONGEST],
  ])("returns %s unchanged", (_name, image) => {
    expect(pictureOf(itemWithImage(image))).toBe(image)
  })

  test.each([
    ["a javascript link", "javascript:alert(1)"],
    ["an uppercase javascript link", "JAVASCRIPT:alert(1)"],
    ["a data link", "data:image/png;base64,AAAA"],
    ["an ftp link", "ftp://example.com/a.jpg"],
    ["a root-relative link", "/a.jpg"],
    ["a path-relative link", "a.jpg"],
    ["a scheme-relative link", "//example.com/a.jpg"],
    ["an empty string", ""],
    ["a link with no host", "https://"],
    ["a link of 2049 characters", `${LONGEST}b`],
    ["null", null],
    ["undefined", undefined],
    ["a number", 5],
    ["an object", { url: PICTURE }],
    ["a list", [PICTURE]],
  ])("returns null for %s", (_name, image) => {
    expect(pictureOf(itemWithImage(image))).toBeNull()
  })

  test("returns null for an item with no image field", () => {
    expect(pictureOf(makeItem())).toBeNull()
  })
})

// SLICE-015 FR-01, INV-03: the picture is a lazy, decorative image inside a box of fixed shape.
describe("Thumbnail with a picture (FR-01, INV-03)", () => {
  test("renders a lazy, async-decoded image with empty alt text and that source", () => {
    const { container } = render(<Thumbnail picture={PICTURE} topic="ai" topicLabel="AI" />)

    const image = container.querySelector("img")
    expect(image).not.toBeNull()
    expect(image).toHaveAttribute("src", PICTURE)
    expect(image).toHaveAttribute("loading", "lazy")
    expect(image).toHaveAttribute("decoding", "async")
    expect(image).toHaveAttribute("alt", "")
    expect(container.querySelector("[data-topic]")).toBeNull()
  })

  test("puts the image in a box with a fixed aspect ratio that has no size of its own", () => {
    const { container } = render(<Thumbnail picture={PICTURE} topic="ai" topicLabel="AI" />)

    const box = container.querySelector("img")?.parentElement
    expect(box).toHaveClass("aspect-video")
    expect(box).not.toHaveAttribute("style")
    expect(container.querySelector("img")).not.toHaveAttribute("width")
    expect(container.querySelector("img")).not.toHaveAttribute("height")
  })
})

// SLICE-015 FR-03, INV-03: a picture that fails to load leaves the topic placeholder in the same box.
describe("Thumbnail when the picture fails (FR-03, INV-03)", () => {
  test("replaces the image with the topic placeholder inside the same box", () => {
    const { container } = render(<Thumbnail picture={PICTURE} topic="ai" topicLabel="AI" />)
    const box = container.firstElementChild
    const image = container.querySelector("img")
    expect(image).not.toBeNull()
    expect(box).toContainElement(image)

    fireEvent.error(image as HTMLImageElement)

    expect(container.querySelector("img")).toBeNull()
    expect(container.firstElementChild).toBe(box)
    expect(box).toHaveClass("aspect-video")
    const placeholder = container.querySelector('[data-topic="ai"]')
    expect(placeholder).not.toBeNull()
    expect(box).toContainElement(placeholder as HTMLElement)
  })
})

// SLICE-015 FR-03 (R3): an item with no picture shows its topic's placeholder at once.
describe("Thumbnail with no picture (FR-03, INV-03)", () => {
  test("shows the placeholder at once, in a box of the same fixed shape, with no image", () => {
    const { container } = render(<Thumbnail picture={null} topic="ai" topicLabel="AI" />)

    expect(container.querySelector("img")).toBeNull()
    const placeholder = container.querySelector('[data-topic="ai"]')
    expect(placeholder).not.toBeNull()
    expect(container.firstElementChild).toHaveClass("aspect-video")
    expect(container.firstElementChild).toContainElement(placeholder as HTMLElement)
  })

  test("marks the placeholder hidden from assistive technology and shows the label's first letter", () => {
    const { container } = render(<Thumbnail picture={null} topic="steelers" topicLabel="Steelers" />)

    const placeholder = container.querySelector('[data-topic="steelers"]')
    expect(placeholder).toHaveAttribute("aria-hidden", "true")
    expect(placeholder).toHaveTextContent(/^S$/)
  })

  test("leaves the link's name and the card's text queries unchanged", () => {
    render(
      <a href="https://example.com/story">
        <Thumbnail picture={null} topic="ai" topicLabel="AI" />
        <h2>A story title</h2>
      </a>,
    )

    expect(screen.getByRole("link", { name: "A story title" })).toBeInTheDocument()
    expect(screen.getByText("A story title")).toBeInTheDocument()
  })
})
