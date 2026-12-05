import type { ReactNode } from "react"

/**
 * Wraps a text post's card so that a tap anywhere on it expands the post, with no link to follow.
 * Once the post is open the button goes but the wrapper stays, so the card's element is not replaced.
 */
export function ExpandButton({
  title,
  open,
  onExpand,
  children,
}: {
  title: string
  open: boolean
  onExpand: () => void
  children: ReactNode
}) {
  return (
    <div className="relative min-w-0">
      {children}
      {open ? null : (
        <button
          type="button"
          aria-expanded="false"
          aria-label={title}
          onClick={onExpand}
          className="focus-visible:ring-ring/50 absolute inset-0 cursor-pointer rounded-xl outline-none focus-visible:ring-[3px]"
        />
      )}
    </div>
  )
}

/** An expanded text post: its text as plain text (INV-01 of SLICE-002), and the thread on old Reddit. */
export function ExpandedText({ body, threadHref }: { body: string; threadHref: string }) {
  return (
    <>
      <p className="text-muted-foreground min-w-0 text-sm break-words whitespace-pre-line">{body}</p>
      <a
        href={threadHref}
        target="_blank"
        rel="noopener noreferrer"
        className="text-primary w-fit text-sm font-medium underline-offset-4 hover:underline"
      >
        View thread
      </a>
    </>
  )
}
