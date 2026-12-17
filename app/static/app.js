// Errors that HTMX does not swap into the page are shown in a general message.
const showError = (text) => {
  const box = document.getElementById("global-error");
  box.textContent = text;
  box.hidden = false;
};

document.addEventListener("htmx:responseError", () =>
  showError("No se pudo completar la operación. Inténtalo de nuevo."));
document.addEventListener("htmx:sendError", () =>
  showError("No hay conexión con el servidor. Inténtalo de nuevo."));
document.addEventListener("htmx:beforeRequest", () => {
  document.getElementById("global-error").hidden = true;
});
