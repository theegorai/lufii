// 6. Статьи хранятся в массиве и выводятся при открытии страницы.
const articles = [
  {
    title: "Как браузер строит DOM",
    description: "Браузер разбирает HTML и создаёт дерево узлов. Например, у элемента заголовка h1 есть дочерний узел с текстом."
  },
  {
    title: "События DOM и отправка формы",
    description: "Событие submit срабатывает при отправке формы. Метод preventDefault() позволяет обработать данные без перезагрузки страницы."
  },
  {
    title: "Сохранение отзыва в localStorage",
    description: "Чтобы сохранить несколько полей под одним ключом, объект преобразуют в строку с помощью JSON.stringify(). При чтении JSON.parse() восстанавливает объект."
  },
  {
    title: "Геолокация в браузере",
    description: "Метод getCurrentPosition() запрашивает разрешение пользователя. В случае успеха браузер возвращает широту, долготу и оценку точности в метрах."
  },
  {
    title: "Управление видео и аудио через JavaScript",
    description: "Свойство currentTime хранит текущую позицию в секундах. Чтобы перемотать запись вперёд, достаточно увеличить это значение, учитывая длительность файла."
  },
  {
    title: "GET-запрос с помощью XMLHttpRequest",
    description: "Метод open() задаёт адрес и метод запроса, а send() отправляет его. В обработчике load проверяют код ответа и выводят полученные данные."
  }
];

const search = document.getElementById("search");
const list = document.getElementById("articles");

function showArticles() {
  const query = search.value.trim().toLowerCase();
  const matches = articles.filter(article => article.title.toLowerCase().includes(query));
  list.replaceChildren();
  if (matches.length === 0) {
    list.textContent = "Статей с таким заголовком нет.";
  }
  for (const article of matches) {
    const block = document.createElement("article");
    const title = document.createElement("h2");
    const description = document.createElement("p");
    title.textContent = article.title;
    description.textContent = article.description;
    block.append(title, description);
    list.append(block);
  }
}

search.addEventListener("input", showArticles);
showArticles();
