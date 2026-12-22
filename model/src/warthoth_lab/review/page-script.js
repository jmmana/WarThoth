"use strict";
/** Find the first match. */
const select = (query) => document.querySelector(query);
/** Find every match. */
const selectAll = (query) => Array.from(document.querySelectorAll(query));
const items = selectAll(".item");
const detail = select("#detail");
let model = document.body.dataset.start;
let filter = "all";
let current = 0;
let zoom = 1;

/** List the invoices the filter lets through. */
function listVisibleItems() {
  return items.filter((item) => !item.parentElement.hidden);
}

/** Show only the chosen model. */
function showModel() {
  select("#model").value = model;
  selectAll(".state, .panel").forEach((node) => { node.hidden = node.dataset.model !== model; });
  selectAll(".pick").forEach((node) => node.setAttribute("aria-pressed", String(node.dataset.model === model)));
}

/** Size the pages to the zoom. */
function applyZoom() {
  detail.querySelectorAll(".pages img").forEach((image) => { image.style.width = `${zoom * 100}%`; });
}

/** Show the place in the filtered list. */
function showPosition() {
  const visible = listVisibleItems();
  const index = visible.indexOf(items[current]);
  select("#position").textContent = visible.length ? `${index + 1} de ${visible.length}` : `0 de ${items.length}`;
}

/** Show the detail of one invoice. */
function showInvoice(number) {
  current = number;
  const template = select(`template[data-invoice="${number}"]`);
  detail.replaceChildren(template.content.cloneNode(true));
  items.forEach((item, index) => item.setAttribute("aria-current", String(index === number)));
  const list = select("#list");
  const box = items[number].parentElement;
  if (box.offsetTop < list.scrollTop || box.offsetTop + box.offsetHeight > list.scrollTop + list.clientHeight) {
    list.scrollTop = box.offsetTop;
  }
  detail.querySelectorAll(".pick").forEach((button) => button.addEventListener("click", () => {
    model = button.dataset.model;
    applyFilter(true);
  }));
  detail.querySelectorAll(".pages img").forEach((image) => image.addEventListener("click", () => {
    zoom = zoom > 1 ? 1 : 2;
    applyZoom();
  }));
  showModel();
  applyZoom();
  showPosition();
}

/** Filter the list for the chosen model. */
function applyFilter(shouldKeepCurrent) {
  items.forEach((item) => {
    const flags = item.querySelector(`.state[data-model="${model}"]`).dataset.flags.split(" ");
    item.parentElement.hidden = filter !== "all" && !flags.includes(filter);
  });
  selectAll("[data-filter]").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
  });
  const visible = listVisibleItems();
  select("#nothing").hidden = visible.length > 0;
  detail.hidden = visible.length === 0;
  showModel();
  // Switching model on an open invoice keeps it, even if the filter no longer lists it.
  if (shouldKeepCurrent || visible.includes(items[current])) {
    detail.hidden = false;
    select("#nothing").hidden = true;
    showPosition();
  } else if (visible.length) {
    showInvoice(items.indexOf(visible[0]));
  } else {
    showPosition();
  }
}

/** Move to the previous or next listed invoice. */
function moveBy(step) {
  const visible = listVisibleItems();
  if (!visible.length) return;
  const numbers = visible.map((item) => items.indexOf(item));
  const target = step > 0 ? numbers.find((number) => number > current) : numbers.reverse().find((number) => number < current);
  if (target !== undefined) showInvoice(target);
}

items.forEach((item, number) => item.addEventListener("click", () => showInvoice(number)));
select("#model").addEventListener("change", (event) => { model = event.target.value; applyFilter(false); });
selectAll("[data-filter]").forEach((button) => button.addEventListener("click", () => {
  filter = button.dataset.filter;
  applyFilter(false);
}));
select("#previous").addEventListener("click", () => moveBy(-1));
select("#next").addEventListener("click", () => moveBy(1));
select("#zoom-in").addEventListener("click", () => { zoom = Math.min(zoom + 0.5, 4); applyZoom(); });
select("#zoom-out").addEventListener("click", () => { zoom = Math.max(zoom - 0.5, 0.5); applyZoom(); });
select("#zoom-reset").addEventListener("click", () => { zoom = 1; applyZoom(); });
document.addEventListener("keydown", (event) => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.target.tagName === "SELECT") return;
  if (event.key === "ArrowRight") moveBy(1);
  else if (event.key === "ArrowLeft") moveBy(-1);
  else return;
  event.preventDefault();
  select("#review").scrollIntoView();
});
showInvoice(0);
applyFilter(true);
