// ── STATE ──
let allProducts = [];
let scrapeConfig = { amazon: 20, canada: 20 };

// ── INIT: scrape au chargement ──
window.addEventListener('DOMContentLoaded', () => {
  loadProducts();
});

// ── LOAD PRODUCTS ──
function loadProducts() {
  showLoader(true);
  document.getElementById('productsGrid').innerHTML = '';

  fetch('/api/products')
    .then(r => {
      if (!r.ok) throw new Error('Erreur reseau');
      return r.json();
    })
    .then(data => {
      allProducts = data;
      showLoader(false);
      applyAndRender();
      showToast(`${data.length} produits chargés`, 'success');
    })
    .catch(err => {
      showLoader(false);
      showToast('Erreur de chargement', 'error');
      console.error(err);
    });
}

// ── RENDER ──
function renderProducts(products) {
  const grid = document.getElementById('productsGrid');
  const noRes = document.getElementById('noResults');
  document.getElementById('count').textContent = allProducts.length;
  document.getElementById('resultCount').textContent = products.length;

  grid.innerHTML = '';

  if (products.length === 0) {
    noRes.classList.add('active');
    return;
  }
  noRes.classList.remove('active');

  const prices = products.map(p => parsePrice(p.price)).filter(p => p > 0);
  const minPrice = prices.length ? Math.min(...prices) : Infinity;

  products.forEach((p, i) => {
    const priceNum = parsePrice(p.price);
    const isBest = priceNum === minPrice && priceNum > 0;
    const isAmazon = p.site === 'Amazon';

    const card = document.createElement('div');
    card.className = `card${isBest ? ' best-price' : ''}`;
    card.style.animationDelay = `${i * 30}ms`;

    card.innerHTML = `
      <div class="card-top">
        <span class="site-badge ${isAmazon ? 'amazon' : 'canada'}">
          ${isAmazon ? '<i class="fab fa-amazon"></i>' : '<i class="fas fa-store"></i>'} ${p.site}
        </span>
        ${isBest ? '<span class="best-badge"><i class="fas fa-tag"></i> Meilleur prix</span>' : ''}
      </div>
      <p class="card-name">${p.name}</p>
      <div class="card-footer">
        <span class="card-price ${priceNum === 0 ? 'no-price' : ''}">
          ${priceNum > 0 ? (p.price.includes('$') ? p.price : '$' + p.price) : 'N/A'}
        </span>
        <a href="${p.url}" target="_blank" rel="noopener" class="card-link">
          Voir <i class="fas fa-arrow-right" style="font-size:0.75rem"></i>
        </a>
      </div>
    `;
    grid.appendChild(card);
  });
}

// ── FILTERS + SORT ──
function applyAndRender() {
  const search   = document.getElementById('search').value.toLowerCase().trim();
  const maxPrice = parseFloat(document.getElementById('maxPrice').value) || Infinity;
  const minRam   = parseFloat(document.getElementById('minRam').value) || 0;
  const minStore = parseFloat(document.getElementById('minStorage').value) || 0;
  const sort     = document.getElementById('sortSelect').value;

  let filtered = allProducts.filter(p => {
    const nl = p.name.toLowerCase();
    const price = parsePrice(p.price);

    if (search && !nl.includes(search)) return false;
    if (price > 0 && price > maxPrice) return false;

    if (minRam > 0 && extractRam(nl) < minRam) return false;
    if (minStore > 0 && extractStorageGB(p.name) < minStore) return false;

    return true;
  });

  if (sort === 'price-asc')  filtered.sort((a, b) => parsePrice(a.price) - parsePrice(b.price));
  if (sort === 'price-desc') filtered.sort((a, b) => parsePrice(b.price) - parsePrice(a.price));
  if (sort === 'name-asc')   filtered.sort((a, b) => a.name.localeCompare(b.name));

  renderProducts(filtered);
}

// ── HELPERS ──
function parsePrice(str) {
  if (!str) return 0;
  return parseFloat(str.replace(/[^0-9.]/g, '')) || 0;
}

function extractRam(name) {
  const m = name.match(/(\d+)\s*(?:go|gb)\s*(?:ram|de ram|of ram)?/i);
  return m ? parseInt(m[1]) : 0;
}

function extractStorageGB(name) {
  const matches = [...name.matchAll(/(\d+(?:[.,]\d+)?)\s*(go|gb|to|tb)/gi)];
  if (!matches.length) return 0;

  let maxVal = 0;
  for (const m of matches) {
    let val = parseFloat(m[1].replace(',', '.'));
    const unit = m[2].toLowerCase();
    if (unit === 'to' || unit === 'tb') val *= 1024;
    if (val > maxVal) maxVal = val;
  }
  return maxVal;
}

