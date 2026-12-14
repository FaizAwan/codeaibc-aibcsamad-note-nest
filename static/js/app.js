// NoteNest front-end behaviour: mobile drawer, delete confirmations, flash auto-dismiss
document.addEventListener("DOMContentLoaded", function () {
  // --- Mobile sidebar drawer (Android / iOS / small tablets) ---
  var toggle = document.getElementById("menuToggle");
  var sidebar = document.getElementById("sidebar");
  var backdrop = document.getElementById("sidebarBackdrop");

  function closeDrawer() {
    if (!sidebar) return;
    sidebar.classList.remove("open");
    if (backdrop) backdrop.classList.remove("show");
    if (toggle) toggle.setAttribute("aria-expanded", "false");
  }

  if (toggle && sidebar && backdrop) {
    toggle.addEventListener("click", function () {
      var open = sidebar.classList.toggle("open");
      backdrop.classList.toggle("show", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    backdrop.addEventListener("click", closeDrawer);

    // Close the drawer with the Escape key (keyboard users)
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeDrawer();
    });

    // Close the drawer when a navigation link inside it is tapped,
    // so the new page is never hidden behind the open menu.
    sidebar.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", closeDrawer);
    });

    // If the viewport grows past the mobile breakpoint, reset the drawer
    window.addEventListener("resize", function () {
      if (window.innerWidth >= 992) closeDrawer();
    });
  }

  // --- Confirmation before destructive actions ---
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!window.confirm(form.getAttribute("data-confirm"))) {
        e.preventDefault();
      }
    });
  });

  // --- Auto-dismiss flash messages after 5s (Bootstrap is optional: CDN may fail offline) ---
  document.querySelectorAll(".flash-stack .alert").forEach(function (alertEl) {
    setTimeout(function () {
      try {
        if (window.bootstrap && bootstrap.Alert) {
          bootstrap.Alert.getOrCreateInstance(alertEl).close();
        } else {
          alertEl.style.display = "none"; // graceful fallback if Bootstrap didn't load
        }
      } catch (err) {
        alertEl.style.display = "none";
      }
    }, 5000);
  });
});