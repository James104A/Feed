/** What each list row is, top to bottom: a story title of `items` or, for any other row, its text (the divider). */
export function listRows(container: HTMLElement, items: { title: string }[]): string[] {
  return Array.from(container.querySelectorAll("li")).map((row) => {
    const text = row.textContent ?? ""
    return items.find((item) => text.includes(item.title))?.title ?? text
  })
}
