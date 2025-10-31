// Init AOS (animations on scroll) if loaded
window.addEventListener("DOMContentLoaded", () => {
  if (window.AOS) AOS.init({ once: true, duration: 700 });

  // Close navbar on link click (mobile)
  document.querySelectorAll(".navbar .nav-link").forEach(a => {
    a.addEventListener("click", () => {
      const el = document.querySelector("#mainNav");
      if (el && el.classList.contains("show")) {
        const collapse = bootstrap.Collapse.getInstance(el) || new bootstrap.Collapse(el);
        collapse.hide();
      }
    });
  });
});
