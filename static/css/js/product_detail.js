// static/js/product_detail.js
function getJsonData(id) {
  const el = document.getElementById(id);
  if (!el) return {};
  try {
    const parsed = JSON.parse(el.textContent);
    return typeof parsed === "string" ? JSON.parse(parsed) : parsed;
  } catch (e) {
    return {};
  }
}

function setMainImage(url) {
  const mainImg = document.getElementById("main-product-img");
  if (mainImg && url) {
    mainImg.src = url;
  }
}

function bindThumbClicks() {
  document.querySelectorAll(".gallery-thumb").forEach((thumb) => {
    thumb.addEventListener("click", () => {
      const url = thumb.getAttribute("data-img-url") || thumb.src;
      setMainImage(url);
    });
  });
}

function renderColorGallery(imgs) {
  const grid = document.getElementById("color-gallery-grid");
  const mainImg = document.getElementById("main-product-img");
  const productName = mainImg ? mainImg.alt : "";

  if (!Array.isArray(imgs) || imgs.length === 0) {
    if (grid) grid.innerHTML = "";
    return;
  }

  setMainImage(imgs[0]);

  if (grid) {
    grid.innerHTML = imgs
      .map(
        (url) =>
          `<img class="gallery-thumb" src="${url}" alt="${productName}" data-img-url="${url}" />`
      )
      .join("");
    bindThumbClicks();
  }
}

function renderSizes(colorId) {
  const select = document.getElementById("size");
  if (!select) return;
  const sizes = getJsonData("color-sizes-json")[colorId];
  if (!sizes) return;

  select.innerHTML = sizes
    .map(
      (s) =>
        `<option value="${s.size}" ${s.stock < 1 ? "disabled" : ""}>` +
        `${s.size}${s.stock < 1 ? " — sold out" : ` (${s.stock} left)`}</option>`
    )
    .join("");

  const first = sizes.find((s) => s.stock > 0);
  if (first) select.value = first.size;
}

function selectColor(btn) {
  const colorId = btn.getAttribute("data-color-id");
  const hiddenInput = document.getElementById("selected_color_id");
  const colorImagesMap = getJsonData("color-images-json");

  if (hiddenInput) {
    hiddenInput.value = colorId;
  }

  document.querySelectorAll(".color-btn").forEach((b) => {
    b.classList.remove("btn-primary");
    b.classList.add("btn-link-danger");
  });
  btn.classList.remove("btn-link-danger");
  btn.classList.add("btn-primary");

  renderColorGallery(colorImagesMap[colorId] || []);
  renderSizes(colorId);
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".color-btn").forEach((btn) => {
    btn.addEventListener("click", () => selectColor(btn));
  });
  bindThumbClicks();

  const hidden = document.getElementById("selected_color_id");
  if (hidden && hidden.value) renderSizes(hidden.value);
});