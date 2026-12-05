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

  // Mot de passe : afficher/masquer et proposition d'un mot de passe sûr.
  var passwordField = document.querySelector("[data-password-field]");
  if (passwordField) {
    var toggleButton = document.querySelector("[data-toggle-password]");
    var generateButton = document.querySelector("[data-generate-password]");
    var copyButton = document.querySelector("[data-copy-password]");
    var setVisible = function (visible) {
      passwordField.type = visible ? "text" : "password";
      if (toggleButton) toggleButton.setAttribute("aria-pressed", String(visible));
    };
    if (toggleButton) {
      toggleButton.addEventListener("click", function () {
        setVisible(passwordField.type === "password");
      });
    }
    var generatePassword = function () {
      // Sans caractères ambigus (0/O, 1/l/I) pour pouvoir le recopier facilement.
      var sets = ["ABCDEFGHJKLMNPQRSTUVWXYZ", "abcdefghijkmnopqrstuvwxyz", "23456789", "!@#$%*?-_"];
      var all = sets.join("");
      var random = new Uint32Array(16);
      window.crypto.getRandomValues(random);
      var chars = sets.map(function (set, i) { return set[random[i] % set.length]; });
      for (var i = sets.length; i < 16; i++) chars.push(all[random[i] % all.length]);
      var order = new Uint32Array(chars.length);
      window.crypto.getRandomValues(order);
      for (var j = chars.length - 1; j > 0; j--) {
        var k = order[j] % (j + 1);
        var tmp = chars[j]; chars[j] = chars[k]; chars[k] = tmp;
      }
      return chars.join("");
    };
    if (generateButton) {
      generateButton.addEventListener("click", function () {
        passwordField.value = generatePassword();
        setVisible(true);
        passwordField.dispatchEvent(new Event("input", { bubbles: true }));
        if (copyButton) copyButton.hidden = false;
      });
    }
    if (copyButton && navigator.clipboard) {
      copyButton.addEventListener("click", function () {
        navigator.clipboard.writeText(passwordField.value).then(function () {
          copyButton.querySelector("span").textContent = copyButton.dataset.copied || "Copié";
        });
      });
    }
  }

  // « Voir plus » : n'affiche que les premiers éléments des listes longues.
  document.querySelectorAll("[data-show-more]").forEach(function (list) {
    var limit = parseInt(list.getAttribute("data-show-more"), 10) || 6;
    var items = Array.prototype.filter.call(list.children, function (el) { return el.nodeType === 1; });
    if (items.length <= limit) return;
    items.slice(limit).forEach(function (el) { el.classList.add("is-collapsed"); });
    var button = document.createElement("button");
    button.type = "button";
    button.className = "show-more";
    var hidden = items.length - limit;
    button.innerHTML = '<span>' + (document.documentElement.lang === "en" ? "Show more" : "Voir plus") +
      " (" + hidden + ")</span>" +
      '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
    button.addEventListener("click", function () {
      items.forEach(function (el) { el.classList.remove("is-collapsed"); });
      button.remove();
    });
    list.insertAdjacentElement("afterend", button);
  });
});
