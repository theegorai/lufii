// Если GitHub недоступен, видео и файлы арены всё равно работают.
const repo = "https://api.github.com/repos/theegorai/lufii";
const card = document.getElementById("repoCard");
const commits = document.getElementById("commits");

async function getData(url) {
    const response = await fetch(url, { signal: AbortSignal.timeout(8000) });
    if (!response.ok) {
        throw new Error("Ошибка GitHub " + response.status);
    }
    return response.json();
}

async function showProject() {
    try {
        const project = await getData(repo);
        const date = new Date(project.pushed_at).toLocaleDateString("ru-RU");
        card.textContent = project.full_name + " · Звёзд: " + project.stargazers_count +
            " · Обновлён " + date;
    } catch {
        card.textContent = "GitHub недоступен. Сцену и видео можно скачать выше.";
    }
}

async function showCommits() {
    try {
        const changes = await getData(repo + "/commits?per_page=5");
        for (const change of changes) {
            const item = document.createElement("li");
            const date = new Date(change.commit.author.date);
            item.textContent = date.toLocaleDateString("ru-RU") + " — " + change.commit.message.split("\n")[0];
            commits.append(item);
        }
    } catch {
        const item = document.createElement("li");
        item.textContent = "Не удалось загрузить список изменений.";
        commits.append(item);
    }
}

showProject();
showCommits();
