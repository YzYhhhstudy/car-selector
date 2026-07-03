// ========== 配置 ==========
const CONFIG = {
    hybridMaxPrice: 100000,
    fuelMaxPrice: 70000,
    hybridMaxFuel: 4.8,
    fuelMaxFuel: 6.0,
    minTorsion: 35
};

const TAXI_KEYWORDS = ["秦", "帝豪", "逸动", "艾瑞泽", "捷达", "桑塔纳", "朗逸", "轩逸", "卡罗拉", "雷凌", "启源", "驱逐舰", "风云"];

// ========== 状态 ==========
let allCars = typeof carDatabase !== 'undefined' ? [...carDatabase] : [];
let crawledCars = {};
let currentView = 'grid';
let currentSort = 'price-asc';

// ========== DOM ==========
const $ = id => document.getElementById(id);
const carListEl = $('car-list');
const carCountEl = $('car-count');
const loadingEl = $('loading');
const emptyStateEl = $('empty-state');
const dbStatusEl = $('db-status');

const filterHybrid = $('filter-hybrid');
const filterFuel = $('filter-fuel');
const filterTaxi = $('filter-taxi');
const filterTorsion = $('filter-torsion');
const priceMin = $('price-min');
const priceMax = $('price-max');
const priceFill = $('price-fill');
const sortSelect = $('sort-select');

// ========== 时钟 ==========
function updateClock() {
    const now = new Date();
    const time = now.toTimeString().split(' ')[0];
    $('time-display').textContent = time;
}
setInterval(updateClock, 1000);
updateClock();

// ========== 工具函数 ==========
function isTaxi(name) {
    return TAXI_KEYWORDS.some(kw => name.includes(kw));
}

function getCarType(fuelText) {
    if (!fuelText) return 'unknown';
    const t = fuelText.toLowerCase();
    if (['纯电', '电动', 'ev'].some(x => t.includes(x))) return 'ev';
    if (['插电', '混动', 'phev', '增程', 'dmi', 'dm-i', 'hi·p', 'hi-p'].some(x => t.includes(x))) return 'hybrid';
    return 'fuel';
}

function formatPrice(price) {
    return (price / 10000).toFixed(2);
}

// ========== 筛选逻辑 ==========
function filterCars() {
    const showHybrid = filterHybrid.checked;
    const showFuel = filterFuel.checked;
    const taxiFirst = filterTaxi.checked;
    const requireTorsion = filterTorsion.checked;
    const minPrice = parseFloat(priceMin.value) * 10000;
    const maxPrice = parseFloat(priceMax.value) * 10000;

    let filtered = allCars.filter(car => {
        if (car.type === 'hybrid' && !showHybrid) return false;
        if (car.type === 'fuel' && !showFuel) return false;
        if (car.type === 'ev') return false;

        const price = car.price || 0;
        if (price < minPrice || price > maxPrice) return false;

        const fuel = car.fuelConsumption;
        if (fuel) {
            if (car.type === 'hybrid' && fuel > CONFIG.hybridMaxFuel) return false;
            if (car.type === 'fuel' && fuel > CONFIG.fuelMaxFuel) return false;
        }

        if (requireTorsion) {
            if (!car.torsionStiffness || car.torsionStiffness < CONFIG.minTorsion) {
                return false;
            }
        }

        return true;
    });

    filtered.sort((a, b) => {
        if (taxiFirst) {
            if (a.isTaxi && !b.isTaxi) return -1;
            if (!a.isTaxi && b.isTaxi) return 1;
        }
        
        switch (currentSort) {
            case 'price-asc': return (a.price || 0) - (b.price || 0);
            case 'price-desc': return (b.price || 0) - (a.price || 0);
            case 'fuel-asc': return (a.fuelConsumption || 99) - (b.fuelConsumption || 99);
            case 'name': return (a.name || '').localeCompare(b.name || '');
            default: return 0;
        }
    });

    return filtered;
}

