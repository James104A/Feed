/** A storage whose reads and writes both throw, as when the phone blocks Feed from storing anything. */
export function blockedStorage(): Storage {
  const blocked = () => {
    throw new DOMException("The operation is insecure.", "SecurityError")
  }
  return { getItem: blocked, setItem: blocked } as unknown as Storage
}
