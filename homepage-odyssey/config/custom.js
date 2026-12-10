// Time-of-day greeting for the greeting widget
(function () {
  function greet() {
    const h = new Date().getHours();
    const part = h < 5 ? "Burning the midnight oil" : h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
    document.querySelectorAll(".information-widget-greeting span").forEach((el) => {
      el.textContent = `${part}, Pac`;
    });
  }
  const obs = new MutationObserver(greet);
  window.addEventListener("load", () => {
    greet();
    obs.observe(document.body, { childList: true, subtree: true });
    setTimeout(() => obs.disconnect(), 5000);
  });
  setInterval(greet, 60 * 1000);
})();