// ========== 渲染 ==========
function renderCars() {
    const cars = filterCars();
    carCountEl.textContent = cars.length;

    if (cars.length === 0) {
        carListEl.innerHTML = '';
        emptyStateEl.classList.add('show');
        return;
    }

    emptyStateEl.classList.remove('show');
    
    carListEl.innerHTML = cars.map((car, index) => {
        const typeClass = car.type === 'hybrid' ? 'badge-hybrid' : 'badge-fuel';
        const typeLabel = car.type === 'hybrid' ? 'HYBRID' : 'FUEL';
        
        const fuelClass = car.fuelConsumption 
            ? (car.fuelConsumption <= (car.type === 'hybrid' ? 4 : 5.5) ? 'highlight' : '') 
            : 'unknown';
        const fuelValue = car.fuelConsumption ? `${car.fuelConsumption} L` : 'N/A';
        
        const torsionClass = car.torsionStiffness 
            ? (car.torsionStiffness >= CONFIG.minTorsion ? 'highlight' : 'warning')
            : 'unknown';
        const torsionValue = car.torsionStiffness ? `${car.torsionStiffness}` : 'N/A';

        return `
            <div class="car-card ${car.isTaxi ? 'taxi' : ''}">
                <div class="card-header">
                    <div>
                        <div class="car-name">${car.name}</div>
                        <div class="car-brand">${car.brand || ''} ${car.notes ? '// ' + car.notes : ''}</div>
                    </div>
                    <div class="car-badges">
                        <span class="badge ${typeClass}">${typeLabel}</span>
                        ${car.isTaxi ? '<span class="badge badge-taxi">TAXI</span>' : ''}
                    </div>
                </div>
                <div class="card-specs">
                    <div class="spec">
                        <div class="spec-label">PRICE</div>
                        <div class="spec-value highlight">¥${formatPrice(car.price)}万</div>
                    </div>
                    <div class="spec">
                        <div class="spec-label">FUEL/100KM</div>
                        <div class="spec-value ${fuelClass}">${fuelValue}</div>
                    </div>
                    <div class="spec">
                        <div class="spec-label">TORSION</div>
                        <div class="spec-value ${torsionClass}">${torsionValue}</div>
                    </div>
                    <div class="spec">
                        <div class="spec-label">LICENSE</div>
                        <div class="spec-value">C1</div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

function updatePriceDisplay() {
    const min = parseFloat(priceMin.value);
    const max = parseFloat(priceMax.value);
    
    if (min > max) {
        priceMin.value = max;
    }
    
    $('price-min-val').textContent = parseFloat(priceMin.value).toFixed(1);
    $('price-max-val').textContent = parseFloat(priceMax.value).toFixed(1);
    
    // 更新进度条
    const range = 15 - 3;
    const left = ((parseFloat(priceMin.value) - 3) / range) * 100;
    const right = ((parseFloat(priceMax.value) - 3) / range) * 100;
    priceFill.style.left = left + '%';
    priceFill.style.width = (right - left) + '%';
}

// ========== 爬虫 ==========
const crawlModal = $('crawl-modal');
const crawlLogEl = $('crawl-log');
const btnStartCrawl = $('btn-start-crawl');
const btnApplyCrawl = $('btn-apply-crawl');

function termLog(msg, type = 'info') {
    const time = new Date().toLocaleTimeString();
    crawlLogEl.innerHTML += `<div class="terminal-line ${type}">[${time}] ${msg}</div>`;
    crawlLogEl.scrollTop = crawlLogEl.scrollHeight;
}

async function startCrawl() {
    crawledCars = {};
    crawlLogEl.innerHTML = '';
    btnStartCrawl.disabled = true;
    btnApplyCrawl.disabled = true;
    
    termLog('AUTOSCAN NETWORK MODULE v2.4', 'system');
    termLog('========================================', 'system');
    termLog('INITIATING NETWORK SCAN...', 'info');
    termLog(`FILTER: HYBRID ≤${CONFIG.hybridMaxPrice/10000}万 | FUEL ≤${CONFIG.fuelMaxPrice/10000}万`, 'info');
    
    await crawlDongchedi();
    
    termLog('========================================', 'system');
    termLog(`SCAN COMPLETE: ${Object.keys(crawledCars).length} VEHICLES FOUND`, 'success');
    
    btnStartCrawl.disabled = false;
    if (Object.keys(crawledCars).length > 0) {
        btnApplyCrawl.disabled = false;
        termLog('READY TO APPLY DATA', 'success');
    }
}

async function crawlDongchedi() {
    termLog('CONNECTING TO DONGCHEDI API...', 'info');
    
    const priceRanges = ['0-7', '7-10'];
    
    for (const priceRange of priceRanges) {
        try {
            const url = `https://www.dongchedi.com/motor/pc/car/rank_data?aid=1839&app_name=auto_web_pc&city_name=广州&count=100&offset=0&rank_data_type=11&price=${priceRange}&series_type=1`;
            
            const resp = await fetch(url);
            const data = await resp.json();
            
            if (data.status === 0) {
                const items = data.data?.list || [];
                termLog(`RANGE ${priceRange}万: ${items.length} RECORDS`, 'info');
                
                for (const item of items) {
                    const fuelForm = item.fuel_form || '';
                    const carType = getCarType(fuelForm);
                    
                    if (carType === 'ev') continue;
                    
                    const price = (item.min_price || 0) * 10000;
                    
                    if (carType === 'hybrid' && price > CONFIG.hybridMaxPrice) continue;
                    if (carType === 'fuel' && price > CONFIG.fuelMaxPrice) continue;
                    
                    const name = item.series_name || '';
                    if (!crawledCars[name]) {
                        crawledCars[name] = {
                            name: name,
                            brand: item.brand_name || '',
                            type: carType,
                            price: price,
                            fuelConsumption: null,
                            torsionStiffness: null,
                            isTaxi: isTaxi(name),
                            license: 'C1',
                            notes: fuelForm
                        };
                        termLog(`  + ${name} [${carType.toUpperCase()}] ¥${(price/10000).toFixed(1)}万`, 'success');
                    }
                }
            }
        } catch (e) {
            termLog(`ERROR: ${e.message}`, 'error');
            termLog('HINT: INSTALL CORS UNBLOCK EXTENSION', 'warning');
        }
        
        await new Promise(r => setTimeout(r, 500));
    }
}

