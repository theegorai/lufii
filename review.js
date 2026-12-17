const form = $("#reviewForm");
const message = $("#success");
const removeButton = $("#remove");

// При открытии страницы заполняем поля из памяти браузера.
try {
    const saved = JSON.parse(localStorage.getItem("review"));
    if (saved) {
        $("#name").val(saved.name);
        $("#email").val(saved.email);
        $("#review").val(saved.review);
        removeButton.prop("hidden", false);
    }
} catch {
    message.text("Не удалось прочитать отзыв.");
}

// Проверку обязательных полей и почты выполняет jQuery Validation.
const validator = form.validate({
    errorElement: "span",
    normalizer: function (value) {
        return value.trim();
    },
    messages: {
        name: "Введите имя.",
        email: "Укажите корректный адрес почты.",
        review: "Напишите отзыв."
    },
    submitHandler: function () {
        const data = {
            name: $("#name").val().trim(),
            email: $("#email").val().trim(),
            review: $("#review").val().trim()
        };
        try {
            localStorage.setItem("review", JSON.stringify(data));
            message.text("Спасибо, " + data.name + "! Отзыв сохранён в этом браузере.");
            removeButton.prop("hidden", false);
        } catch {
            message.text("Браузер не разрешил сохранить отзыв.");
        }
        return false;
    }
});

form.on("input", function () {
    message.text("");
});

removeButton.on("click", function () {
    try {
        localStorage.removeItem("review");
        form[0].reset();
        validator.resetForm();
        removeButton.prop("hidden", true);
        message.text("Отзыв удалён.");
    } catch {
        message.text("Не удалось удалить отзыв.");
    }
});
