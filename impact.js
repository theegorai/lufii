// В каждой строке — год турнира и призовой фонд в миллионах долларов.
const prizes = [
    [2011, 1.6], [2012, 1.6], [2013, 2.9], [2014, 10.9], [2015, 18.4],
    [2016, 20.7], [2017, 24.7], [2018, 25.5], [2019, 34.3], [2021, 40]
];

const chart = document.getElementById("chart");
const pen = chart.getContext("2d");
pen.font = "16px Arial";
pen.textAlign = "center";

for (let i = 0; i < prizes.length; i++) {
    const year = prizes[i][0];
    const value = prizes[i][1];
    const x = 36 + i * 72; // середина столбца
    const height = value * 5; // миллион долларов = 5 пикселей

    // Отсчёт по вертикали идёт сверху, поэтому вычитаем высоту.
    pen.fillStyle = "#548aff";
    pen.fillRect(x - 21, 230 - height, 42, height);
    pen.fillStyle = "white";
    pen.fillText(value.toLocaleString("ru-RU"), x, 220 - height);
    pen.fillText(year, x, 256);
}
