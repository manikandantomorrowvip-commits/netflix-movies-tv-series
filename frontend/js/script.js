/* Dashboard presentation and Chart.js rendering. The backend pipeline exports
   JSON to frontend/assets/dashboard_data.json, which this file loads on start. */
(() => {
  'use strict';

  const PALETTE = ['#e50914', '#ff775f', '#f5b75e', '#49bda5', '#648df8', '#b274e8', '#e9a5aa', '#9c9aa1'];
  const DATA_URL = 'assets/dashboard_data.json';
  const REQUIRED_ARRAYS = ['content_mix', 'release_year', 'added_year', 'countries', 'genres', 'ratings', 'movie_runtime', 'tv_seasons', 'duration_summary', 'data_quality'];
  const chartInstances = new Map();
  let dashboardData = null;

  const numberFormat = new Intl.NumberFormat('en-US');
  const percent = value => `${Number(value || 0).toFixed(1)}%`;
  const number = value => numberFormat.format(Number(value || 0));
  const selectedType = () => document.querySelector('#type-filter').value;
  const queryText = () => document.querySelector('#search-filter').value.trim().toLocaleLowerCase();
  const minimumYear = () => Number(document.querySelector('#year-min').value) || -Infinity;
  const maximumYear = () => Number(document.querySelector('#year-max').value) || Infinity;

  function setStatus(message, state = '') {
    const status = document.querySelector('#data-status');
    status.className = `data-status ${state}`.trim();
    status.lastElementChild.textContent = message;
  }

  function markChart(id, hasData) {
    document.querySelector(`#${id}`).closest('.chart-stage').classList.toggle('has-data', hasData);
  }

  function clearCharts() {
    document.querySelectorAll('.chart-stage').forEach(stage => stage.classList.remove('has-data'));
  }

  function setEmptyMessages(message) {
    document.querySelectorAll('.chart-empty').forEach(element => { element.textContent = message; });
  }

  function ensureChartJs() {
    if (window.Chart) return true;
    setStatus('Chart.js did not load. Check that frontend/vendor/chart.umd.min.js exists, then reload this page.', 'error');
    return false;
  }

  function baseOptions({horizontal = false, legend = false, stacked = false} = {}) {
    const category = {
      ticks: {color: '#aaa8af', font: {size: 10}},
      grid: {color: '#ffffff0b', drawBorder: false},
      border: {display: false},
    };
    const value = {
      beginAtZero: true,
      stacked,
      ticks: {color: '#aaa8af', font: {size: 9}, precision: 0},
      grid: {color: '#ffffff10', drawBorder: false},
      border: {display: false},
    };
    return {
      responsive: true,
      maintainAspectRatio: false,
      animation: {duration: 350},
      interaction: {mode: 'index', intersect: false},
      plugins: {
        legend: {display: legend, position: 'bottom', labels: {color: '#c5c3c9', usePointStyle: true, boxWidth: 8, padding: 17, font: {size: 9}}},
        tooltip: {backgroundColor: '#25252b', borderColor: '#45454d', borderWidth: 1, titleColor: '#fff', bodyColor: '#ddd', padding: 10},
      },
      scales: horizontal ? {x: value, y: {...category, grid: {display: false}}} : {x: {...category, grid: {display: false}}, y: value},
    };
  }

  function drawChart(id, type, data, options, emptyMessage = '') {
    const canvas = document.getElementById(id);
    const empty = canvas.closest('.chart-stage').querySelector('.chart-empty');
    const hasData = Boolean(data.labels?.length && data.datasets?.some(set => set.data?.length));
    markChart(id, hasData);
    if (!hasData) {
      empty.textContent = emptyMessage || (dashboardData
        ? 'No results for the current filters. Try changing the search or filter values.'
        : 'Dataset results will appear here after backend connection.');
      const existing = chartInstances.get(id);
      if (existing) existing.destroy();
      chartInstances.delete(id);
      return;
    }
    const current = chartInstances.get(id);
    if (current) {
      current.destroy();
    }
    chartInstances.set(id, new Chart(canvas, {type, data, options}));
  }

  function filteredRows(rows, applyYear = false, yearKey = '') {
    const type = selectedType();
    const min = minimumYear();
    const max = maximumYear();
    return rows.filter(row => {
      if (type !== 'All' && row.type !== type) return false;
      if (applyYear) {
        const year = Number(row[yearKey]);
        if (year < min || year > max) return false;
      }
      return true;
    });
  }

  function aggregateByValue(rows, valueKey) {
    const totals = new Map();
    const query = queryText();
    for (const row of filteredRows(rows)) {
      const label = row[valueKey] || 'Missing';
      if (query && !String(label).toLocaleLowerCase().includes(query)) continue;
      totals.set(label, (totals.get(label) || 0) + Number(row.title_count || 0));
    }
    return [...totals.entries()].map(([label, count]) => ({label, count})).sort((a, b) => b.count - a.count);
  }

  function trendByYear(rows, yearKey, applyFilter = true) {
    const totals = new Map();
    const type = selectedType();
    const min = applyFilter ? minimumYear() : -Infinity;
    const max = applyFilter ? maximumYear() : Infinity;
    for (const row of rows) {
      if (type !== 'All' && row.type !== type) continue;
      const year = Number(row[yearKey]);
      if (year < min || year > max || !Number.isFinite(year)) continue;
      totals.set(year, (totals.get(year) || 0) + Number(row.title_count || 0));
    }
    const years = [...totals.keys()].sort((a, b) => a - b);
    return {labels: years.map(String), values: years.map(year => totals.get(year))};
  }

  function renderKpis() {
    const mix = dashboardData.content_mix || [];
    const movie = mix.find(row => row.type === 'Movie') || {title_count: 0, share_percent: 0};
    const tv = mix.find(row => row.type === 'TV Show') || {title_count: 0, share_percent: 0};
    const total = mix.reduce((sum, row) => sum + Number(row.title_count || 0), 0);
    document.querySelector('#kpi-total').textContent = number(total);
    document.querySelector('#kpi-movies').textContent = number(movie.title_count);
    document.querySelector('#kpi-movie-share').textContent = `${percent(movie.share_percent)} of all titles`;
    document.querySelector('#kpi-tv').textContent = number(tv.title_count);
    document.querySelector('#kpi-tv-share').textContent = `${percent(tv.share_percent)} of all titles`;
    document.querySelector('#kpi-genres').textContent = number(new Set((dashboardData.genres || []).map(row => row.listed_in).filter(Boolean)).size);
  }

  function renderContentType() {
    let rows = dashboardData.content_mix || [];
    if (selectedType() !== 'All') rows = rows.filter(row => row.type === selectedType());
    drawChart('content-type-chart', 'bar', {
      labels: rows.map(row => row.type),
      datasets: [{data: rows.map(row => Number(row.title_count)), backgroundColor: [PALETTE[0], PALETTE[1]], borderRadius: 5, maxBarThickness: 60}],
    }, baseOptions());
  }

  function renderRankedBars(id, rows, key, color, limit = 10) {
    const top = aggregateByValue(rows, key).slice(0, limit).reverse();
    drawChart(id, 'bar', {
      labels: top.map(row => row.label),
      datasets: [{data: top.map(row => row.count), backgroundColor: color, borderRadius: 4, maxBarThickness: 22}],
    }, {...baseOptions({horizontal: true}), indexAxis: 'y'});
  }

  function renderReleaseTrend() {
    const trend = trendByYear(dashboardData.release_year || [], 'release_year');
    drawChart('release-chart', 'line', {
      labels: trend.labels,
      datasets: [{label: 'Titles', data: trend.values, borderColor: PALETTE[1], backgroundColor: '#ff775f22', fill: true, tension: .28, pointRadius: 1.7, pointHoverRadius: 4, borderWidth: 2}],
    }, baseOptions());
  }

  function renderAdditions() {
    const rows = dashboardData.added_year || [];
    const type = selectedType();
    const allYears = [...new Set(rows.map(row => Number(row.added_year)))].filter(Number.isFinite).sort((a, b) => a - b);
    const labels = allYears.map(String);
    const types = type === 'All' ? ['Movie', 'TV Show'] : [type];
    const colors = {Movie: PALETTE[0], 'TV Show': PALETTE[2]};
    const datasets = types.map((contentType, i) => {
      const byYear = new Map(rows.filter(row => row.type === contentType).map(row => [Number(row.added_year), Number(row.title_count)]));
      return {label: contentType, data: allYears.map(year => byYear.get(year) || 0), borderColor: colors[contentType], backgroundColor: `${colors[contentType]}bb`, fill: true, tension: .25, pointRadius: 0, stack: 'added', borderWidth: 1};
    });
    const options = baseOptions({legend: true, stacked: true});
    options.scales.x.stacked = true;
    options.scales.y.stacked = true;
    drawChart('additions-chart', 'line', {labels, datasets}, options);
  }

  function renderRatings() {
    const values = aggregateByValue(dashboardData.ratings || [], 'rating');
    const labels = values.map(row => row.label);
    drawChart('rating-chart', 'pie', {
      labels,
      datasets: [{data: values.map(row => row.count), backgroundColor: labels.map((_, i) => PALETTE[i % PALETTE.length]), borderColor: '#19191e', borderWidth: 2}],
    }, {responsive: true, maintainAspectRatio: false, plugins: {...baseOptions({legend: true}).plugins}});
  }

  function renderRuntime() {
    if (selectedType() === 'TV Show') return drawChart('runtime-chart', 'bar', {labels: [], datasets: []}, baseOptions(), 'Movie runtime is shown when Movies or All titles is selected.');
    const values = (dashboardData.movie_runtime || []).map(row => Number(row.movie_minutes)).filter(Number.isFinite);
    const bounds = [0, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330];
    const labels = bounds.slice(0, -1).map((start, index) => `${start}–${bounds[index + 1] - 1}`);
    const counts = Array(labels.length).fill(0);
    values.forEach(value => {
      const index = bounds.findIndex((bound, i) => i < bounds.length - 1 && value >= bound && value < bounds[i + 1]);
      if (index >= 0) counts[index] += 1;
    });
    drawChart('runtime-chart', 'bar', {labels, datasets: [{label: 'Movies', data: counts, backgroundColor: PALETTE[0], borderRadius: 3}]}, baseOptions());
  }

  function renderSeasons() {
    if (selectedType() === 'Movie') return drawChart('seasons-chart', 'bar', {labels: [], datasets: []}, baseOptions(), 'TV season counts are shown when TV Shows or All titles is selected.');
    const counts = new Map();
    (dashboardData.tv_seasons || []).forEach(row => {
      const seasons = Number(row.tv_seasons);
      if (Number.isFinite(seasons)) counts.set(seasons, (counts.get(seasons) || 0) + 1);
    });
    const labels = [...counts.keys()].sort((a, b) => a - b);
    drawChart('seasons-chart', 'bar', {labels: labels.map(String), datasets: [{label: 'TV Shows', data: labels.map(key => counts.get(key)), backgroundColor: PALETTE[4], borderRadius: 3}]}, baseOptions());
  }

  function renderStatus() {
    const type = selectedType() === 'All' ? 'all content types' : selectedType();
    const query = queryText();
    const hasYearRange = Number.isFinite(minimumYear()) || Number.isFinite(maximumYear());
    const notes = [`Chart data loaded · ${type}`];
    if (query) notes.push(`search: “${query}”`);
    if (hasYearRange) notes.push('release-year limits apply to the release trend');
    if (dashboardData._meta?.generated_at_utc) {
      const timestamp = new Date(dashboardData._meta.generated_at_utc);
      if (!Number.isNaN(timestamp.valueOf())) notes.push(`data refreshed ${timestamp.toLocaleString()}`);
    }
    setStatus(notes.join(' · '), 'connected');
  }

  function renderDashboard() {
    if (!dashboardData || !window.Chart) return;
    renderKpis();
    renderContentType();
    renderRankedBars('country-chart', dashboardData.countries || [], 'country', PALETTE[0]);
    renderRankedBars('genre-chart', dashboardData.genres || [], 'listed_in', PALETTE[1]);
    renderReleaseTrend();
    renderAdditions();
    renderRatings();
    renderRuntime();
    renderSeasons();
    renderStatus();
  }

  function connectDashboardData(payload) {
    if (!payload || typeof payload !== 'object' || !REQUIRED_ARRAYS.every(key => Array.isArray(payload[key]))) {
      setStatus('Dashboard data is incomplete or has an unsupported JSON structure. Run the backend pipeline again.', 'error');
      clearCharts();
      setEmptyMessages('Dashboard data is incomplete. Regenerate the backend JSON and refresh this page.');
      return;
    }
    dashboardData = payload;
    renderDashboard();
  }

  function initializeControls() {
    ['type-filter', 'search-filter', 'year-min', 'year-max'].forEach(id => {
      document.getElementById(id).addEventListener(id === 'search-filter' ? 'input' : 'change', renderDashboard);
    });
    document.getElementById('reset-filters').addEventListener('click', () => {
      document.getElementById('type-filter').value = 'All';
      document.getElementById('search-filter').value = '';
      document.getElementById('year-min').value = '';
      document.getElementById('year-max').value = '';
      renderDashboard();
    });
    const menu = document.getElementById('menu-button');
    menu.addEventListener('click', () => {
      const open = document.getElementById('sidebar').classList.toggle('open');
      menu.setAttribute('aria-expanded', String(open));
    });
    document.querySelectorAll('.side-nav a').forEach(link => link.addEventListener('click', () => {
      document.getElementById('sidebar').classList.remove('open');
      menu.setAttribute('aria-expanded', 'false');
      document.querySelectorAll('.side-nav a').forEach(item => item.classList.toggle('active', item === link));
    }));
  }

  function initialize() {
    initializeControls();
    if (!ensureChartJs()) return;
    if (window.NETFLIX_DASHBOARD_DATA) {
      connectDashboardData(window.NETFLIX_DASHBOARD_DATA);
    } else {
      loadDashboardData();
    }
  }

  async function loadDashboardData() {
    clearCharts();
    setEmptyMessages('Loading analysis results…');
    setStatus('Loading analysis results from the backend export…');
    try {
      const response = await fetch(DATA_URL, {cache: 'no-store'});
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const payload = await response.json();
      connectDashboardData(payload);
    } catch (error) {
      setStatus(`Could not load ${DATA_URL} (${error.message}). Run python backend/main.py, then open the dashboard through a local web server.`, 'error');
      clearCharts();
      setEmptyMessages('Data is unavailable. Follow the message above, then reload the page.');
    }
  }

  window.setNetflixDashboardData = connectDashboardData;
  window.addEventListener('netflix:dashboard-data', event => connectDashboardData(event.detail));
  document.addEventListener('DOMContentLoaded', initialize);
})();
