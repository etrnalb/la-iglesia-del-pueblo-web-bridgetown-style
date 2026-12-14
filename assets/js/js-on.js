// Runs before first paint: marks the page as scripted so CSS can hide the phone menu
// behind its button. Without JavaScript the menu shows as a plain list instead.
document.documentElement.classList.add("js");
