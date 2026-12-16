const form = document.getElementById("reviewForm");
const username = document.getElementById("name");
const email = document.getElementById("email");
const review = document.getElementById("review");
const greeting = document.getElementById("greeting");
const message = document.getElementById("success");
const removeButton = document.getElementById("remove");

// Браузер хранит строки. JSON.parse превращает строку обратно в объект.
try {
    const saved = JSON.parse(localStorage.getItem("review"));
    if (saved) {
        username.value = saved.name;
        email.value = saved.email;
        review.value = saved.review;
        greeting.textContent = "Добрый день, " + saved.name + "!";
        removeButton.hidden = false;
    }
} catch {
    message.textContent = "Не удалось прочитать сохранённый отзыв.";
}

form.onsubmit = function (event) {
    event.preventDefault(); // не перезагружаем страницу
    const data = {
        name: username.value.trim(),
        email: email.value.trim(),
        review: review.value.trim()
    };

    if (!data.name || !data.review) {
        message.textContent = "Введите имя и отзыв, а не только пробелы.";
        return;
    }

    try {
        localStorage.setItem("review", JSON.stringify(data));
        greeting.textContent = "";
        message.textContent = "Спасибо, " + data.name + "! Отзыв сохранён в этом браузере.";
        removeButton.hidden = false;
    } catch {
        message.textContent = "Браузер не разрешил сохранить отзыв.";
    }
};

removeButton.onclick = function () {
    try {
        localStorage.removeItem("review");
        form.reset();
        greeting.textContent = "";
        message.textContent = "Отзыв удалён.";
        removeButton.hidden = true;
    } catch {
        message.textContent = "Не удалось удалить отзыв.";
    }
};
