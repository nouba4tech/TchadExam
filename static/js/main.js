document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.querySelector(".nav-toggle");
  var links = document.querySelector("#nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", function () {
      var isOpen = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!isOpen));
      links.classList.toggle("is-open", !isOpen);
    });

    links.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        toggle.setAttribute("aria-expanded", "false");
        links.classList.remove("is-open");
      }
    });
  }

  // Ferme les menus déroulants de l'en-tête au clic extérieur.
  document.addEventListener("click", function (event) {
    document.querySelectorAll(".nav-menu[open]").forEach(function (menu) {
      if (!menu.contains(event.target)) menu.removeAttribute("open");
    });
  });

  var languageSelect = document.querySelector("#language-select");
  if (languageSelect) {
    languageSelect.addEventListener("change", function () {
      languageSelect.form.submit();
    });
  }
});
