document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("[data-lesson-complete]").forEach(function (button) {
    button.addEventListener("click", function () {
      button.setAttribute("aria-pressed", "true");
      button.textContent = "Leçon terminée";
    });
  });
});
