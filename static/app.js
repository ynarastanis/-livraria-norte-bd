function marcarCampos(estado) {
  document.querySelectorAll(".campo-relatorio").forEach((campo) => {
    campo.checked = estado;
  });
}
