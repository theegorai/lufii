// 1. Заголовок главной страницы
console.log(document.querySelector("h1").textContent);

// 2. Местное время
document.getElementById("time").addEventListener("click", () => {
  const now = new Date();
  alert(now.toLocaleString("ru-RU"));
});

// 3. Сохранение формы в браузере
const form = document.getElementById("contact");
const greeting = document.getElementById("greeting");
const message = document.getElementById("message");
const edit = document.getElementById("edit");
const clearButton = document.getElementById("clear");
const storageKey = "lab6.contact";

function showForm() {
  form.hidden = false;
  edit.hidden = true;
  message.textContent = "";
  try {
    const data = JSON.parse(localStorage.getItem(storageKey));
    if (!data) return;
    greeting.textContent = "Добрый день, " + data.username;
    greeting.hidden = false;
    form.elements.username.value = data.username;
    form.elements.email.value = data.email;
    form.elements.phone.value = data.phone;
    form.elements.review.value = data.review;
    clearButton.hidden = false;
  } catch {
    message.textContent = "Не удалось прочитать данные из хранилища браузера.";
  }
}

showForm();
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  data.username = data.username.trim();
  try {
    localStorage.setItem(storageKey, JSON.stringify(data));
    form.hidden = true;
    greeting.hidden = true;
    edit.hidden = false;
    clearButton.hidden = false;
    message.textContent = "Форма успешно отправлена. Данные сохранены только в этом браузере.";
  } catch {
    message.textContent = "Не удалось сохранить данные. Проверьте настройки браузера.";
  }
});

edit.addEventListener("click", showForm);
clearButton.addEventListener("click", () => {
  try {
    localStorage.removeItem(storageKey);
    form.reset();
    greeting.hidden = true;
    clearButton.hidden = true;
    showForm();
    message.textContent = "Данные удалены.";
  } catch {
    message.textContent = "Не удалось удалить данные.";
  }
});

// 4. Расстояние по прямой до первого корпуса НГТУ в Нижнем Новгороде
function distanceKm(lat, lon) {
  const targetLat = 56.32664;
  const targetLon = 44.02443;
  const rad = Math.PI / 180;
  const dLat = (targetLat - lat) * rad;
  const dLon = (targetLon - lon) * rad;
  // Формула гаверсинусов. Радиус Земли в километрах равен 6371.
  const a = Math.sin(dLat / 2) ** 2 +
    Math.cos(lat * rad) * Math.cos(targetLat * rad) * Math.sin(dLon / 2) ** 2;
  return 2 * 6371 * Math.asin(Math.sqrt(Math.min(1, a)));
}

const locate = document.getElementById("locate");
const distance = document.getElementById("distance");
locate.addEventListener("click", () => {
  if (!navigator.geolocation || !window.isSecureContext) {
    distance.textContent = "Геолокация недоступна. Откройте сайт по HTTPS или на localhost.";
    return;
  }
  locate.disabled = true;
  distance.textContent = "Определяем местоположение…";
  navigator.geolocation.getCurrentPosition((position) => {
    const km = distanceKm(position.coords.latitude, position.coords.longitude);
    const result = km < 1 ? Math.round(km * 1000) + " м" :
      km.toLocaleString("ru-RU", { maximumFractionDigits: 2 }) + " км";
    distance.textContent = "Расстояние по прямой до первого корпуса НГТУ — " + result + ".";
    locate.disabled = false;
  }, (error) => {
    distance.textContent = error.code === 1
      ? "Доступ заблокирован. Разрешите геолокацию в настройках сайта и повторите попытку."
      : "Не удалось определить местоположение. Попробуйте ещё раз.";
    locate.disabled = false;
  }, { timeout: 12000, maximumAge: 60000 });
});

// 5. Одинаковые команды для видео и аудио
document.querySelectorAll("video, audio").forEach((media) => {
  const section = media.parentElement;
  const status = section.querySelector("p");
  section.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", async () => {
      status.textContent = "";
      if (button.value === "play") {
        try {
          await media.play();
        } catch {
          status.textContent = "Не удалось запустить воспроизведение.";
        }
      } else if (button.value === "pause") {
        media.pause();
      } else if (Number.isFinite(media.duration)) {
        const time = media.currentTime + Number(button.value);
        media.currentTime = Math.max(0, Math.min(time, media.duration));
      } else {
        status.textContent = "Дождитесь загрузки файла и повторите попытку.";
      }
    });
  });
});

// 6. Массив статей и поиск находятся в articles.js.

// 7. Получение словаря с сервера
const terms = document.getElementById("terms");
const reloadButton = document.getElementById("reload");

function loadTerms() {
  reloadButton.disabled = true;
  terms.textContent = "Загрузка…";
  const request = new XMLHttpRequest();
  request.open("GET", "terms.json", true);
  request.responseType = "json";
  request.timeout = 10000;
  request.onload = () => {
    if (request.status !== 200 || !Array.isArray(request.response)) {
      terms.textContent = "Не удалось загрузить словарь. Код ответа " + request.status + ".";
      return;
    }
    terms.replaceChildren();
    for (const item of request.response) {
      const term = document.createElement("dt");
      const definition = document.createElement("dd");
      term.textContent = item.name;
      definition.textContent = item.description;
      terms.append(term, definition);
    }
  };
  request.onerror = request.ontimeout = () => {
    terms.textContent = location.protocol === "file:"
      ? "Для GET-запроса откройте сайт через локальный сервер по инструкции из архива."
      : "Ошибка загрузки. Проверьте подключение и повторите запрос.";
  };
  request.onloadend = () => { reloadButton.disabled = false; };
  request.send();
}

reloadButton.addEventListener("click", loadTerms);
loadTerms();
