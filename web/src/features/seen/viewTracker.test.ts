import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { createViewTracker } from "./viewTracker"

function setup() {
  const clock = manualScheduler()
  const tracker = createViewTracker({
    IntersectionObserver: FakeIntersectionObserver,
    schedule: clock.schedule,
  })
  const element = document.createElement("li")
  const onSeen = vi.fn()
  tracker.watch(element, "item-a", onSeen)
  return { clock, tracker, element, onSeen }
}

beforeEach(() => {
  FakeIntersectionObserver.reset()
})

describe("a card counts as seen after half of it has been on screen for 1 second (FR-01)", () => {
  test("FR-01 one observer per tracker is created with the threshold 0.5", () => {
    const { tracker } = setup()
    tracker.watch(document.createElement("li"), "item-b", vi.fn())
    expect(FakeIntersectionObserver.instances).toHaveLength(1)
    expect(FakeIntersectionObserver.instances[0]?.threshold).toEqual([0.5])
  })

  test("FR-01 the element is observed", () => {
    const { element } = setup()
    expect(FakeIntersectionObserver.instances[0]?.observed.has(element)).toBe(true)
  })

  test("FR-01 a ratio of 0.5 held for 1000 ms calls onSeen once with the item id", () => {
    const { clock, element, onSeen } = setup()
    FakeIntersectionObserver.show(element, 0.5)
    clock.advance(999)
    expect(onSeen).not.toHaveBeenCalled()
    clock.advance(1)
    expect(onSeen).toHaveBeenCalledTimes(1)
    expect(onSeen).toHaveBeenCalledWith("item-a")
  })

  test("FR-01 a ratio of 0.6 followed by 999 ms does not call onSeen", () => {
    const { clock, element, onSeen } = setup()
    FakeIntersectionObserver.show(element, 0.6)
    clock.advance(999)
    expect(onSeen).not.toHaveBeenCalled()
  })

  test("FR-01 a ratio that grows while waiting does not restart the second", () => {
    const { clock, element, onSeen } = setup()
    FakeIntersectionObserver.show(element, 0.5)
    clock.advance(500)
    FakeIntersectionObserver.show(element, 0.9)
    clock.advance(500)
    expect(onSeen).toHaveBeenCalledTimes(1)
  })

  test("FR-01 dropping below 0.5 before 1000 ms cancels it, and a later 0.5 starts a new full second", () => {
    const { clock, element, onSeen } = setup()
    FakeIntersectionObserver.show(element, 0.5)
    clock.advance(600)
    FakeIntersectionObserver.show(element, 0.4)
    clock.advance(600)
    expect(onSeen).not.toHaveBeenCalled()
    FakeIntersectionObserver.show(element, 0.5)
    clock.advance(999)
    expect(onSeen).not.toHaveBeenCalled()
    clock.advance(1)
    expect(onSeen).toHaveBeenCalledTimes(1)
  })

  test("FR-01 a ratio of 0.49 for 5000 ms never calls onSeen", () => {
    const { clock, element, onSeen } = setup()
    FakeIntersectionObserver.show(element, 0.49)
    clock.advance(5000)
    expect(onSeen).not.toHaveBeenCalled()
  })

  test("FR-01 after onSeen the element is unobserved and further entries do nothing", () => {
    const { clock, element, onSeen } = setup()
    const observer = FakeIntersectionObserver.instances[0]
    FakeIntersectionObserver.show(element, 1)
    clock.advance(1000)
    expect(observer?.observed.has(element)).toBe(false)
    observer?.show(element, 1)
    clock.advance(5000)
    expect(onSeen).toHaveBeenCalledTimes(1)
    expect(clock.pending()).toBe(0)
  })

  test("FR-01 each element is timed on its own", () => {
    const { clock, tracker, element, onSeen } = setup()
    const other = document.createElement("li")
    const onOtherSeen = vi.fn()
    tracker.watch(other, "item-b", onOtherSeen)
    FakeIntersectionObserver.show(element, 1)
    clock.advance(400)
    FakeIntersectionObserver.show(other, 1)
    clock.advance(600)
    expect(onSeen).toHaveBeenCalledTimes(1)
    expect(onOtherSeen).not.toHaveBeenCalled()
    clock.advance(400)
    expect(onOtherSeen).toHaveBeenCalledWith("item-b")
  })

  test("FR-01 the function watch returns cancels a pending timer", () => {
    const { clock, tracker, element, onSeen } = setup()
    const other = document.createElement("li")
    const unwatch = tracker.watch(other, "item-b", vi.fn())
    FakeIntersectionObserver.show(element, 1)
    FakeIntersectionObserver.show(other, 1)
    unwatch()
    clock.advance(2000)
    expect(onSeen).toHaveBeenCalledTimes(1)
    expect(clock.pending()).toBe(0)
    expect(FakeIntersectionObserver.instances[0]?.observed.has(other)).toBe(false)
  })

  test("FR-01 disconnect cancels pending timers", () => {
    const { clock, tracker, element, onSeen } = setup()
    FakeIntersectionObserver.show(element, 1)
    tracker.disconnect()
    clock.advance(2000)
    expect(onSeen).not.toHaveBeenCalled()
    expect(clock.pending()).toBe(0)
    expect(FakeIntersectionObserver.instances[0]?.disconnected).toBe(true)
  })

  test("FR-01 without IntersectionObserver watch does nothing and does not throw", () => {
    const clock = manualScheduler()
    const tracker = createViewTracker({ IntersectionObserver: undefined, schedule: clock.schedule })
    const onSeen = vi.fn()
    let unwatch: (() => void) | undefined
    expect(() => {
      unwatch = tracker.watch(document.createElement("li"), "item-a", onSeen)
    }).not.toThrow()
    expect(() => unwatch?.()).not.toThrow()
    expect(() => tracker.disconnect()).not.toThrow()
    clock.advance(5000)
    expect(onSeen).not.toHaveBeenCalled()
    expect(FakeIntersectionObserver.instances).toHaveLength(0)
  })
})
