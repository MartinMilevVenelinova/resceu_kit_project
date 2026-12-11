/** Reglas de la ERS. Los límites coinciden con los campos de la interfaz. */
export function calcularSuministros72h(adultos, ninos, dias, mayores = 0, mascotas = 0, lactantes = 0) {
  const grupos = [adultos, ninos, mayores, mascotas, lactantes];
  if (!grupos.every(n => Number.isInteger(n) && n >= 0 && n <= 999) ||
      !Number.isInteger(dias) || dias < 1 || dias > 365) return null;
  const personas = adultos + ninos + mayores;
  if (!personas || lactantes > ninos) return null;
  return {agua: dias * (personas * 3 + mascotas * 1.5 + lactantes),
          kcal: dias * (adultos * 2000 + ninos * 1600 + mayores * 1800),
          botiquines: Math.ceil(personas / 4)};
}
