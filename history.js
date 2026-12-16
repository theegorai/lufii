// Статьи уже есть в HTML. При поиске мы только скрываем лишние.
const search = document.getElementById("filter");
const articles = document.querySelectorAll("article");
const empty = document.getElementById("empty");

search.oninput = function () {
    const query = search.value.trim().toLowerCase();
    let found = 0;

    for (const article of articles) {
        const text = article.textContent.toLowerCase();
        article.hidden = !text.includes(query);
        if (!article.hidden) {
            found++;
        }
    }

    empty.hidden = found > 0;
};
