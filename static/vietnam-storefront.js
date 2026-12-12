(() => {
  "use strict";
  const grid = document.getElementById("vns-grid");
  if (!grid) return;
  const cards = [...grid.querySelectorAll(".vns-card")];
  const controls = document.getElementById("vns-controls");
  const search = document.getElementById("vns-search");
  const sort = document.getElementById("vns-sort");
  const count = document.getElementById("vns-count");
  const empty = document.getElementById("vns-empty");
  const normalize = value => value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
  function render() {
    const query = normalize(search.value.trim());
    const ordered = [...cards];
    if (sort.value === "low") ordered.sort((a,b) => Number(a.dataset.price)-Number(b.dataset.price));
    if (sort.value === "high") ordered.sort((a,b) => Number(b.dataset.price)-Number(a.dataset.price));
    if (sort.value === "name") ordered.sort((a,b) => a.dataset.name.localeCompare(b.dataset.name));
    let visible = 0;
    for (const card of ordered) {
      card.hidden = !normalize(card.dataset.search).includes(query);
      if (!card.hidden) visible++;
      grid.append(card);
    }
    count.textContent = visible + (visible === 1 ? " product" : " products");
    empty.hidden = visible !== 0;
  }
  for (const img of grid.querySelectorAll("img")) {
    const fallback = () => {
      if (!img.isConnected) return;
      const message = document.createElement("span");
      message.className = "vns-fallback";
      message.textContent = "PHOTO PENDING";
      img.replaceWith(message);
    };
    img.addEventListener("error", fallback, {once:true});
    if (img.complete && img.naturalWidth === 0) fallback();
  }
  search.addEventListener("input", render);
  sort.addEventListener("change", render);
  document.getElementById("vns-clear").addEventListener("click", () => { search.value = ""; render(); search.focus(); });
  controls.hidden = false;
  render();
})();
