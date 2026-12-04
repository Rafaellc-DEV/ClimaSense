import { useId } from "react";
import campo from "@/design-system/componentes/Campo.module.css";
import estilos from "./Simulador.module.css";

/**
 * Recorte do histórico de ocorrências que entra no cálculo (alagamento e deslizamento, Defesa Civil).
 * Serve para tirar do cálculo o que mudou, como o alagamento que parou depois de uma obra. Vazio = toda a base.
 */
export function anosDoRecorte(primeiro: number, ultimo: number): number[] {
  const anos: number[] = [];
  for (let a = primeiro + 1; a <= ultimo; a += 1) anos.push(a);
  return anos;
}

export function SeletorHistorico({
  primeiro,
  ultimo,
  valor,
  aoMudar,
}: {
  primeiro: number | null | undefined;
  ultimo: number | null | undefined;
  valor: number | null;
  aoMudar: (ano: number | null) => void;
}) {
  const id = useId();
  const ajuda = useId();
  if (typeof primeiro !== "number" || typeof ultimo !== "number") {
    return (
      <p className={estilos.fonteLinha}>
        <b>Dados insuficientes:</b> o histórico de ocorrências da Defesa Civil ainda não foi carregado.
      </p>
    );
  }
  return (
    <div className={campo.campo}>
      <label htmlFor={id} className={campo.rotulo}>
        Histórico de alagamento e deslizamento
      </label>
      <select
        id={id}
        className={campo.entrada}
        aria-describedby={ajuda}
        value={valor === null ? "" : String(valor)}
        onChange={(e) => aoMudar(e.target.value === "" ? null : Number(e.target.value))}
      >
        <option value="">Toda a base (desde {primeiro})</option>
        {anosDoRecorte(primeiro, ultimo).map((a) => (
          <option key={a} value={String(a)}>
            A partir de {a}
          </option>
        ))}
      </select>
      <p id={ajuda} className={estilos.dicaControle}>
        Escolha um período menor para tirar do cálculo o que mudou, como um alagamento que parou depois de uma
        obra. Os atendimentos da Defesa Civil vão de {primeiro} a {ultimo}.
      </p>
    </div>
  );
}
