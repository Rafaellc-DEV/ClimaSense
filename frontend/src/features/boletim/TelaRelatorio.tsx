import { CabecalhoTela } from "@/design-system/componentes/CabecalhoTela";
import { DocumentoRelatorio } from "./DocumentoRelatorio";
import estilos from "./Boletim.module.css";

/**
 * Relatório executivo em tela própria (pedido do dono em 14/12/2026): antes ficava no fim da tela Ações. O documento
 * é o mesmo, montado com a situação, a chuva, a saúde e as ações registradas; dá para editar, baixar, imprimir ou
 * enviar o texto. Sem dado, cada parte diz "Dados insuficientes" e a fonte que falta (RN-01).
 */
export function TelaRelatorio() {
  return (
    <>
      <div className={estilos.naoImprimir}>
        <CabecalhoTela
          titulo="Relatório"
          proposito="O resumo do evento em uma página para a Secretaria de Saúde: situação, chuva, saúde e as ações da equipe."
        />
      </div>
      <DocumentoRelatorio />
    </>
  );
}
