// Этот файл подключён на всех пяти страницах.
console.log(document.querySelector("h1").textContent);

const info = document.getElementById("info");
const timeButton = document.getElementById("timeBtn");
const geoButton = document.getElementById("geoBtn");

timeButton.onclick = function () {
    info.textContent = new Date().toLocaleString("ru-RU");
};

// Расстояние по прямой до первого корпуса НГТУ (Минина, 24).
// Формула гаверсинусов учитывает кривизну Земли.
function distanceKm(lat, lon) {
    const targetLat = 56.32664;
    const targetLon = 44.02443;
    const rad = Math.PI / 180; // перевод градусов в радианы
    const radius = 6371; // радиус Земли в километрах
    const dLat = (targetLat - lat) * rad;
    const dLon = (targetLon - lon) * rad;
    const a = Math.sin(dLat / 2) ** 2 +
        Math.cos(lat * rad) * Math.cos(targetLat * rad) * Math.sin(dLon / 2) ** 2;
    return 2 * radius * Math.asin(Math.sqrt(Math.min(1, a)));
}

function showDistance(position) {
    const km = distanceKm(position.coords.latitude, position.coords.longitude);
    info.textContent = "До первого корпуса НГТУ примерно " + km.toFixed(2) + " км.";
    geoButton.disabled = false;
}

function showError() {
    info.textContent = "Не удалось узнать координаты. Проверьте разрешение на геолокацию.";
    geoButton.disabled = false;
}

geoButton.onclick = function () {
    if (!navigator.geolocation || !window.isSecureContext) {
        info.textContent = "Для геолокации откройте сайт через HTTPS или localhost.";
        return;
    }
    geoButton.disabled = true;
    info.textContent = "Определяем местоположение…";
    navigator.geolocation.getCurrentPosition(showDistance, showError, { timeout: 10000 });
};
