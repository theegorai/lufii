// Оба справочника OpenDota запрашиваем одинаково.
const api = "https://api.github.com/repos/odota/dotaconstants/contents/build/";
const reloadButton = document.getElementById("reload");
let pending = 0;

function loadData(name) {
    const field = document.getElementById(name);
    field.textContent = "загрузка…";
    pending++;

    const request = new XMLHttpRequest();
    request.open("GET", api + name + ".json");
    request.setRequestHeader("Accept", "application/vnd.github.raw+json");
    request.responseType = "json";
    request.timeout = 10000;

    request.onloadend = function () {
        const data = request.response;
        if (request.status !== 200 || !data) {
            field.textContent = "не удалось загрузить";
        } else if (name === "heroes") {
            field.textContent = Object.keys(data).length;
        } else {
            const lastPatch = data[data.length - 1];
            field.textContent = lastPatch ? lastPatch.name : "нет данных";
        }

        // Разрешаем обновить данные, когда оба запроса завершились.
        pending--;
        if (pending === 0) reloadButton.disabled = false;
    };
    request.send();
}

function loadDota() {
    reloadButton.disabled = true;
    loadData("heroes");
    loadData("patch");
}

reloadButton.onclick = loadDota;
loadDota();
