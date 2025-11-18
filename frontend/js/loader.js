// Seleciona as imagens do loader
const logos = [
  document.getElementById("logo1"),
  document.getElementById("logo2"),
  document.getElementById("logo3")
];

let index = 0;

// Animação de destaque alternado
function animateLogos() {
  logos.forEach(logo => logo.classList.remove("big"));
  logos[index].classList.add("big");
  index = (index + 1) % logos.length;
}

animateLogos();
setInterval(animateLogos, 300);

// Remover o loader quando a página carregar
window.addEventListener("load", () => {
  setTimeout(() => {
    const loader = document.getElementById("loader");
    loader.style.opacity = "0";
    loader.style.transition = "0.4s";

    setTimeout(() => {
      loader.style.display = "none";
      document.getElementById("content").style.display = "block";
    }, 400);

  }, 1500);
});
