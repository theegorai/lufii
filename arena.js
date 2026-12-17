// GitHub REST API отдаёт справочники проекта OpenDota в формате JSON.
const api = "https://api.github.com/repos/odota/dotaconstants/contents/build/";
const reloadButton = document.getElementById("reload");

let pending = 0;

function loadData(file, fieldId, getText) {
    pending++;
    const field = document.getElementById(fieldId);
    field.textContent = "загрузка…";

    const request = new XMLHttpRequest();
    request.open("GET", api + file);
    request.setRequestHeader("Accept", "application/vnd.github.raw+json");
    request.responseType = "json";
    request.timeout = 10000;

    // loadend срабатывает и при успехе, и при ошибке сети.
    request.onloadend = function () {
        pending--;
        if (pending === 0) reloadButton.disabled = false;

        if (request.status === 200 && request.response) {
            field.textContent = getText(request.response) || "нет данных";
        } else {
            field.textContent = "не удалось загрузить";
        }
    };
    request.send();
}

function loadDota() {
    reloadButton.disabled = true;
    // Запрос 1. У каждого героя свой номер. Считаем эти номера.
    loadData("heroes.json", "heroes", function (heroes) {
        return Object.keys(heroes).length;
    });

    // Запрос 2. В конце списка находится последняя крупная версия.
    loadData("patch.json", "patch", function (patches) {
        if (patches.length > 0) {
            return patches[patches.length - 1].name;
        }
    });
}

reloadButton.onclick = loadDota;
loadDota();