// ── LOADER ──
function showLoader(show) {
  const loader = document.getElementById('loader');
  if (show) {
    loader.classList.add('active');
  } else {
    loader.classList.remove('active');
    loader.style.display = ''; // Reset le style inline si present
  }
}

// ── TOAST ──
function showToast(msg, type = 'info') {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = `show ${type}`;
  setTimeout(() => { t.className = ''; }, 3500);
}

// ── EVENTS ──
document.getElementById('applyFilters').addEventListener('click', applyAndRender);
document.getElementById('sortSelect').addEventListener('change', applyAndRender);
document.getElementById('resetFilters').addEventListener('click', () => {
  ['search','maxPrice','minRam','minStorage'].forEach(id => document.getElementById(id).value = '');
  applyAndRender();
});
document.getElementById('search').addEventListener('input', applyAndRender);

// ── MODAL ──
document.getElementById('openModal').addEventListener('click', () => document.getElementById('modalOverlay').classList.add('active'));
['closeModal','cancelModal'].forEach(id => document.getElementById(id).addEventListener('click', () => document.getElementById('modalOverlay').classList.remove('active')));
document.getElementById('modalOverlay').addEventListener('click', (e) => {
  if (e.target === document.getElementById('modalOverlay')) document.getElementById('modalOverlay').classList.remove('active');
});

// Validation modal
function validateModalInput(inputId, errorId, min, max) {
  const input = document.getElementById(inputId);
  const error = document.getElementById(errorId);
  const val = parseInt(input.value);
  const valid = !isNaN(val) && val >= min && val <= max;
  input.classList.toggle('error', !valid);
  error.classList.toggle('active', !valid);
  return valid;
}
document.getElementById('amazonCount').addEventListener('input', () => validateModalInput('amazonCount', 'amazonError', 1, 60));
document.getElementById('canadaCount').addEventListener('input', () => validateModalInput('canadaCount', 'canadaError', 1, 50));

// ── LAUNCH SCRAPING AVEC POLLING ──
document.getElementById('launchScraping').addEventListener('click', () => {
  const okA = validateModalInput('amazonCount', 'amazonError', 1, 60);
  const okC = validateModalInput('canadaCount', 'canadaError', 1, 50);
  if (!okA || !okC) { showToast('Corrige les valeurs invalides', 'error'); return; }

  scrapeConfig.amazon = parseInt(document.getElementById('amazonCount').value);
  scrapeConfig.canada = parseInt(document.getElementById('canadaCount').value);

  document.getElementById('modalOverlay').classList.remove('active');
  document.getElementById('productsGrid').innerHTML = '';
  showLoader(true);
  document.querySelector('.loader-text').textContent = 'Lancement du scraping...';
  showToast('Scraping lancé...', 'info');

  fetch(`/api/scrape?amazon=${scrapeConfig.amazon}&canada=${scrapeConfig.canada}`, { method: 'POST' })
    .then(() => pollStatus())
    .catch(err => { showLoader(false); showToast('Erreur au lancement', 'error'); console.error(err); });
});

// ── POLLING DU STATUT ──
function pollStatus() {
  const stepLabels = {
    amazon:  'Scraping Amazon...',
    canada:  'Scraping Canada Computers...',
    saving:  'Sauvegarde dans MongoDB...',
    done:    'Terminé !',
    error:   'Erreur pendant le scraping'
  };

  const interval = setInterval(() => {
    fetch('/api/scrape/status')
      .then(r => r.json())
      .then(status => {
        document.querySelector('.loader-text').textContent = stepLabels[status.step] || 'Scraping en cours...';

        if (status.step === 'done') {
          clearInterval(interval);
          // Recharge depuis /api/products
          fetch('/api/products')
            .then(r => r.json())
            .then(data => {
              allProducts = data;
              showLoader(false);
              applyAndRender();
              showToast(`Scraping terminé : ${allProducts.length} produits récupérés`, 'success');
            })
            .catch(() => {
              showLoader(false);
              showToast('Erreur de chargement des produits', 'error');
            });
        }

        if (status.step === 'error') {
          clearInterval(interval);
          showLoader(false);
          showToast(`Erreur : ${status.error}`, 'error');
        }
      })
      .catch(() => clearInterval(interval));
  }, 2000);
}