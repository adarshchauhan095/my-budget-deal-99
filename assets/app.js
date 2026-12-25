(function () {
  "use strict";

  // Mobile header store menu toggle
  var navToggle = document.querySelector(".nav-toggle");
  var headerStores = document.getElementById("header-stores");
  if (navToggle && headerStores) {
    navToggle.addEventListener("click", function () {
      var isOpen = headerStores.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  // Header search works both on catalog pages (live filter) and subpages (redirects to home with ?q=)
  var searchForm = document.getElementById("header-search-form");
  var searchInput = document.getElementById("product-search");
  var searchClear = document.getElementById("search-clear");
  var grid = document.getElementById("product-grid");
  var cards = grid ? Array.prototype.slice.call(grid.querySelectorAll("[data-product-card]")) : [];

  if (searchForm && !cards.length) {
    searchForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = searchInput ? searchInput.value.trim() : "";
      var homeUrl = searchForm.getAttribute("data-home-url") || "./";
      window.location.href = q ? homeUrl + "?q=" + encodeURIComponent(q) : homeUrl;
    });
    return;
  }

  if (!cards.length) {
    return;
  }

  if (searchForm) {
    searchForm.addEventListener("submit", function (e) {
      e.preventDefault();
      applyFilters();
      var anchor = document.getElementById("catalog");
      if (anchor) {
        anchor.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  }

  var categoryChips = Array.prototype.slice.call(document.querySelectorAll("[data-filter-category]"));
  var storeChips = Array.prototype.slice.call(document.querySelectorAll("[data-filter-store]"));
  var sortSelect = document.getElementById("sort-select");
  var resultCount = document.getElementById("result-count");
  var emptyState = document.getElementById("empty-state");
  var emptyTitle = document.getElementById("empty-title");
  var emptyText = document.getElementById("empty-text");
  var resetBtn = document.getElementById("reset-filters");

  var activeCategory = "all";
  var activeStore = "all";

  // Preserve original featured order
  cards.forEach(function (card, idx) {
    card.setAttribute("data-order", String(idx));
  });

  function updateHeaderStoreActive() {
    if (!headerStores) return;
    var links = headerStores.querySelectorAll("[data-header-store]");
    Array.prototype.forEach.call(links, function (a) {
      var st = a.getAttribute("data-header-store") || "";
      a.classList.toggle("active", st === activeStore);
    });
  }

  function applySort() {
    if (!grid || !sortSelect) return;
    var mode = sortSelect.value || "featured";
    var sorted = cards.slice().sort(function (a, b) {
      if (mode === "name-asc") {
        return (a.getAttribute("data-name") || "").localeCompare(b.getAttribute("data-name") || "");
      }
      if (mode === "name-desc") {
        return (b.getAttribute("data-name") || "").localeCompare(a.getAttribute("data-name") || "");
      }
      if (mode === "store") {
        var sd = (a.getAttribute("data-store") || "").localeCompare(b.getAttribute("data-store") || "");
        if (sd !== 0) return sd;
        return (a.getAttribute("data-name") || "").localeCompare(b.getAttribute("data-name") || "");
      }
      if (mode === "brand") {
        var bd = (a.getAttribute("data-brand") || "").localeCompare(b.getAttribute("data-brand") || "");
        if (bd !== 0) return bd;
        return (a.getAttribute("data-name") || "").localeCompare(b.getAttribute("data-name") || "");
      }
      return Number(a.getAttribute("data-order")) - Number(b.getAttribute("data-order"));
    });
    var frag = document.createDocumentFragment();
    sorted.forEach(function (card) {
      frag.appendChild(card);
    });
    grid.appendChild(frag);
  }

  function applyFilters() {
    var query = searchInput ? searchInput.value.trim().toLowerCase() : "";
    var visible = 0;

    if (searchClear) {
      searchClear.classList.toggle("visible", query.length > 0);
    }

    cards.forEach(function (card) {
      var cat = card.getAttribute("data-category") || "";
      var store = card.getAttribute("data-store") || "";
      var haystack = (card.getAttribute("data-search") || "").toLowerCase();

      var matchCat = activeCategory === "all" || cat === activeCategory;
      var matchStore = activeStore === "all" || store === activeStore;
      var matchQuery = !query || query.split(/\s+/).every(function (term) {
        return haystack.indexOf(term) !== -1;
      });

      var show = matchCat && matchStore && matchQuery;
      card.hidden = !show;
      if (show) {
        visible += 1;
      }
    });

    if (resultCount) {
      resultCount.textContent = "Showing " + visible + " of " + cards.length + (cards.length === 1 ? " product" : " products");
    }

    updateHeaderStoreActive();

    if (emptyState) {
      emptyState.hidden = visible > 0;
      if (visible === 0 && emptyTitle && emptyText) {
        emptyTitle.textContent = "No matching products found";
        if (query) {
          emptyText.textContent = 'No products matched "' + query + '" with the current filters. Try clearing your search or selecting All stores/categories.';
        } else {
          emptyText.textContent = "No products match the selected store and category combination. Reset filters to view all deals.";
        }
      }
    }
  }

  function setCategory(slug) {
    activeCategory = slug || "all";
    categoryChips.forEach(function (chip) {
      var isActive = chip.getAttribute("data-filter-category") === activeCategory;
      chip.classList.toggle("active", isActive);
      chip.setAttribute("aria-pressed", String(isActive));
    });
    applyFilters();
  }

  function setStore(slug) {
    activeStore = slug || "all";
    storeChips.forEach(function (chip) {
      var isActive = chip.getAttribute("data-filter-store") === activeStore;
      chip.classList.toggle("active", isActive);
      chip.setAttribute("aria-pressed", String(isActive));
    });
    applyFilters();
  }

  categoryChips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      setCategory(chip.getAttribute("data-filter-category") || "all");
    });
  });

  storeChips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      setStore(chip.getAttribute("data-filter-store") || "all");
    });
  });

  // Intercept header store links on the homepage for instant client-side filtering
  if (headerStores && categoryChips.length) {
    var hLinks = headerStores.querySelectorAll("[data-header-store]");
    Array.prototype.forEach.call(hLinks, function (link) {
      link.addEventListener("click", function (e) {
        var st = link.getAttribute("data-header-store") || "all";
        if (st) {
          e.preventDefault();
          setStore(st);
          var catalogEl = document.getElementById("catalog");
          if (catalogEl) {
            catalogEl.scrollIntoView({ behavior: "smooth", block: "start" });
          }
          headerStores.classList.remove("open");
          if (navToggle) navToggle.setAttribute("aria-expanded", "false");
        }
      });
    });
  }

  if (sortSelect) {
    sortSelect.addEventListener("change", function () {
      applySort();
      applyFilters();
    });
  }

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
      if (searchInput) searchInput.value = "";
      if (sortSelect) sortSelect.value = "featured";
      setCategory("all");
      setStore("all");
      applySort();
    });
  }

  // Read optional URL params (?store=flipkart&category=fashion&q=puma)
  try {
    var params = new URLSearchParams(window.location.search);
    var pStore = (params.get("store") || "").toLowerCase();
    var pCat = (params.get("category") || "").toLowerCase();
    var pQ = params.get("q") || "";
    if (pQ && searchInput) searchInput.value = pQ;
    if (pStore && storeChips.some(function (c) { return c.getAttribute("data-filter-store") === pStore; })) {
      setStore(pStore);
    }
    if (pCat && categoryChips.some(function (c) { return c.getAttribute("data-filter-category") === pCat; })) {
      setCategory(pCat);
    }
  } catch (err) {
    // Ignore URLSearchParams issues on older browsers
  }

  applyFilters();
})();
