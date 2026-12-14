// 5. Загружаем короткую запись целиком для перемотки без HTTP Range.
async function loadMedia(media) {
  const file = media.dataset.file;
  if (location.protocol === "file:") {
    media.src = file;
    return;
  }
  try {
    const response = await fetch(file);
    if (!response.ok) throw new Error("Ошибка загрузки");
    const blob = await response.blob();
    media.src = URL.createObjectURL(blob);
  } catch {
    media.src = file;
  }
}

function setupPlayer(media) {
  const section = media.parentElement;
  const buttons = section.querySelectorAll("button");
  const status = section.querySelector("p");

  media.addEventListener("canplay", () => {
    buttons.forEach(button => button.disabled = false);
    if (status.textContent === "Загрузка записи…") status.textContent = "";
  });

  media.addEventListener("error", () => {
    status.textContent = "Не удалось открыть запись. Обновите страницу.";
  });

  media.addEventListener("seeked", () => {
    const seconds = Math.round(media.currentTime);
    status.textContent = "После перемотки — " + seconds + " с.";
  });

  for (const button of buttons) {
    button.addEventListener("click", () => {
      const action = button.value;
      if (action === "play") {
        status.textContent = "";
        media.play().catch(() => {
          status.textContent = "Не удалось запустить запись.";
        });
      } else if (action === "pause") {
        media.pause();
      } else {
        const target = media.currentTime + Number(action);
        const limit = Math.min(target, media.duration);
        media.currentTime = Math.max(0, limit);
      }
    });
  }
  loadMedia(media);
}

document.querySelectorAll("video, audio").forEach(setupPlayer);