function applyCrawledData() {
    const newCars = Object.values(crawledCars);
    if (newCars.length === 0) return;
    
    allCars = newCars;
    dbStatusEl.textContent = 'ONLINE';
    dbStatusEl.classList.add('online');
    
    crawlModal.classList.remove('active');
    renderCars();
    
    // 触发重新动画
    carListEl.querySelectorAll('.car-card').forEach((card, i) => {
        card.style.animation = 'none';
        card.offsetHeight;
        card.style.animation = `card-enter 0.5s ease-out ${i * 0.05}s backwards`;
    });
}

// ========== 事件绑定 ==========
function initEvents() {
    // 筛选器
    [filterHybrid, filterFuel].forEach(el => {
        el.addEventListener('change', () => {
            el.closest('.cyber-toggle').classList.toggle('active', el.checked);
            renderCars();
        });
    });
    
    [filterTaxi, filterTorsion].forEach(el => {
        el.addEventListener('change', renderCars);
    });
    
    // 价格滑块
    priceMin.addEventListener('input', () => { updatePriceDisplay(); renderCars(); });
    priceMax.addEventListener('input', () => { updatePriceDisplay(); renderCars(); });
    
    // 排序
    sortSelect.addEventListener('change', () => {
        currentSort = sortSelect.value;
        renderCars();
    });
    
    // 视图切换
    document.querySelectorAll('.view-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentView = btn.dataset.view;
            carListEl.classList.toggle('list-view', currentView === 'list');
        });
    });
    
    // 爬取弹窗
    $('btn-crawl').addEventListener('click', () => {
        crawlModal.classList.add('active');
    });
    
    $('modal-close').addEventListener('click', () => {
        crawlModal.classList.remove('active');
    });
    
    crawlModal.addEventListener('click', (e) => {
        if (e.target === crawlModal) {
            crawlModal.classList.remove('active');
        }
    });
    
    btnStartCrawl.addEventListener('click', startCrawl);
    btnApplyCrawl.addEventListener('click', applyCrawledData);
}

// ========== 初始化 ==========
function init() {
    setTimeout(() => {
        loadingEl.classList.add('hidden');
        initEvents();
        updatePriceDisplay();
        renderCars();
    }, 800);
}

document.addEventListener('DOMContentLoaded', init);
