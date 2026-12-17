// Проверяем текст каждой статьи, когда меняется запрос.
const search = document.getElementById("filter");
const articles = document.querySelectorAll("article");
const empty = document.getElementById("empty");

search.oninput = function () {
    const query = search.value.trim().toLowerCase();
    let found = false;

    for (const article of articles) {
        const matches = article.textContent.toLowerCase().includes(query);
        article.hidden = !matches;
        if (matches) found = true;
    }

    empty.hidden = found;
};
