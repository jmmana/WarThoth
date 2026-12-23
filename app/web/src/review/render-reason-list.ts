import type { Reason } from '../api/types';
import { createElement } from '../dom/create-element';
import { describeReason } from './describe-reason';

/** The review reasons in plain words; choosing one goes to its field. */
export function renderReasonList(reasons: Reason[], onChoose: (path: string) => void): HTMLElement {
  if (!reasons.length) {
    return createElement('p', { className: 'rv-muted', text: 'Las comprobaciones automáticas no encontraron problemas.' });
  }
  const items = reasons.map((reason) => {
    const { text, path } = describeReason(reason);
    return createElement('li', {}, [
      path === null
        ? createElement('span', { text })
        : createElement('button', { className: 'rv-reason', text, attributes: { type: 'button' }, onClick: () => onChoose(path) }),
    ]);
  });
  return createElement('div', { className: 'rv-reasons' }, [
    createElement('h3', { text: `Para revisar (${reasons.length})` }),
    createElement('ul', {}, items),
  ]);
}
