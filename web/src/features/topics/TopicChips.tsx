// The row of topic chips: "All" first, then one chip per topic with its item count (FR-01). One chip
// is always chosen (INV-02). The row scrolls sideways on a phone without the page scrolling sideways.
// Labels are rendered as plain text (ADR-0006).
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"
import type { TopicChip } from "./chips"

/** The toggle value of "All". It is outside the schema's `^[a-z0-9-]+$` topic ids, so it cannot be one. */
const ALL = "*"

interface TopicChipsProps {
  chips: readonly TopicChip[]
  /** The chosen topic id; null is "All". */
  chosen: string | null
  onChoose: (topicId: string | null) => void
}

export function TopicChips({ chips, chosen, onChoose }: TopicChipsProps) {
  // Radix reports an empty value when the chosen chip is tapped again; ignoring it keeps one chosen.
  function handleValueChange(value: string) {
    if (value === "") return
    onChoose(value === ALL ? null : value)
  }

  return (
    <div role="group" aria-label="Topics" className="overflow-x-auto">
      <ToggleGroup
        type="single"
        variant="outline"
        size="sm"
        spacing={2}
        value={chosen ?? ALL}
        onValueChange={handleValueChange}
        className="w-max flex-nowrap"
      >
        <ToggleGroupItem value={ALL}>All</ToggleGroupItem>
        {chips.map((chip) => (
          <ToggleGroupItem key={chip.id} value={chip.id}>
            {`${chip.label} ${chip.count}`}
          </ToggleGroupItem>
        ))}
      </ToggleGroup>
    </div>
  )
}
