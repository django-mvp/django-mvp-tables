/* The +N badge of a BadgesColumn opens a popover listing every item. A popover
   sits in the top layer, out of the table's scrolling region, so it is placed
   here under the badge that opened it and kept on the screen. Scrolling closes
   it rather than leaving it behind. PROTOTYPE. */
(() => {
  if (window.mvpBadgesPopover) return;
  window.mvpBadgesPopover = true;

  function place(popover, invoker) {
    const r = invoker.getBoundingClientRect();
    const gap = 6;
    const margin = 8;
    const w = popover.offsetWidth;
    const h = popover.offsetHeight;
    let left = r.left;
    if (left + w > window.innerWidth - margin) left = window.innerWidth - margin - w;
    left = Math.max(margin, left);
    let top = r.bottom + gap;
    if (top + h > window.innerHeight - margin) top = Math.max(margin, r.top - gap - h);
    popover.style.left = `${left}px`;
    popover.style.top = `${top}px`;
  }

  document.addEventListener(
    "toggle",
    (event) => {
      const popover = event.target;
      if (!(popover instanceof HTMLElement) || !popover.classList.contains("mvp-badges-popover")) return;
      if (event.newState !== "open") return;
      const invoker = document.querySelector(`[popovertarget="${popover.id}"]`);
      if (invoker) place(popover, invoker);
    },
    true,
  );

  document.addEventListener(
    "scroll",
    (event) => {
      if (event.target instanceof Element && event.target.closest(".mvp-badges-popover")) return;
      document.querySelectorAll(".mvp-badges-popover:popover-open").forEach((p) => p.hidePopover());
    },
    true,
  );
})();
