(() => {
  const section = document.querySelector(".home-perspectives");
  if (!section) return;
  const stage = section.querySelector(".home-stage");
  const scroller = document.querySelector('[data-testid="stMain"]');
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let frame = 0;

  function render() {
    frame = 0;
    if (!section.isConnected) {
      scroller?.removeEventListener("scroll", queue);
      window.removeEventListener("scroll", queue);
      window.removeEventListener("resize", queue);
      reduced.removeEventListener("change", queue);
      observer.disconnect();
      return;
    }
    const top = (scroller?.getBoundingClientRect().top ?? 0) - section.getBoundingClientRect().top;
    const distance = Math.max(1, section.offsetHeight - stage.offsetHeight);
    const progress = reduced.matches ? 1 : Math.min(1, Math.max(0, (top + distance * 0.22) / distance));
    stage.style.setProperty("--spread", progress.toFixed(3));
  }

  function queue() {
    if (!frame) frame = requestAnimationFrame(render);
  }

  const observer = new MutationObserver(() => {
    if (!section.isConnected) queue();
  });
  observer.observe(document.body, { childList: true, subtree: true });
  scroller?.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  reduced.addEventListener("change", queue);
  queue();
})();
