/** Reglas de la ERS. Los límites coinciden con los campos de la interfaz. */
export function calcularSuministros72h(adultos, ninos, mayores, dias) {
  const grupos = [adultos, ninos, mayores];
  if (!grupos.every(n => Number.isInteger(n) && n >= 0 && n <= 999) ||
      !Number.isInteger(dias) || dias < 1 || dias > 365) return null;
  const personas = adultos + ninos + mayores;
  if (!personas) return null;
  return {agua: personas * dias * 3, kcal: personas * dias * 2000,
          botiquines: Math.ceil(personas / 4)};
}
