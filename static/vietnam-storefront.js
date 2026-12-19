(() => {
  "use strict";

  const grid = document.getElementById("market-grid");
  if (!grid) return;

  const cards = [...grid.querySelectorAll(".market-card")];
  const search = document.getElementById("market-search");
  const sort = document.getElementById("market-sort");
  const count = document.getElementById("market-result-count");
  const empty = document.getElementById("market-empty");
  const savedButton = document.getElementById("market-saved");
  const savedCount = document.getElementById("market-saved-count");
  const categories = [...document.querySelectorAll(".market-category")];
  const detail = document.getElementById("market-detail");
  const detailPhoto = document.getElementById("market-detail-photo");
  const featuredOrder = [
    "VN-TRUNG-NGUYEN-PREMIUM-425",
    "VN-TRUNG-NGUYEN-LEGEND-204",
    "VN-BAO-TIN-S3-500",
    "VN-BAO-TIN-S4-500",
    "VN-BAO-TIN-S3-S4-1KG"
  ];
  const storageKey = "mak3deals-vietnam-market-saved-v1";
  const normalize = value => String(value || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
  let activeCategory = "All products";
  let savedOnly = false;
  let savedSkus = [];
  let lastDetailTrigger = null;

  try {
    const stored = JSON.parse(window.localStorage.getItem(storageKey) || "[]");
    if (Array.isArray(stored)) savedSkus = stored.filter(sku => cards.some(card => card.dataset.sku === sku));
  } catch (_) {
    savedSkus = [];
  }

  function render() {
    const query = normalize(search.value.trim());
    const ordered = [...cards];
    if (sort.value === "low") ordered.sort((a, b) => Number(a.dataset.price) - Number(b.dataset.price));
    else if (sort.value === "high") ordered.sort((a, b) => Number(b.dataset.price) - Number(a.dataset.price));
    else if (sort.value === "name") ordered.sort((a, b) => a.dataset.name.localeCompare(b.dataset.name));
    else ordered.sort((a, b) => featuredOrder.indexOf(a.dataset.sku) - featuredOrder.indexOf(b.dataset.sku));

    let visible = 0;
    for (const card of ordered) {
      const matchesCategory = activeCategory === "All products" || card.dataset.category === activeCategory;
      const matchesSearch = normalize(card.dataset.search).includes(query);
      const matchesSaved = !savedOnly || savedSkus.includes(card.dataset.sku);
      card.hidden = !(matchesCategory && matchesSearch && matchesSaved);
      if (!card.hidden) visible++;
      grid.append(card);
      const isSaved = savedSkus.includes(card.dataset.sku);
      const saveControl = card.querySelector(".market-save");
      saveControl.setAttribute("aria-pressed", String(isSaved));
      saveControl.querySelector("span").textContent = isSaved ? "♥" : "♡";
    }
    count.textContent = `${visible} ${visible === 1 ? "product" : "products"}`;
    document.getElementById("market-catalog-title").textContent = savedOnly ? "Saved products" : activeCategory;
    savedCount.textContent = String(savedSkus.length);
    savedButton.setAttribute("aria-pressed", String(savedOnly));
    savedButton.querySelector("span").textContent = savedOnly ? "♥" : "♡";
    empty.hidden = visible !== 0;
  }

  function setCategory(category) {
    activeCategory = category;
    savedOnly = false;
    for (const button of categories) {
      const active = button.dataset.category === category;
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
    }
    render();
  }

  function toggleSaved(sku) {
    savedSkus = savedSkus.includes(sku) ? savedSkus.filter(item => item !== sku) : [...savedSkus, sku];
    try { window.localStorage.setItem(storageKey, JSON.stringify(savedSkus)); } catch (_) { /* Saved state remains usable for this session. */ }
    render();
  }

  function openDetail(card, trigger) {
    lastDetailTrigger = trigger;
    document.getElementById("market-detail-brand").textContent = card.dataset.brand;
    document.getElementById("market-detail-title").textContent = card.dataset.name;
    document.getElementById("market-detail-price").textContent = `$${(Number(card.dataset.price) / 100).toFixed(2)}`;
    document.getElementById("market-detail-description").textContent = card.dataset.description.split(" · ")[0];
    const placeholder = document.getElementById("market-detail-placeholder");
    detailPhoto.hidden = true;
    placeholder.hidden = false;
    if (card.dataset.image) {
      detailPhoto.alt = `Reference photo of ${card.dataset.name} packaging`;
      detailPhoto.src = card.dataset.image;
      if (detailPhoto.complete && detailPhoto.naturalWidth > 0) {
        detailPhoto.hidden = false;
        placeholder.hidden = true;
      }
    } else {
      detailPhoto.removeAttribute("src");
      detailPhoto.alt = "";
    }
    document.body.classList.add("market-detail-open");
    detail.scrollTop = 0;
    if (typeof detail.showModal === "function") detail.showModal();
    else detail.setAttribute("open", "");
    document.querySelector(".market-detail-close").focus();
  }

  categories.forEach(button => button.addEventListener("click", () => setCategory(button.dataset.category)));
  search.addEventListener("input", render);
  sort.addEventListener("change", render);
  savedButton.addEventListener("click", () => {
    savedOnly = !savedOnly;
    render();
  });
  document.getElementById("market-explore").addEventListener("click", () => setCategory("Coffee & tea"));
  document.getElementById("market-reset").addEventListener("click", () => {
    search.value = "";
    setCategory("All products");
    search.focus();
  });

  grid.addEventListener("click", event => {
    const save = event.target.closest(".market-save");
    const detailTrigger = event.target.closest("[data-open-detail]");
    if (save) {
      toggleSaved(save.closest(".market-card").dataset.sku);
      return;
    }
    if (detailTrigger) openDetail(detailTrigger.closest(".market-card"), detailTrigger);
  });

  document.querySelector(".market-detail-close").addEventListener("click", () => detail.close());
  detail.addEventListener("click", event => {
    if (event.target === detail) detail.close();
  });
  detail.addEventListener("close", () => {
    document.body.classList.remove("market-detail-open");
    if (lastDetailTrigger?.isConnected) lastDetailTrigger.focus();
  });
  detailPhoto.addEventListener("load", () => {
    detailPhoto.hidden = false;
    document.getElementById("market-detail-placeholder").hidden = true;
  });
  detailPhoto.addEventListener("error", () => {
    detailPhoto.hidden = true;
    document.getElementById("market-detail-placeholder").hidden = false;
  });

  for (const image of document.querySelectorAll(".market-preview img:not(#market-detail-photo)")) {
    const fallback = () => {
      if (image.classList.contains("market-hero-photo-image")) {
        const note = document.createElement("span");
        note.className = "market-image-placeholder";
        note.textContent = image.alt || "Reference photo pending";
        image.replaceWith(note);
      } else if (image.id !== "market-detail-photo") {
        image.remove();
      } else {
        image.hidden = true;
      }
    };
    image.addEventListener("error", fallback, { once: true });
    if (image.complete && image.naturalWidth === 0) fallback();
  }

  render();
})();
