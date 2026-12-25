(function () {
  "use strict";

  // Mobile navigation toggle
  var navToggle = document.querySelector(".nav-toggle");
  var siteNav = document.querySelector(".site-nav");
  if (navToggle && siteNav) {
    navToggle.addEventListener("click", function () {
      var isOpen = siteNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  // Homepage live search + category filter chips
  var searchInput = document.getElementById("product-search");
  var searchClear = document.getElementById("search-clear");
  var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter-chip]"));
  var cards = Array.prototype.slice.call(document.querySelectorAll("[data-product-card]"));
  var resultCount = document.getElementById("result-count");
  var emptyState = document.getElementById("empty-state");
  var emptyTitle = document.getElementById("empty-title");
  var emptyText = document.getElementById("empty-text");
  var resetBtn = document.getElementById("reset-filters");

  if (!cards.length) {
    return;
  }

  var activeCategory = "all";

  function applyFilters() {
    var query = searchInput ? searchInput.value.trim().toLowerCase() : "";
    var visible = 0;

    if (searchClear) {
      searchClear.classList.toggle("visible", query.length > 0);
    }

    cards.forEach(function (card) {
      var cat = card.getAttribute("data-category") || "";
      var haystack = (card.getAttribute("data-search") || "").toLowerCase();
      var matchesCategory = activeCategory === "all" || cat === activeCategory;
      var matchesQuery = !query || haystack.indexOf(query) !== -1;
      var show = matchesCategory && matchesQuery;
      card.hidden = !show;
      if (show) {
        visible += 1;
      }
    });

    if (resultCount) {
      resultCount.textContent = visible + (visible === 1 ? " product" : " products");
    }

    if (emptyState) {
      emptyState.hidden = visible > 0;
      if (visible === 0 && emptyTitle && emptyText) {
        if (query) {
          emptyTitle.textContent = "Koi matching product nahi mila";
          emptyText.textContent = "\"" + query + "\" ke liye abhi koi deal listed nahi hai. Search clear karke sabhi products dekhein.";
        } else {
          emptyTitle.textContent = "Is category me abhi koi product listed nahi hai";
          emptyText.textContent = "Abhi sirf active deals hi list ki ja rahi hain. Neeche button se sabhi products dekhein.";
        }
      }
    }
  }

  function setCategory(slug) {
    activeCategory = slug;
    chips.forEach(function (chip) {
      var isActive = chip.getAttribute("data-filter-chip") === slug;
      chip.classList.toggle("active", isActive);
      chip.setAttribute("aria-pressed", String(isActive));
    });
    applyFilters();
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      setCategory(chip.getAttribute("data-filter-chip") || "all");
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", applyFilters);
  }

  if (searchClear && searchInput) {
    searchClear.addEventListener("click", function () {
      searchInput.value = "";
      searchInput.focus();
      applyFilters();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", function () {
      if (searchInput) {
        searchInput.value = "";
      }
      setCategory("all");
    });
  }

  applyFilters();
})();
