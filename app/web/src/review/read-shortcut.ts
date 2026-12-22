export type Shortcut = 'previous' | 'next' | 'save' | 'approve';

const shortcuts: Readonly<Record<string, Shortcut>> = { k: 'previous', j: 'next', s: 'save', a: 'approve' };
const typingTags = /^(INPUT|TEXTAREA|SELECT|DIALOG|WAR-TEXT-BOX|WAR-TEXT-AREA|WAR-SELECT)$/;

/** The command a key press asks for; nothing while a person is typing or a dialog is open. */
export function readShortcut(event: KeyboardEvent): Shortcut | null {
  if (event.ctrlKey || event.metaKey || event.altKey || event.repeat || event.defaultPrevented) return null;
  const isTyping = event
    .composedPath()
    .some((node) => node instanceof HTMLElement && (typingTags.test(node.tagName) || node.isContentEditable));
  return isTyping ? null : (shortcuts[event.key.toLowerCase()] ?? null);
}
