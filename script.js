// ===== Задание 1: h1 в консоль =====
const h1 = document.querySelector('h1');
if (h1) console.log('Заголовок h1:', h1.textContent);

// ===== Задание 2: текущее время (Date) =====
document.getElementById('timeBtn').addEventListener('click', () => {
  alert('Текущие дата и время: ' + new Date().toLocaleString('ru-RU'));
});

// ===== Задание 4: расстояние до 1 корпуса НГТУ (Geolocation) =====
const NSTU = { lat: 56.2989, lon: 43.9860 }; // примерные координаты — при необходимости уточните
function distanceKm(lat1, lon1, lat2, lon2) {
  const R = 6371, rad = d => d * Math.PI / 180;
  const a = Math.sin(rad(lat2 - lat1) / 2) ** 2 +
    Math.cos(rad(lat1)) * Math.cos(rad(lat2)) * Math.sin(rad(lon2 - lon1) / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}
const geoInfo = document.getElementById('geoInfo');
document.getElementById('geoBtn').addEventListener('click', () => {
if (navigator.geolocation) {
  navigator.geolocation.getCurrentPosition(
    p => geoInfo.textContent = 'До 1 корпуса НГТУ: ' +
      distanceKm(p.coords.latitude, p.coords.longitude, NSTU.lat, NSTU.lon).toFixed(2) + ' км',
    () => geoInfo.textContent = 'Не удалось определить местоположение (доступ запрещён).'
  );
} else geoInfo.textContent = 'Геолокация не поддерживается браузером.';

});
// ===== Задание 6: статьи из массива + фильтр =====
const articles = [
  { title: 'Денди и первые игровые приставки', text: 'В 1990-х «Денди» — клон Famicom — стала первой игровой приставкой для миллионов российских детей. Появились первые игровые передачи, соревнования во дворах и клубах.' },
  { title: 'Компьютерные клубы и LAN-турниры', text: 'Конец 1990-х — 2000-е: Counter-Strike, Warcraft III, StarCraft. Клубы стали площадкой для первых командных и городских турниров.' },
  { title: 'Признание киберспорта видом спорта', text: 'В 2001 году киберспорт официально признан видом спорта, позднее его исключали из реестра, а в 2016 году вернули. Развивались федерации и официальные соревнования.' },
  { title: 'Золотая эра Dota 2 и CS', text: '2010-е: российские команды, в том числе Virtus.pro, входят в мировую элиту, призовые фонды растут, трансляции собирают миллионы зрителей.' },
  { title: 'Team Spirit и победа на The International', text: 'В 2021 году российская команда Team Spirit выиграла The International 10 по Dota 2 — крупнейший успех отечественного киберспорта.' }
];
const list = document.getElementById('articles');
const filter = document.getElementById('filter');
function renderArticles(query = '') {
  list.innerHTML = '';
  const q = query.trim().toLowerCase();
  articles.filter(a => a.title.toLowerCase().includes(q)).forEach(a => {
    const card = document.createElement('div');
    card.className = 'card';
    const h = document.createElement('h3'); h.textContent = a.title;
    const p = document.createElement('p'); p.textContent = a.text;
    card.append(h, p);
    list.append(card);
  });
  if (!list.children.length) list.textContent = 'Ничего не найдено.';
}
if (list) {
  renderArticles();
  filter.addEventListener('input', () => renderArticles(filter.value));
}

// ===== Задание 3: форма отзыва + localStorage =====
const form = document.getElementById('reviewForm');
if (form) {
  const greeting = document.getElementById('greeting');
  const saved = JSON.parse(localStorage.getItem('review') || 'null');
  if (saved) {
    greeting.textContent = 'Добрый день, ' + saved.name;
    greeting.hidden = false;
    form.elements['name'].value = saved.name;
    form.elements.email.value = saved.email;
    form.elements.review.value = saved.review;
  }
  form.addEventListener('submit', e => {
    e.preventDefault();
    const data = {
      name: form.elements['name'].value,
      email: form.elements.email.value,
      review: form.elements.review.value
    };
    localStorage.setItem('review', JSON.stringify(data));
    form.hidden = true;
    greeting.hidden = true;
    document.getElementById('success').hidden = false;
  });
}

// ===== Задание 7: GET через XMLHttpRequest (GitHub API) =====
const REPO = 'theegorai/lufii'; // например 'ivan/ti-2026-stadium'
function getJSON(url, onOk, onFail) {
  const xhr = new XMLHttpRequest();
  xhr.open('GET', url);
  xhr.onload = () => xhr.status === 200 ? onOk(JSON.parse(xhr.responseText)) : onFail('Ошибка ' + xhr.status);
  xhr.onerror = () => onFail('Нет соединения');
  xhr.send();
}
const repoCard = document.getElementById('repoCard');
if (repoCard) {
  document.getElementById('repoLink').href = 'https://github.com/' + REPO;
  getJSON('https://api.github.com/repos/' + REPO, r => {
    repoCard.innerHTML = '';
    const rows = [
      ['Название', r.full_name], ['Описание', r.description || '—'],
      ['Звёзд', r.stargazers_count], ['Обновлён', new Date(r.pushed_at).toLocaleString('ru-RU')]
    ];
    rows.forEach(([k, v]) => {
      const p = document.createElement('p');
      p.textContent = k + ': ' + v;
      repoCard.append(p);
    });
  }, err => repoCard.textContent = 'Не удалось получить данные: ' + err + '.');

  const ul = document.getElementById('commits');
  getJSON('https://api.github.com/repos/' + REPO + '/commits?per_page=5', cs => {
    ul.innerHTML = '';
    cs.forEach(c => {
      const li = document.createElement('li');
      li.textContent = c.commit.message.split('\n')[0] + ' — ' + new Date(c.commit.author.date).toLocaleDateString('ru-RU');
      ul.append(li);
    });
  }, err => ul.innerHTML = '<li>Нет данных: ' + err + '</li>');
}

// ===== Canvas: рост призового фонда The International (млн $) =====
const cv = document.getElementById('chart');
if (cv) {
  const ctx = cv.getContext('2d');
  const data = [['2011',1.6],['2012',1.6],['2013',2.9],['2014',10.9],['2015',18.4],['2016',20.7],['2017',24.7],['2018',25.5],['2019',34.3],['2021',40]];
  const W = cv.width, H = cv.height, pad = 40, max = 45;
  const bw = (W - pad * 2) / data.length;
  let k = 0;
  (function draw() {
    ctx.clearRect(0, 0, W, H);
    ctx.font = '13px sans-serif';
    for (let v = 0; v <= 40; v += 10) {
      const y = H - pad - (v / max) * (H - pad * 2);
      ctx.strokeStyle = '#262d3f'; ctx.beginPath(); ctx.moveTo(pad, y); ctx.lineTo(W - pad, y); ctx.stroke();
      ctx.fillStyle = '#9aa3b8'; ctx.fillText(v, 8, y + 4);
    }
    data.forEach(([year, val], i) => {
      const h = (val / max) * (H - pad * 2) * k, x = pad + i * bw + 8;
      ctx.fillStyle = '#ff4d5a'; ctx.fillRect(x, H - pad - h, bw - 16, h);
      ctx.fillStyle = '#e8ebf2'; ctx.fillText(year, x + 4, H - pad + 18);
      if (k >= 1) ctx.fillText(val, x + 4, H - pad - h - 6);
    });
    if (k < 1) { k = Math.min(1, k + 0.04); requestAnimationFrame(draw); }
  })();
}
