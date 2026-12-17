const backLink = document.querySelector(".back");

function updateBackLink() {
    backLink.hidden = window.scrollY < 100;
}

window.addEventListener("scroll", updateBackLink);
window.addEventListener("pageshow", updateBackLink);
updateBackLink();
