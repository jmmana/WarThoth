type ElementOptions = {
  className?: string;
  text?: string;
  attributes?: Record<string, string>;
  onClick?: (event: MouseEvent) => void;
};

type ElementOf<K extends string> = K extends keyof HTMLElementTagNameMap ? HTMLElementTagNameMap[K] : HTMLElement;

/** Creates an element; text always goes through `textContent`. */
export function createElement<K extends string>(tag: K, options: ElementOptions = {}, children: Node[] = []): ElementOf<K> {
  const element = document.createElement(tag);
  if (options.className) element.className = options.className;
  if (options.text !== undefined) element.textContent = options.text;
  for (const [name, value] of Object.entries(options.attributes ?? {})) element.setAttribute(name, value);
  if (options.onClick) element.addEventListener('click', options.onClick as EventListener);
  element.append(...children);
  return element as ElementOf<K>;
}
